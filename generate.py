#!/usr/bin/env python3
"""Static blog index and article JSON generator for hesphoros.github.io.

Upgrades over legacy script:
  - Parses and strips YAML Frontmatter cleanly so markdown-it-vue does not render raw YAML.
  - Prefers Frontmatter `title` (falling back to first `# ` heading, then filename).
  - Extracts clean plain-text abstracts from `> [!abstract]` callouts or first prose paragraph.
  - Skips hidden directories/files (`.obsidian`, `.git`, `.DS_Store`) and `99-meta/templates`.
  - Deterministic sorting (`order` frontmatter field, then alphabetical name).
  - Works from any working directory and supports `--dry-run` / `--only-completed`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

CODE_EXTENSIONS = {
    ".cc", ".cpp", ".cxx", ".c",
    ".h", ".hpp", ".hxx",
    ".py", ".js", ".ts", ".java", ".go", ".rs",
    ".sh", ".bat", ".ps1",
    ".json", ".xml", ".yaml", ".yml", ".txt",
}
DRAWIO_EXTENSIONS = {".drawio", ".dio"}
PROTECT_FILES = {"ICON.ico", "index.html", "musics.json", "musiccovers"}
IGNORED_NAMES = {".obsidian", ".git", ".trash", ".DS_Store", ".gitkeep", "node_modules"}
WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
MD_INLINE_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")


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
    """Normalize a path segment into a safe JSON filename component."""
    cleaned = re.sub(r"\s+", "_", name.strip())
    return cleaned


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
    """Strip common Markdown / Obsidian inline syntax for crisp card abstracts."""
    text = WIKILINK_RE.sub(lambda m: m.group(2) or m.group(1).split("/")[-1], text)
    text = MD_INLINE_LINK_RE.sub(r"\1", text)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    return re.sub(r"\s+", " ", text).strip()


def truncate_abstract(text: str, max_len: int = 120) -> str:
    text = clean_markdown_inline(text)
    if len(text) > max_len:
        return text[:max_len] + "..."
    return text


def extract_title_and_abstract(file_path: Path, meta: Dict[str, Any], body: str) -> Tuple[str, str]:
    """Extract clean title and abstract from Frontmatter + Markdown body."""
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

            # Fallback: first meaningful prose line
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
    """Return sort key (has_order_flag, order_int) so ordered items sort first."""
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
    rel_parts = dir_path.relative_to(blog_root).parts
    if len(rel_parts) >= 2 and rel_parts[0] == "99-meta" and rel_parts[1] == "templates":
        return True
    return False


def walk_blog(
    directory: Path,
    blog_root: Path,
    header: str,
    copy_target: Path,
    project_root: Path,
    *,
    dry_run: bool = False,
    keep_frontmatter: bool = False,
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

            if not dry_run:
                payload = raw_content if keep_frontmatter else body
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
            dry_run=dry_run,
            keep_frontmatter=keep_frontmatter,
            only_completed=only_completed,
            stats=stats,
        )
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
        if item.is_file() and item.name not in PROTECT_FILES:
            if not dry_run:
                try:
                    item.unlink()
                except OSError as exc:
                    print(f"Error removing {item}: {exc}")
                    continue
            cleaned += 1
    return cleaned


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="生成博客 public/map.json 与文章 JSON 缓存。")
    parser.add_argument("--blog-dir", default=str(repo_root / "blog"), help="Markdown 源目录，默认 <repo>/blog。")
    parser.add_argument("--output-dir", default=str(repo_root / "public"), help="输出目录，默认 <repo>/public。")
    parser.add_argument("--dry-run", action="store_true", help="仅模拟解析并打印统计，不写入/删除任何文件。")
    parser.add_argument("--keep-frontmatter", action="store_true", help="保留文章 JSON 中的原始 YAML Frontmatter。")
    parser.add_argument("--only-completed", action="store_true", help="仅导出 Frontmatter status=completed 的文章。")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    blog_root = Path(args.blog_dir).resolve()
    copy_target = Path(args.output_dir).resolve()
    project_root = Path(__file__).resolve().parent

    print("Starting generation script...")
    cleaned = clean_output_dir(copy_target, dry_run=args.dry_run)
    print(f"{'[dry-run] Would clean' if args.dry_run else 'Cleaned'} {cleaned} files in {copy_target}")

    stats = {"markdown": 0, "drawio": 0, "code": 0, "dirs": 0}
    print(f"Walking {blog_root}...")
    root_struct = walk_blog(
        blog_root,
        blog_root,
        "desktop",
        copy_target,
        project_root,
        dry_run=args.dry_run,
        keep_frontmatter=args.keep_frontmatter,
        only_completed=args.only_completed,
        stats=stats,
    )

    if not args.dry_run:
        map_path = copy_target / "map.json"
        map_path.write_text(json.dumps(root_struct, ensure_ascii=False), encoding="utf-8")
        print(f"Wrote {map_path}")
    else:
        print("[dry-run] Skipped writing map.json and article JSON files.")

    print(
        f"Generation complete! markdown={stats['markdown']} drawio={stats['drawio']} "
        f"code={stats['code']} dirs={stats['dirs']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
