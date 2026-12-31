#!/usr/bin/env python3
"""Vault linter for hesphoros.github.io/blog.

Enforces blog/99-meta/style-guide.md:
  1. Pure ASCII lowercase kebab-case paths (no spaces, uppercase, or special chars).
  2. Standard YAML Frontmatter schema (title, domain, topic, status, tags, created, updated).
  3. Obsidian [[wikilink]] target, disambiguation, and heading anchor integrity.
  4. Relative image/asset embed existence & orphaned asset reporting.

Zero external dependencies (Python 3.8+ standard library only).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import unquote

KEBAB_DIR_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
KEBAB_FILE_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TAG_RE = re.compile(r"^[a-z0-9]+([-/][a-z0-9]+)*$")
DOMAIN_TOP_RE = re.compile(r"^\d{2}-[a-z0-9]+(-[a-z0-9]+)*$")

VALID_STATUSES = {"seed", "draft", "completed", "archived"}
REQUIRED_FM_FIELDS = ("title", "domain", "topic", "status", "tags", "created", "updated")
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".ico"}
IGNORED_NAMES = {".obsidian", ".git", ".trash", ".DS_Store", ".gitkeep", "node_modules"}
ALLOWED_ROOT_FILES = {"00-home-moc.md"}

FENCED_CODE_RE = re.compile(r"(```[\s\S]*?```|~~~[\s\S]*?~~~)")
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
WIKILINK_RE = re.compile(r"(!?)\[\[([^\]|#\\]+?)(?:#([^\]|\\]+?))?(?:\\?\|[^\]]+)?\]\]")
MD_LINK_RE = re.compile(r"(!?)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_IMG_RE = re.compile(r'<img\b[^>]*?\bsrc=["\']([^"\']+)["\']', re.IGNORECASE)
INLINE_CODE_OUTSIDE_WIKILINK_RE = re.compile(r"`[^`\n]*\[\[[^`\n]*`")


@dataclass
class Issue:
    severity: str  # "error" | "warning"
    rule: str
    path: str
    message: str


def strip_code(text: str) -> str:
    text = FENCED_CODE_RE.sub("", text)
    # Remove inline code spans wrapping example wikilinks like `[[example]]` without breaking backticks inside [[note#`cmd`]]
    text = INLINE_CODE_OUTSIDE_WIKILINK_RE.sub("", text)
    return text


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, object]], str, List[Tuple[str, str]]]:
    """Minimal zero-dependency YAML Frontmatter parser with duplicate-key & syntax validation."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, []

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, text, [("frontmatter-syntax", "YAML Frontmatter 缺少闭合的 '---'")]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: Dict[str, object] = {}
    fm_errors: List[Tuple[str, str]] = []
    seen_keys: Dict[str, int] = {}
    current_key: Optional[str] = None

    for line_no, raw in enumerate(fm_lines, start=2):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if re.match(r"^\s+-\s+", raw):
            if current_key is None:
                fm_errors.append(("frontmatter-syntax", f"第 {line_no} 行列表项缺少所属键: {raw.strip()}"))
                continue
            val = re.sub(r"^\s+-\s+", "", raw).strip().strip("\"'")
            existing = data.get(current_key)
            if isinstance(existing, list):
                existing.append(val)
            else:
                data[current_key] = [val]
            continue

        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if m:
            key = m.group(1).strip()
            val = m.group(2).strip()
            if key in seen_keys:
                fm_errors.append(
                    ("frontmatter-duplicate-key", f"第 {line_no} 行存在重复 YAML 键 '{key}'（首次出现于第 {seen_keys[key]} 行）")
                )
            else:
                seen_keys[key] = line_no
            # Strip trailing inline comment when outside quotes
            if val and not (val.startswith('"') or val.startswith("'")):
                val = re.sub(r"\s+#.*$", "", val).strip()
            current_key = key
            if val == "":
                data[key] = []
            elif val.startswith("[") and val.endswith("]"):
                inner = val[1:-1].strip()
                if not inner:
                    data[key] = []
                else:
                    data[key] = [x.strip().strip("\"'") for x in inner.split(",") if x.strip()]
            else:
                data[key] = val.strip("\"'")
            continue

        fm_errors.append(("frontmatter-syntax", f"第 {line_no} 行 YAML 语法非法: {raw.strip()[:80]}"))

    return data, body, fm_errors


def normalize_heading(heading: str) -> str:
    """Normalize Markdown heading text the way Obsidian resolves anchor links."""
    h = re.sub(r"^#+\s*", "", heading).strip()
    h = h.replace("`", "").replace("**", "").replace("__", "")
    return re.sub(r"\s+", " ", h).strip()


