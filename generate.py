#!/usr/bin/env python3
"""Static blog index, Obsidian-to-Web Markdown transformer, and asset sync for hesphoros.github.io.

Capabilities:
  - Parses and strips YAML Frontmatter cleanly so markdown-it-vue does not render raw YAML.
  - Prefers Frontmatter `title` (falling back to first `# ` heading, then filename).
  - Extracts clean plain-text abstracts from `> [!abstract]` callouts or first prose paragraph.
  - Transforms Obsidian syntax for web rendering (without modifying source files in `blog/`):
      * `[[target|alias]]` -> clickable `#/desktop/post/<json_path>` deep links
      * `![[image.png]]` & relative `![](assets/...)` / `<img src=...>` -> synced to `public/blog-assets/`
      * `> [!abstract|tip|info|warning|danger|todo|note]` -> icon-badged Markdown blockquotes
      * ` ```dataview ... ``` ` -> concise static web notice
  - Skips hidden dirs (`.obsidian`, `.git`), `99-meta/templates`, and third-party `vendor/` subtrees.
  - Deterministic sorting (`order` frontmatter field, then alphabetical name).
  - Supports `--dry-run`, `--keep-frontmatter`, `--raw-obsidian`, and `--only-completed`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import quote, unquote

CODE_EXTENSIONS = {
    ".cc", ".cpp", ".cxx", ".c",
    ".h", ".hpp", ".hxx",
    ".py", ".js", ".ts", ".java", ".go", ".rs",
    ".sh", ".bat", ".ps1",
    ".json", ".xml", ".yaml", ".yml", ".txt",
}
DRAWIO_EXTENSIONS = {".drawio", ".dio"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".ico"}
PROTECT_FILES = {"ICON.ico", "index.html", "musics.json", "musiccovers"}
IGNORED_NAMES = {".obsidian", ".git", ".trash", ".DS_Store", ".gitkeep", "node_modules"}
ASSETS_OUT_DIRNAME = "blog-assets"

FENCE_RE = re.compile(r"(```[\s\S]*?```|~~~[\s\S]*?~~~)")
DATAVIEW_BLOCK_RE = re.compile(r"```dataview\b[\s\S]*?```", re.IGNORECASE)
WIKILINK_RE = re.compile(r"(!?)\[\[([^\]|#\\]+?)(?:#([^\]|\\]+?))?(?:\\?\|([^\]]+))?\]\]")
MD_INLINE_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
MD_IMG_RE = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)(\s+\"[^\"]*\")?(\))")
HTML_IMG_RE = re.compile(r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])', re.IGNORECASE)
CALLOUT_HEADER_RE = re.compile(r"^(\s*>\s*)\[!([A-Za-z0-9_-]+)\][+-]?\s*(.*)$")

CALLOUT_BADGES = {
    "abstract": ("📌", "核心概要"),
    "summary": ("📌", "摘要"),
    "tldr": ("📌", "要点总结"),
    "tip": ("💡", "提示"),
    "hint": ("💡", "提示"),
    "info": ("ℹ️", "说明"),
    "note": ("📝", "备注"),
    "important": ("❗", "重要"),
    "warning": ("⚠️", "注意"),
    "caution": ("⚠️", "谨慎"),
    "danger": ("🚨", "危险警告"),
    "error": ("🚨", "错误警示"),
    "bug": ("🐛", "缺陷提醒"),
    "todo": ("☑️", "待办"),
    "example": ("🧪", "示例"),
    "question": ("❓", "思考"),
}


def determine_markdown_file(file_name: str) -> bool:
    return os.path.splitext(file_name)[1].lower() == ".md"


def is_code_file(file_name: str) -> bool:
    return os.path.splitext(file_name)[1].lower() in CODE_EXTENSIONS


def is_drawio_file(file_name: str) -> bool:
    return os.path.splitext(file_name)[1].lower() in DRAWIO_EXTENSIONS


def determine_supported_file(file_name: str) -> bool:
    return determine_markdown_file(file_name) or is_code_file(file_name) or is_drawio_file(file_name)


def get_modify_time(file_path: Path) -> int:
    return int(file_path.stat().st_mtime + 0.5)


def sanitize_slug(name: str) -> str:
    return re.sub(r"\s+", "_", name.strip())


def parse_frontmatter(content: str) -> Tuple[Dict[str, Any], str]:
    """Zero-dependency YAML Frontmatter parser returning (metadata, body_without_frontmatter)."""
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, content

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, content

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\r\n")
    meta: Dict[str, Any] = {}
    current_key: Optional[str] = None

    for raw in fm_lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if re.match(r"^\s+-\s+", raw) and current_key is not None:
            val = re.sub(r"^\s+-\s+", "", raw).strip().strip("\"'")
            existing = meta.get(current_key)
            if isinstance(existing, list):
                existing.append(val)
            else:
                meta[current_key] = [val]
            continue

        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if m:
            key = m.group(1).strip()
            val = m.group(2).strip()
            if val and not (val.startswith('"') or val.startswith("'")):
                val = re.sub(r"\s+#.*$", "", val).strip()
            current_key = key
            if val == "":
                meta[key] = []
            elif val.startswith("[") and val.endswith("]"):
                inner = val[1:-1].strip()
                meta[key] = [x.strip().strip("\"'") for x in inner.split(",") if x.strip()] if inner else []
            else:
                meta[key] = val.strip("\"'")

    return meta, body


def clean_markdown_inline(text: str) -> str:
    text = WIKILINK_RE.sub(lambda m: (m.group(4) or m.group(2).split("/")[-1]).strip(), text)
    text = MD_INLINE_LINK_RE.sub(r"\1", text)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    return re.sub(r"\s+", " ", text).strip()


def truncate_abstract(text: str, max_len: int = 120) -> str:
    text = clean_markdown_inline(text)
    if len(text) > max_len:
        return text[:max_len] + "..."
    return text


def extract_title_and_abstract(file_path: Path, meta: Dict[str, Any], body: str) -> Tuple[str, str]:
    title = str(meta.get("title", "")).strip()
    abstract = str(meta.get("abstract", "")).strip()

    lines = body.splitlines()
    in_code_fence = False
    in_abstract_callout = False
    callout_parts: List[str] = []

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith(("```", "~~~")):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence:
            continue

        if not title and stripped.startswith("# "):
            title = stripped[2:].strip()
            continue

        if not abstract:
            if re.match(r"^>\s*\[!abstract\]", stripped, re.IGNORECASE):
                in_abstract_callout = True
                continue
            if in_abstract_callout:
                if stripped.startswith(">"):
                    part = re.sub(r"^>\s*", "", stripped).strip()
                    if part:
                        callout_parts.append(part)
                    continue
                if callout_parts:
                    abstract = " ".join(callout_parts)
                    in_abstract_callout = False
                    break
                in_abstract_callout = False

            if not stripped:
                continue
            if stripped.startswith(("#", "---", "***", "|", ">", "!", "```", "所属模块：", "模块总览：", "跨模块关联：")):
                continue
            if ord(stripped[0]) in (33, 35, 40, 45, 46, 58, 91):
                continue
            abstract = stripped

    if not abstract and callout_parts:
        abstract = " ".join(callout_parts)

    if not title:
        title = file_path.stem

    return clean_markdown_inline(title), truncate_abstract(abstract) if abstract else ""


def parse_order(meta: Dict[str, Any]) -> Tuple[int, int]:
    raw = meta.get("order")
    if raw is not None:
        try:
            return (0, int(str(raw).strip()))
        except ValueError:
            pass
    return (1, 999999)


def should_skip_dir(dir_path: Path, blog_root: Path) -> bool:
    name = dir_path.name
    if name in IGNORED_NAMES or name.startswith("."):
        return True
    if name == "vendor":
        return True
    rel_parts = dir_path.relative_to(blog_root).parts
    if len(rel_parts) >= 2 and rel_parts[0] == "99-meta" and rel_parts[1] == "templates":
        return True
    return False


def compute_json_name(md_path: Path, blog_root: Path, root_header: str = "desktop") -> str:
    rel_parts = md_path.relative_to(blog_root).parts
    prefix_parts = [root_header] + [sanitize_slug(p) for p in rel_parts[:-1]]
    return f"{'_'.join(prefix_parts)}_{sanitize_slug(md_path.stem)}.json"


class VaultWebIndex:
    """Lookup index enabling Obsidian wikilinks and local assets to render cleanly on the web."""

    def __init__(self, blog_root: Path, copy_target: Path, dry_run: bool) -> None:
        self.blog_root = blog_root
        self.copy_target = copy_target
        self.dry_run = dry_run
        self.by_rel_no_ext: Dict[str, Tuple[Path, str, str]] = {}
        self.by_stem: Dict[str, List[Tuple[Path, str, str]]] = defaultdict(list)
        self.by_alias: Dict[str, List[Tuple[Path, str, str]]] = defaultdict(list)
        self.assets_by_name: Dict[str, List[Path]] = defaultdict(list)
        self.copied_assets: Set[Path] = set()
        self._build()

    def _build(self) -> None:
        for root, dirs, files in os.walk(self.blog_root):
            root_p = Path(root)
            dirs[:] = sorted(d for d in dirs if not should_skip_dir(root_p / d, self.blog_root))
            for fname in sorted(files):
                if fname in IGNORED_NAMES or fname.startswith("."):
                    continue
                fp = root_p / fname
                suffix = fp.suffix.lower()
                if suffix in IMAGE_EXTENSIONS:
                    self.assets_by_name[fname].append(fp)
                elif suffix == ".md":
                    rel_no_ext = fp.relative_to(self.blog_root).with_suffix("").as_posix()
                    json_name = compute_json_name(fp, self.blog_root)
                    try:
                        raw = fp.read_text(encoding="utf-8", errors="replace")
                        meta, body = parse_frontmatter(raw)
                        title, _ = extract_title_and_abstract(fp, meta, body)
                    except Exception:
                        meta, title = {}, fp.stem
                    record = (fp, json_name, title or fp.stem)
                    self.by_rel_no_ext[rel_no_ext] = record
                    self.by_stem[fp.stem].append(record)
                    aliases = meta.get("aliases")
                    if isinstance(aliases, list):
                        for alias in aliases:
                            if isinstance(alias, str) and alias.strip():
                                self.by_alias[alias.strip()].append(record)

    def resolve_note(self, source_md: Path, raw_target: str) -> Optional[Tuple[Path, str, str]]:
        key = raw_target[:-3] if raw_target.endswith(".md") else raw_target
        if key in self.by_rel_no_ext:
            return self.by_rel_no_ext[key]
        rel_sibling = source_md.parent / f"{key}.md"
        if rel_sibling.exists():
            sib_key = rel_sibling.resolve().relative_to(self.blog_root).with_suffix("").as_posix()
            if sib_key in self.by_rel_no_ext:
                return self.by_rel_no_ext[sib_key]
        if key in self.by_stem:
            matches = self.by_stem[key]
            same_dir = [m for m in matches if m[0].parent == source_md.parent]
            if len(same_dir) == 1:
                return same_dir[0]
            if len(matches) == 1:
                return matches[0]
        if key in self.by_alias and len(self.by_alias[key]) == 1:
            return self.by_alias[key][0]
        return None

    def stage_asset(self, asset_abs: Path) -> str:
        rel_posix = asset_abs.resolve().relative_to(self.blog_root).as_posix()
        if asset_abs.resolve() not in self.copied_assets:
            self.copied_assets.add(asset_abs.resolve())
            if not self.dry_run:
                dst = self.copy_target / ASSETS_OUT_DIRNAME / rel_posix
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(asset_abs, dst)
        encoded = "/".join(quote(part) for part in rel_posix.split("/"))
        return f"./{ASSETS_OUT_DIRNAME}/{encoded}"


def transform_obsidian_for_web(body: str, md_path: Path, web_index: VaultWebIndex) -> str:
    """Convert Obsidian-specific Markdown into clean web-ready Markdown for markdown-it-vue."""

    def replace_callouts(segment: str) -> str:
        out_lines: List[str] = []
        for line in segment.splitlines():
            m = CALLOUT_HEADER_RE.match(line)
            if m:
                prefix, kind, custom_title = m.group(1), m.group(2).lower(), m.group(3).strip()
                icon, default_title = CALLOUT_BADGES.get(kind, ("📌", kind.capitalize()))
                heading = custom_title or default_title
                out_lines.append(f"{prefix}**{icon} {heading}**")
                out_lines.append(f"{prefix.rstrip()}")
            else:
                out_lines.append(line)
        return "\n".join(out_lines)

    def replace_wikilinks(segment: str) -> str:
        # Protect inline code spans that wrap example wikilinks like `[[example]]`
        tokens = re.split(r"(`[^`\n]+`)", segment)

        def repl_wl(m: re.Match) -> str:
            is_embed = m.group(1) == "!"
            raw_target = (m.group(2) or "").strip()
            anchor = (m.group(3) or "").strip()
            alias = (m.group(4) or "").strip()

            if is_embed and Path(raw_target).suffix.lower() in IMAGE_EXTENSIONS:
                candidates = [md_path.parent / raw_target, web_index.blog_root / raw_target] + web_index.assets_by_name.get(
                    Path(raw_target).name, []
                )
                found = next((c.resolve() for c in candidates if c.exists()), None)
                if found and web_index.blog_root in found.parents:
                    web_url = web_index.stage_asset(found)
                    alt = alias or found.stem
                    return f"![{alt}]({web_url})"
                return m.group(0)

            resolved = web_index.resolve_note(md_path, raw_target)
            if resolved:
                _, json_name, note_title = resolved
                label = alias or (f"{note_title} ({anchor})" if anchor else note_title)
                return f"[{label}](#/desktop/post/{quote(json_name)})"

            label = alias or raw_target.split("/")[-1]
            return f"**{label}**"

        for idx in range(0, len(tokens), 2):
            tokens[idx] = WIKILINK_RE.sub(repl_wl, tokens[idx])
        return "".join(tokens)

    def replace_local_images(segment: str) -> str:
        def repl_md_img(m: re.Match) -> str:
            prefix, href, title_part, suffix = m.group(1), m.group(2), m.group(3) or "", m.group(4)
            if href.startswith(("http://", "https://", "data:", "/", "./blog-assets/")):
                return m.group(0)
            clean_href = unquote(href.split("#", 1)[0]).replace("\\", "/")
            candidate = (md_path.parent / clean_href).resolve()
            if candidate.is_file() and web_index.blog_root in candidate.parents:
                return f"{prefix}{web_index.stage_asset(candidate)}{title_part}{suffix}"
            return m.group(0)

        def repl_html_img(m: re.Match) -> str:
            prefix, href, suffix = m.group(1), m.group(2), m.group(3)
            if href.startswith(("http://", "https://", "data:", "/", "./blog-assets/")):
                return m.group(0)
            clean_href = unquote(href.split("#", 1)[0]).replace("\\", "/")
            candidate = (md_path.parent / clean_href).resolve()
            if candidate.is_file() and web_index.blog_root in candidate.parents:
                return f"{prefix}{web_index.stage_asset(candidate)}{suffix}"
            return m.group(0)

        segment = MD_IMG_RE.sub(repl_md_img, segment)
        segment = HTML_IMG_RE.sub(repl_html_img, segment)
        return segment

    # 1. Replace ```dataview``` blocks with a friendly web note before splitting generic code fences
    transformed = DATAVIEW_BLOCK_RE.sub(
        "> **📊 Obsidian Dataview 动态视图**\n>\n> 此区块在本地 Obsidian 中自动实时聚合笔记；在线网页版请直接通过上方静态索引表格浏览。",
        body,
    )

    # 2. Split fenced code blocks so we never mutate code examples
    parts = FENCE_RE.split(transformed)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        seg = replace_callouts(seg)
        seg = replace_wikilinks(seg)
        seg = replace_local_images(seg)
        parts[i] = seg
    return "".join(parts)


def walk_blog(
    directory: Path,
    blog_root: Path,
    header: str,
    copy_target: Path,
    project_root: Path,
    web_index: VaultWebIndex,
    *,
    dry_run: bool = False,
    keep_frontmatter: bool = False,
    raw_obsidian: bool = False,
    only_completed: bool = False,
    stats: Optional[Dict[str, int]] = None,
) -> List[Dict[str, Any]]:
    entries: List[Tuple[Tuple[int, int, str], Dict[str, Any]]] = []

    try:
        children = sorted(directory.iterdir(), key=lambda p: p.name.lower())
    except OSError as exc:
        print(f"Error listing {directory}: {exc}")
        return []

    files = [p for p in children if p.is_file() and p.name not in IGNORED_NAMES and not p.name.startswith(".")]
    sub_dirs = [p for p in children if p.is_dir() and not should_skip_dir(p, blog_root)]

    for file_path in files:
        file_name = file_path.name
        if not determine_supported_file(file_name):
            continue

        last_edit_time = get_modify_time(file_path)
        file_size = file_path.stat().st_size

        if determine_markdown_file(file_name):
            try:
                raw_content = file_path.read_text(encoding="utf-8")
            except Exception as exc:
                print(f"Error reading {file_path}: {exc}")
                continue

            meta, body = parse_frontmatter(raw_content)
            if only_completed and meta.get("status") != "completed":
                continue

            title, abstract = extract_title_and_abstract(file_path, meta, body)
            json_name = f"{header}_{sanitize_slug(file_path.stem)}.json"
            entry: Dict[str, Any] = {
                "name": file_name,
                "path": json_name,
                "lastedittime": last_edit_time,
                "title": title,
                "abstract": abstract,
                "size": file_size,
            }
            if meta.get("status"):
                entry["status"] = meta["status"]
            if meta.get("tags"):
                entry["tags"] = meta["tags"]

            order_key = parse_order(meta)
            entries.append(((order_key[0], order_key[1], file_name.lower()), entry))

            rendered_body = body if raw_obsidian else transform_obsidian_for_web(body, file_path, web_index)
            payload = raw_content if keep_frontmatter else rendered_body

            if not dry_run:
                output_target = copy_target / json_name
                try:
                    output_target.write_text(json.dumps({"data": payload}, ensure_ascii=False), encoding="utf-8")
                except Exception as exc:
                    print(f"Error writing {output_target}: {exc}")
            if stats is not None:
                stats["markdown"] += 1

        elif is_drawio_file(file_name):
            relative_path = file_path.relative_to(project_root).as_posix()
            entries.append(
                (
                    (1, 999999, file_name.lower()),
                    {
                        "name": file_name,
                        "path": relative_path,
                        "lastedittime": last_edit_time,
                        "title": file_name,
                        "abstract": "Draw.io diagram",
                        "size": file_size,
                    },
                )
            )
            if stats is not None:
                stats["drawio"] += 1

        elif is_code_file(file_name):
            entries.append(
                (
                    (1, 999999, file_name.lower()),
                    {
                        "name": file_name,
                        "path": "",
                        "lastedittime": last_edit_time,
                        "title": file_name,
                        "abstract": "Code file",
                        "size": file_size,
                    },
                )
            )
            if stats is not None:
                stats["code"] += 1

    entries.sort(key=lambda item: item[0])
    result = [item[1] for item in entries]

    for sub_dir in sub_dirs:
        child_nodes = walk_blog(
            sub_dir,
            blog_root,
            f"{header}_{sanitize_slug(sub_dir.name)}",
            copy_target,
            project_root,
            web_index,
            dry_run=dry_run,
            keep_frontmatter=keep_frontmatter,
            raw_obsidian=raw_obsidian,
            only_completed=only_completed,
            stats=stats,
        )
        # Skip empty asset-only directories in the desktop folder tree
        if not child_nodes and sub_dir.name == "assets":
            continue
        result.append(
            {
                "name": sub_dir.name,
                "path": "",
                "lastedittime": get_modify_time(sub_dir),
                "size": -1,
                "children": child_nodes,
            }
        )
        if stats is not None:
            stats["dirs"] += 1

    return result


def clean_output_dir(copy_target: Path, dry_run: bool = False) -> int:
    cleaned = 0
    if not copy_target.is_dir():
        return 0
    for item in copy_target.iterdir():
        if item.name in PROTECT_FILES:
            continue
        if item.is_file():
            if not dry_run:
                try:
                    item.unlink()
                except OSError as exc:
                    print(f"Error removing {item}: {exc}")
                    continue
            cleaned += 1
        elif item.is_dir() and item.name == ASSETS_OUT_DIRNAME:
            if not dry_run:
                shutil.rmtree(item, ignore_errors=True)
            cleaned += 1
    return cleaned


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="生成博客 public/map.json、文章 JSON 缓存与静态图片资源。")
    parser.add_argument("--blog-dir", default=str(repo_root / "blog"), help="Markdown 源目录，默认 <repo>/blog。")
    parser.add_argument("--output-dir", default=str(repo_root / "public"), help="输出目录，默认 <repo>/public。")
    parser.add_argument("--dry-run", action="store_true", help="仅模拟解析并打印统计，不写入/删除任何文件。")
    parser.add_argument("--keep-frontmatter", action="store_true", help="保留文章 JSON 中的原始 YAML Frontmatter。")
    parser.add_argument("--raw-obsidian", action="store_true", help="禁用 Obsidian 双链/Callout/图片转换，输出原始正文。")
    parser.add_argument("--only-completed", action="store_true", help="仅导出 Frontmatter status=completed 的文章。")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    blog_root = Path(args.blog_dir).resolve()
    copy_target = Path(args.output_dir).resolve()
    project_root = Path(__file__).resolve().parent

    print("Starting generation script...")
    cleaned = clean_output_dir(copy_target, dry_run=args.dry_run)
    print(f"{'[dry-run] Would clean' if args.dry_run else 'Cleaned'} {cleaned} items in {copy_target}")

    web_index = VaultWebIndex(blog_root, copy_target, dry_run=args.dry_run)
    stats = {"markdown": 0, "drawio": 0, "code": 0, "dirs": 0}
    print(f"Walking {blog_root}...")
    root_struct = walk_blog(
        blog_root,
        blog_root,
        "desktop",
        copy_target,
        project_root,
        web_index,
        dry_run=args.dry_run,
        keep_frontmatter=args.keep_frontmatter,
        raw_obsidian=args.raw_obsidian,
        only_completed=args.only_completed,
        stats=stats,
    )

    if not args.dry_run:
        map_path = copy_target / "map.json"
        map_path.write_text(json.dumps(root_struct, ensure_ascii=False), encoding="utf-8")
        print(f"Wrote {map_path}")
    else:
        print("[dry-run] Skipped writing map.json, article JSON files, and blog-assets.")

    print(
        f"Generation complete! markdown={stats['markdown']} drawio={stats['drawio']} "
        f"code={stats['code']} dirs={stats['dirs']} assets={len(web_index.copied_assets)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