def extract_headings(body: str) -> Set[str]:
    clean = FENCED_CODE_RE.sub("", body)
    headings: Set[str] = set()
    for line in clean.splitlines():
        if line.startswith("#"):
            raw = re.sub(r"^#+\s*", "", line).strip()
            headings.add(raw)
            headings.add(normalize_heading(line))
    return headings


def get_git_changed_files(repo_root: Path, blog_dir: Path) -> Set[Path]:
    changed: Set[Path] = set()
    try:
        res = subprocess.run(
            ["git", "-c", "core.quotepath=false", "status", "--porcelain"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=True,
        )
        for line in res.stdout.splitlines():
            if len(line) < 4:
                continue
            rel_str = line[3:].strip()
            if " -> " in rel_str:
                rel_str = rel_str.split(" -> ", 1)[1].strip()
            p = (repo_root / rel_str).resolve()
            if p.exists() and (blog_dir in p.parents or p == blog_dir):
                changed.add(p)
    except Exception:
        pass
    return changed


def should_include(path: Path, blog_dir: Path, scopes: Optional[List[Path]], only_migrated: bool) -> bool:
    rel = path.relative_to(blog_dir)
    if only_migrated:
        top = rel.parts[0]
        if len(rel.parts) == 1 and top not in ALLOWED_ROOT_FILES:
            return False
        if len(rel.parts) > 1 and not DOMAIN_TOP_RE.match(top):
            return False
    if scopes:
        resolved = path.resolve()
        return any(resolved == s or s in resolved.parents for s in scopes)
    return True


def is_template_file(rel: Path) -> bool:
    return "templates" in rel.parts and rel.parts[0] == "99-meta"


def is_inside_vendor(rel: Path) -> bool:
    """Allow third-party vendored repos/datasets under `<topic>/vendor/<repo>/...` to keep upstream filenames."""
    return "vendor" in rel.parts[:-1] and rel.parts.index("vendor") < len(rel.parts) - 2


def lint_vault(
    blog_dir: Path,
    scopes: Optional[List[Path]] = None,
    only_migrated: bool = False,
    check_orphans: bool = True,
    max_file_mb: float = 50.0,
) -> Tuple[List[Issue], Dict[str, int]]:
    issues: List[Issue] = []

    # 1. Index the entire vault first so cross-module links resolve accurately
    all_md: List[Path] = []
    all_assets: List[Path] = []
    all_dirs: List[Path] = []
    all_files: List[Path] = []

    for root, dirs, files in os.walk(blog_dir):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_NAMES and not d.startswith("."))
        root_p = Path(root)
        for d in dirs:
            all_dirs.append(root_p / d)
        for f in sorted(files):
            if f in IGNORED_NAMES or f.startswith("."):
                continue
            fp = root_p / f
            all_files.append(fp)
            if fp.suffix.lower() == ".md":
                all_md.append(fp)
            elif fp.suffix.lower() in IMAGE_EXTENSIONS:
                all_assets.append(fp)

    # Build lookup indexes across full vault
    by_rel_no_ext: Dict[str, Path] = {}
    by_stem: Dict[str, List[Path]] = defaultdict(list)
    by_alias: Dict[str, List[Path]] = defaultdict(list)
    by_filename: Dict[str, List[Path]] = defaultdict(list)
    headings_cache: Dict[Path, Set[str]] = {}
    fm_cache: Dict[Path, Optional[Dict[str, object]]] = {}
    fm_errors_cache: Dict[Path, List[Tuple[str, str]]] = {}
    body_cache: Dict[Path, str] = {}

    for fp in all_files:
        by_filename[fp.name].append(fp)

    for md in all_md:
        rel = md.relative_to(blog_dir)
        rel_key = rel.with_suffix("").as_posix()
        by_rel_no_ext[rel_key] = md
        by_stem[md.stem].append(md)
        try:
            content = md.read_text(encoding="utf-8")
        except Exception as exc:
            issues.append(Issue("error", "read-error", rel.as_posix(), f"无法读取文件: {exc}"))
            continue
        fm, body, fm_errs = parse_frontmatter(content)
        fm_cache[md] = fm
        fm_errors_cache[md] = fm_errs
        body_cache[md] = body
        headings_cache[md] = extract_headings(body)
        if fm and isinstance(fm.get("aliases"), list):
            for alias in fm["aliases"]:
                if isinstance(alias, str) and alias.strip():
                    by_alias[alias.strip()].append(md)

    # 2. Path & naming checks
    checked_dirs = 0
    for d in all_dirs:
        if not should_include(d, blog_dir, scopes, only_migrated):
            continue
        rel = d.relative_to(blog_dir)
        if is_inside_vendor(rel):
            continue
        checked_dirs += 1
        name = d.name
        if name.endswith(".md"):
            issues.append(Issue("error", "path-naming", rel.as_posix(), f"目录名禁止以 '.md' 结尾: '{name}'"))
        elif not KEBAB_DIR_RE.match(name):
            issues.append(
                Issue("error", "path-naming", rel.as_posix(), f"目录名不符合纯英文小写 kebab-case: '{name}'")
            )

    checked_files = 0
    for fp in all_files:
        if not should_include(fp, blog_dir, scopes, only_migrated):
            continue
        rel = fp.relative_to(blog_dir)
        if "vendor" in rel.parts[:-1]:
            continue
        checked_files += 1
        if len(rel.parts) == 1 and rel.name not in ALLOWED_ROOT_FILES:
            issues.append(
                Issue("error", "root-loose-file", rel.as_posix(), "blog/ 根目录禁止散落游离文件，请归入对应专题或 00-inbox/")
            )
        if not KEBAB_FILE_RE.match(fp.name):
            issues.append(
                Issue("error", "path-naming", rel.as_posix(), f"文件名不符合纯英文小写 kebab-case: '{fp.name}'")
            )
        if max_file_mb > 0:
            size_mb = fp.stat().st_size / (1024 * 1024)
            if size_mb > max_file_mb:
                # Skip files already excluded via .gitignore (e.g. local-only reference PDFs)
                is_ignored = (
                    subprocess.run(
                        ["git", "check-ignore", "-q", str(fp)],
                        cwd=str(blog_dir.parent),
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    ).returncode
                    == 0
                )
                if not is_ignored:
                    issues.append(
                        Issue(
                            "error",
                            "oversized-file",
                            rel.as_posix(),
                            f"文件体积 {size_mb:.2f} MiB 超过上限 {max_file_mb:.0f} MiB，请移至 GitHub Release/外部存储或加入 .gitignore",
                        )
                    )

    # 3. Markdown Frontmatter & link checks
    referenced_assets: Set[Path] = set()
    checked_md = 0

    for md in all_md:
        rel = md.relative_to(blog_dir)
        in_scope = should_include(md, blog_dir, scopes, only_migrated)
        body = body_cache.get(md, "")
        fm = fm_cache.get(md)

        # Template files and vendored third-party repos intentionally do not follow vault note schema
        if is_template_file(rel) or "vendor" in rel.parts[:-1]:
            continue

        # Always collect referenced assets across the whole vault to avoid false orphan warnings
        clean_for_links = strip_code(body)
        # Also include wikilinks in frontmatter `related`
        fm_related_links: List[str] = []
        if fm and isinstance(fm.get("related"), list):
            for item in fm["related"]:
                if isinstance(item, str):
                    fm_related_links.append(item)

        def check_wikilink(match: re.Match, in_fm: bool = False) -> None:
            is_embed = match.group(1) == "!"
            raw_target = (match.group(2) or "").strip()
            raw_anchor = (match.group(3) or "").strip() if match.group(3) else None

            if not raw_target:
                # Same-file heading link [[#heading]]
                if in_scope and raw_anchor and raw_anchor not in headings_cache.get(md, set()):
                    if normalize_heading(raw_anchor) not in headings_cache.get(md, set()):
                        issues.append(
                            Issue("warning", "missing-anchor", rel.as_posix(), f"本文件锚点不存在: '[[#{raw_anchor}]]'")
                        )
                return

            # Asset embed ![[image.png]]
            if is_embed and Path(raw_target).suffix.lower() in IMAGE_EXTENSIONS:
                candidates = [md.parent / raw_target, blog_dir / raw_target] + by_filename.get(Path(raw_target).name, [])
                found = next((c.resolve() for c in candidates if c.exists()), None)
                if found:
                    referenced_assets.add(found)
                elif in_scope:
                    issues.append(Issue("error", "missing-asset", rel.as_posix(), f"嵌入图片不存在: '![[{raw_target}]]'"))
                return

            # Markdown note link resolution
            target_no_ext = raw_target[:-3] if raw_target.endswith(".md") else raw_target
            resolved_targets: List[Path] = []
            if target_no_ext in by_rel_no_ext:
                resolved_targets = [by_rel_no_ext[target_no_ext]]
            elif (md.parent / f"{target_no_ext}.md").exists():
                resolved_targets = [(md.parent / f"{target_no_ext}.md").resolve()]
            elif target_no_ext in by_stem:
                matches = by_stem[target_no_ext]
                # Prefer sibling in same directory if unique there (e.g. local [[00-moc]])
                same_dir = [m for m in matches if m.parent == md.parent]
                resolved_targets = same_dir if len(same_dir) == 1 else matches
            elif target_no_ext in by_alias:
                resolved_targets = by_alias[target_no_ext]

            if not in_scope:
                return

            if not resolved_targets:
                issues.append(Issue("error", "missing-wikilink", rel.as_posix(), f"双链目标不存在: '[[{raw_target}]]'"))
            elif len(resolved_targets) > 1:
                rels = ", ".join(p.relative_to(blog_dir).as_posix() for p in resolved_targets[:4])
                issues.append(
                    Issue(
                        "error",
                        "ambiguous-wikilink",
                        rel.as_posix(),
                        f"双链存在重名歧义 '[[{raw_target}]]' -> [{rels}]，请改用带路径前缀的双链",
                    )
                )
            elif raw_anchor and not in_fm:
                target_headings = headings_cache.get(resolved_targets[0], set())
                if raw_anchor not in target_headings and normalize_heading(raw_anchor) not in target_headings:
                    issues.append(
                        Issue(
                            "warning",
                            "missing-anchor",
                            rel.as_posix(),
                            f"目标标题锚点不存在: '[[{raw_target}#{raw_anchor}]]'",
                        )
                    )

        for m in WIKILINK_RE.finditer(clean_for_links):
            check_wikilink(m, in_fm=False)
        for rel_item in fm_related_links:
            for m in WIKILINK_RE.finditer(rel_item):
                check_wikilink(m, in_fm=True)

        # Standard Markdown links & images (strip inline backtick examples like `![](...)`)
        clean_no_inline_code = INLINE_CODE_RE.sub("", clean_for_links)
        for m in MD_LINK_RE.finditer(clean_no_inline_code):
            is_img = m.group(1) == "!"
            href = m.group(2).strip()
            if href.startswith(("http://", "https://", "mailto:", "#", "file://", "obsidian://", "data:")):
                continue
            clean_href = unquote(href.split("#", 1)[0])
            if not clean_href:
                continue
            candidate = (md.parent / clean_href).resolve()
            if candidate.exists():
                if is_img or candidate.suffix.lower() in IMAGE_EXTENSIONS:
                    referenced_assets.add(candidate)
            elif in_scope and is_img:
                issues.append(Issue("error", "missing-asset", rel.as_posix(), f"相对路径图片不存在: '{href}'"))

        # HTML <img src="..."> tags (common in Typora-authored notes)
        for m in HTML_IMG_RE.finditer(clean_no_inline_code):
            href = m.group(1).strip()
            if href.startswith(("http://", "https://", "data:", "/")):
                continue
            clean_href = unquote(href.split("#", 1)[0]).replace("\\", "/")
            if not clean_href:
                continue
            candidate = (md.parent / clean_href).resolve()
            if candidate.exists():
                referenced_assets.add(candidate)
            elif in_scope:
                issues.append(Issue("error", "missing-asset", rel.as_posix(), f"HTML <img> 相对路径图片不存在: '{href}'"))

        if not in_scope:
            continue
        checked_md += 1

        # Frontmatter checks (skip templates)
        if is_template_file(rel):
            continue

        if fm is None:
            issues.append(Issue("error", "missing-frontmatter", rel.as_posix(), "缺少标准 YAML Frontmatter"))
            continue

        for err_rule, err_msg in fm_errors_cache.get(md, []):
            issues.append(Issue("error", err_rule, rel.as_posix(), err_msg))

        for req in REQUIRED_FM_FIELDS:
            val = fm.get(req)
            if val is None or val == "" or val == []:
                issues.append(Issue("error", "frontmatter-field", rel.as_posix(), f"Frontmatter 缺少必填字段: '{req}'"))

        status = fm.get("status")
        if isinstance(status, str) and status and status not in VALID_STATUSES:
            issues.append(
                Issue(
                    "error",
                    "frontmatter-status",
                    rel.as_posix(),
                    f"非法 status='{status}'，仅允许: {sorted(VALID_STATUSES)}",
                )
            )

        for dkey in ("created", "updated"):
            dval = fm.get(dkey)
            if isinstance(dval, str) and dval and not DATE_RE.match(dval):
                issues.append(
                    Issue("warning", "frontmatter-date", rel.as_posix(), f"日期字段 {dkey}='{dval}' 应为 YYYY-MM-DD 格式")
                )

        tags = fm.get("tags")
        if isinstance(tags, list):
            for tag in tags:
                if isinstance(tag, str) and tag and not TAG_RE.match(tag):
                    issues.append(
                        Issue("warning", "frontmatter-tag", rel.as_posix(), f"标签 '{tag}' 应使用小写 kebab-case（支持 / 分层）")
                    )

    # 4. Orphaned asset check
    if check_orphans:
        for asset in all_assets:
            if not should_include(asset, blog_dir, scopes, only_migrated):
                continue
            if asset.resolve() not in referenced_assets:
                issues.append(
                    Issue("warning", "orphan-asset", asset.relative_to(blog_dir).as_posix(), "图片未被任何 Markdown 文档引用")
                )

    stats = {
        "checked_dirs": checked_dirs,
        "checked_files": checked_files,
        "checked_md": checked_md,
        "errors": sum(1 for i in issues if i.severity == "error"),
        "warnings": sum(1 for i in issues if i.severity == "warning"),
    }
    return issues, stats


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="校验 blog/ Obsidian 知识库的命名规范、Frontmatter、双链与附件完整性。"
    )
    parser.add_argument(
        "--blog-dir",
        default=str(repo_root / "blog"),
        help="知识库目录路径（默认 <repo>/blog）。",
    )
    parser.add_argument(
        "--paths",
        nargs="*",
        help="仅校验指定子目录或文件（相对于当前目录或 blog/）。",
    )
    parser.add_argument(
        "--only-migrated",
        action="store_true",
        help="仅校验已按 NN-<domain> 新规范建立的目录（渐进迁移期推荐）。",
    )
    parser.add_argument(
        "--changed-only",
        action="store_true",
        help="仅校验 git status 中有变动或新增的文件。",
    )
    parser.add_argument(
        "--no-orphans",
        action="store_true",
        help="跳过孤立附件扫描。",
    )
    parser.add_argument(
        "--max-file-mb",
        type=float,
        default=50.0,
        help="单个非 vendor 文件允许的最大体积 MiB（默认 50.0，设为 0 禁用）。",
    )
    parser.add_argument(
        "--max-show",
        type=int,
        default=80,
        help="终端最多展示的问题条数（默认 80，设为 0 显示全部）。",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="以 JSON 格式输出完整报告。",
    )
    parser.add_argument(
        "--warn-only",
        action="store_true",
        help="即使存在 error 也返回退出码 0（仅做基线报告）。",
    )
    parser.add_argument(
        "--strict-warnings",
        action="store_true",
        help="将所有 warning（含 orphan-asset）视为校验失败返回非零退出码。",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    blog_dir = Path(args.blog_dir).resolve()
    repo_root = blog_dir.parent

    if not blog_dir.is_dir():
        print(f"错误：目录不存在 {blog_dir}", file=sys.stderr)
        return 2

    scopes: List[Path] = []
    if args.paths:
        for raw in args.paths:
            p = Path(raw)
            if not p.exists():
                p = blog_dir / raw
            scopes.append(p.resolve())
    if args.changed_only:
        scopes.extend(sorted(get_git_changed_files(repo_root, blog_dir)))
        if not scopes:
            print("未检测到 blog/ 下的 Git 变更文件，校验通过。")
            return 0

    issues, stats = lint_vault(
        blog_dir=blog_dir,
        scopes=scopes or None,
        only_migrated=args.only_migrated,
        check_orphans=not args.no_orphans,
        max_file_mb=args.max_file_mb,
    )

    if args.as_json:
        print(json.dumps({"stats": stats, "issues": [asdict(i) for i in issues]}, ensure_ascii=False, indent=2))
    else:
        print(
            f"Vault Lint Summary | dirs={stats['checked_dirs']} files={stats['checked_files']} "
            f"md={stats['checked_md']} | errors={stats['errors']} warnings={stats['warnings']}"
        )
        if issues:
            by_rule: Dict[str, int] = defaultdict(int)
            for iss in issues:
                by_rule[f"{iss.severity}:{iss.rule}"] += 1
            print("\nBreakdown by rule:")
            for k, v in sorted(by_rule.items(), key=lambda kv: (-kv[1], kv[0])):
                print(f"  {k:<28} {v}")

            print("\nDetails:")
            limit = len(issues) if args.max_show == 0 else args.max_show
            for iss in issues[:limit]:
                tag = "ERR " if iss.severity == "error" else "WARN"
                print(f"  [{tag}] ({iss.rule}) {iss.path}: {iss.message}")
            if len(issues) > limit:
                print(f"  ... 还有 {len(issues) - limit} 条已省略（使用 --max-show 0 查看全部）")
        else:
            print("All checks passed! 0 errors, 0 warnings.")

    if args.warn_only:
        return 0
    if stats["errors"] > 0 or (args.strict_warnings and stats["warnings"] > 0):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
