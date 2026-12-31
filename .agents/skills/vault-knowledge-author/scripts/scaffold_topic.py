#!/usr/bin/env python3
"""Scaffold lint-compliant topics and notes for hesphoros.github.io/blog.

Zero external dependencies (Python 3.8+ standard library only).

Examples:
  # Create a new multi-chapter topic with 00-moc.md
  python3 .agents/skills/vault-knowledge-author/scripts/scaffold_topic.py topic \\
    --domain 04-networking-and-security \\
    --topic grpc-internals \\
    --title "gRPC 协议与源码深度解析" \\
    --alias "gRPC知识体系MOC" \\
    --chapters "01-http2-framing:01 - HTTP/2 帧协议与多路复用" "02-protobuf-wire:02 - Protobuf 编码原理"

  # Create a single note inside an existing topic
  python3 .agents/skills/vault-knowledge-author/scripts/scaffold_topic.py note \\
    --domain 02-languages \\
    --topic rust \\
    --slug ownership-and-lifetimes \\
    --title "Rust 所有权与生命周期详解" \\
    --alias "Rust所有权"
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
VALID_DOMAINS = {
    "00-inbox": "inbox",
    "01-cs-fundamentals": "cs-fundamentals",
    "02-languages": "languages",
    "03-systems-and-os": "systems-and-os",
    "04-networking-and-security": "networking-and-security",
    "05-architecture-and-plugins": "architecture-and-plugins",
    "06-workflow-and-tools": "workflow-and-tools",
    "07-study-and-exams": "study-and-exams",
    "99-meta": "meta",
}
VALID_STATUSES = ("seed", "draft", "completed", "archived")


def resolve_repo_root() -> Path:
    # .agents/skills/vault-knowledge-author/scripts/scaffold_topic.py -> repo root is 4 parents up
    return Path(__file__).resolve().parents[4]


def validate_slug(value: str, label: str) -> str:
    if not KEBAB_RE.match(value):
        raise SystemExit(
            f"错误：{label} '{value}' 不符合纯英文小写 kebab-case（正则: ^[a-z0-9]+(-[a-z0-9]+)*$）"
        )
    return value


def resolve_domain(raw_domain: str) -> Tuple[str, str]:
    """Return (domain_dir_name, yaml_domain_slug)."""
    if raw_domain in VALID_DOMAINS:
        return raw_domain, VALID_DOMAINS[raw_domain]
    for ddir, dslug in VALID_DOMAINS.items():
        if raw_domain == dslug:
            return ddir, dslug
    allowed = ", ".join(sorted(VALID_DOMAINS.keys()))
    raise SystemExit(f"错误：未知 domain '{raw_domain}'。合法选项: {allowed}")


def yaml_quote(s: str) -> str:
    escaped = s.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def render_moc(
    domain_dir: str,
    domain_slug: str,
    topic: str,
    title: str,
    aliases: List[str],
    tags: List[str],
    status: str,
    today: str,
    chapters: List[Tuple[str, str]],
) -> str:
    alias_block = "\n".join(f"  - {yaml_quote(a)}" for a in aliases)
    tag_block = "\n".join(f"  - {t}" for t in tags)
    related_items = [f'  - "[[00-home-moc]]"'] + [f'  - "[[{slug}]]"' for slug, _ in chapters]
    related_block = "\n".join(related_items)

    if chapters:
        rows = "\n".join(
            f"| {idx:02d} | [[{slug}\\|{ctitle}]] | 待补充 | 待补充 |"
            for idx, (slug, ctitle) in enumerate(chapters, start=1)
        )
        mermaid_nodes = "\n".join(
            f'    N{idx:02d}["{ctitle}"]' for idx, (_, ctitle) in enumerate(chapters, start=1)
        )
        mermaid_edges = "\n".join(
            f"    N{idx:02d} --> N{idx + 1:02d}" for idx in range(1, len(chapters))
        )
        mermaid_body = f"{mermaid_nodes}\n{mermaid_edges}" if mermaid_edges else mermaid_nodes
    else:
        rows = "| 01 | 待新增章节 | — | — |"
        mermaid_body = f'    N01["{title}"]'

    return f"""---
title: {yaml_quote(f"00 - {title} 知识体系总览 (MOC)")}
aliases:
{alias_block}
domain: {domain_slug}
topic: {topic}
order: 0
status: {status}
tags:
{tag_block}
created: {today}
updated: {today}
related:
{related_block}
---

# 00 - {title} 知识体系总览 (MOC)

> [!abstract] 模块定位
> 本专题位于 `{domain_dir}/{topic}/`，系统梳理 **{title}** 的核心原理、工程实践与排障经验。

返回总导航：[[00-home-moc|Home MOC]]

---

## 知识演进图谱

```mermaid
flowchart TD
{mermaid_body}
```

---

## 一、核心体系专题目录

| 序号 | 笔记文档 | 核心关键词 | 解决的核心问题 |
| :---: | :--- | :--- | :--- |
{rows}

---

## 二、Dataview 动态索引

```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  status AS "状态",
  updated AS "最后更新"
FROM ""
WHERE domain = this.domain AND topic = this.topic AND file.name != "00-moc"
SORT order ASC, file.name ASC
```

---

## 三、跨模块知识关联

- 全库首页：[[00-home-moc|Home MOC]]
"""


def render_note(
    domain_dir: str,
    domain_slug: str,
    topic: str,
    title: str,
    aliases: List[str],
    tags: List[str],
    status: str,
    order: Optional[int],
    today: str,
    moc_display: str,
    prev_link: Optional[Tuple[str, str]] = None,
    next_link: Optional[Tuple[str, str]] = None,
    has_moc: bool = True,
) -> str:
    alias_block = "\n".join(f"  - {yaml_quote(a)}" for a in aliases)
    tag_block = "\n".join(f"  - {t}" for t in tags)
    moc_target = f"{domain_dir}/{topic}/00-moc"

    related_lines: List[str] = []
    if has_moc:
        related_lines.append(f'  - "[[{moc_target}]]"')
    else:
        related_lines.append('  - "[[00-home-moc]]"')
    if prev_link:
        related_lines.append(f'  - "[[{prev_link[0]}]]"')
    if next_link:
        related_lines.append(f'  - "[[{next_link[0]}]]"')
    related_block = "\n".join(related_lines)

    order_line = f"order: {order}\n" if order is not None else ""
    nav_parts = [f"所属模块：[[{moc_target}|{moc_display}]]" if has_moc else "返回首页：[[00-home-moc|Home MOC]]"]
    if prev_link:
        nav_parts.append(f"上一篇：[[{prev_link[0]}|{prev_link[1]}]]")
    if next_link:
        nav_parts.append(f"下一篇：[[{next_link[0]}|{next_link[1]}]]")
    nav_bar = " | ".join(nav_parts)

    return f"""---
title: {yaml_quote(title)}
aliases:
{alias_block}
domain: {domain_slug}
topic: {topic}
{order_line}status: {status}
tags:
{tag_block}
created: {today}
updated: {today}
related:
{related_block}
---

# {title}

> [!abstract] 核心概要
> 待补充：用 2–3 句话概括本篇要解决的核心问题与核心结论。

{nav_bar}

---

## 一、核心背景与问题定义

待补充。

---

## 二、原理拆解与架构设计

待补充。

---

## 三、工程实战与最佳实践

待补充。

---

## 四、导航与关联阅读

- {nav_bar}
"""


def parse_chapter_spec(raw: str) -> Tuple[str, str]:
    if ":" not in raw:
        slug = validate_slug(raw.strip(), "chapter slug")
        return slug, slug
    slug_raw, title_raw = raw.split(":", 1)
    slug = validate_slug(slug_raw.strip(), "chapter slug")
    title = title_raw.strip() or slug
    return slug, title


def write_new_file(path: Path, content: str, force: bool, dry_run: bool) -> None:
    if path.exists() and not force:
        raise SystemExit(f"错误：目标文件已存在（使用 --force 覆盖）: {path}")
    if dry_run:
        print(f"[dry-run] Would create: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"Created: {path}")


def cmd_topic(args: argparse.Namespace) -> int:
    repo_root = resolve_repo_root()
    blog_dir = repo_root / "blog"
    domain_dir, domain_slug = resolve_domain(args.domain)
    topic = validate_slug(args.topic, "topic")
    topic_dir = blog_dir / domain_dir / topic
    today = datetime.date.today().isoformat()

    chapters = [parse_chapter_spec(c) for c in (args.chapters or [])]
    aliases = list(dict.fromkeys([args.title, f"{args.title}MOC", *(args.alias or [])]))
    tags = list(dict.fromkeys([f"{domain_slug}/{topic}", "meta/moc", *(args.tag or [])]))
    moc_display = aliases[1] if len(aliases) > 1 else f"{args.title}MOC"

    moc_content = render_moc(
        domain_dir, domain_slug, topic, args.title, aliases, tags, args.status, today, chapters
    )
    write_new_file(topic_dir / "00-moc.md", moc_content, args.force, args.dry_run)

    for idx, (slug, ctitle) in enumerate(chapters, start=1):
        prev_link = chapters[idx - 2] if idx > 1 else None
        next_link = chapters[idx] if idx < len(chapters) else None
        note_tags = list(dict.fromkeys([f"{domain_slug}/{topic}", *(args.tag or [])]))
        note_content = render_note(
            domain_dir=domain_dir,
            domain_slug=domain_slug,
            topic=topic,
            title=ctitle,
            aliases=[ctitle],
            tags=note_tags,
            status=args.status,
            order=idx,
            today=today,
            moc_display=moc_display,
            prev_link=prev_link,
            next_link=next_link,
            has_moc=True,
        )
        write_new_file(topic_dir / f"{slug}.md", note_content, args.force, args.dry_run)

    if args.with_assets and not args.dry_run:
        (topic_dir / "assets").mkdir(parents=True, exist_ok=True)
        (topic_dir / "assets" / ".gitkeep").touch(exist_ok=True)

    print(
        "\n下一步建议：\n"
        f"  1. 完善内容并在 blog/00-home-moc.md 登记 {domain_dir}/{topic}/00-moc\n"
        "  2. 运行校验: python3 scripts/lint_vault.py --no-orphans && python3 generate.py --dry-run"
    )
    return 0


def cmd_note(args: argparse.Namespace) -> int:
    repo_root = resolve_repo_root()
    blog_dir = repo_root / "blog"
    domain_dir, domain_slug = resolve_domain(args.domain)
    topic = validate_slug(args.topic, "topic")
    slug = validate_slug(args.slug, "slug")
    topic_dir = blog_dir / domain_dir / topic
    today = datetime.date.today().isoformat()

    aliases = list(dict.fromkeys([args.title, *(args.alias or [])]))
    tags = list(dict.fromkeys([f"{domain_slug}/{topic}", *(args.tag or [])]))
    has_moc = (topic_dir / "00-moc.md").exists()

    note_content = render_note(
        domain_dir=domain_dir,
        domain_slug=domain_slug,
        topic=topic,
        title=args.title,
        aliases=aliases,
        tags=tags,
        status=args.status,
        order=args.order,
        today=today,
        moc_display=f"{topic} MOC",
        has_moc=has_moc,
    )
    write_new_file(topic_dir / f"{slug}.md", note_content, args.force, args.dry_run)
    print(
        "\n下一步建议：\n"
        "  运行校验: python3 scripts/lint_vault.py --no-orphans && python3 generate.py --dry-run"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="为 hesphoros.github.io/blog 一键生成符合规范的新专题或笔记。")
    sub = parser.add_subparsers(dest="command", required=True)

    p_topic = sub.add_parser("topic", help="新建完整多章节专题目录（含 00-moc.md）。")
    p_topic.add_argument("--domain", required=True, help="目标领域目录名或 slug（如 04-networking-and-security）。")
    p_topic.add_argument("--topic", required=True, help="新专题纯英文 kebab-case 名称（如 grpc-internals）。")
    p_topic.add_argument("--title", required=True, help="专题显示名称（如 'gRPC 协议深度解析'）。")
    p_topic.add_argument("--alias", nargs="*", help="额外 Obsidian 中文检索别名。")
    p_topic.add_argument("--tag", nargs="*", help="额外小写 kebab-case 标签。")
    p_topic.add_argument("--chapters", nargs="*", help="章节列表，格式 'slug:标题'（如 '01-intro:01 - 简介'）。")
    p_topic.add_argument("--status", default="draft", choices=VALID_STATUSES, help="初始状态（默认 draft）。")
    p_topic.add_argument("--with-assets", action="store_true", help="同时创建 assets/.gitkeep。")
    p_topic.add_argument("--force", action="store_true", help="覆盖已存在文件。")
    p_topic.add_argument("--dry-run", action="store_true", help="仅预览将创建的文件，不写磁盘。")
    p_topic.set_defaults(func=cmd_topic)

    p_note = sub.add_parser("note", help="在已有或新专题下创建单篇规范笔记。")
    p_note.add_argument("--domain", required=True, help="目标领域目录名或 slug（如 02-languages）。")
    p_note.add_argument("--topic", required=True, help="专题 slug（如 rust）。")
    p_note.add_argument("--slug", required=True, help="文件名纯英文 kebab-case slug（不含 .md）。")
    p_note.add_argument("--title", required=True, help="笔记完整标题。")
    p_note.add_argument("--alias", nargs="*", help="额外 Obsidian 中文检索别名。")
    p_note.add_argument("--tag", nargs="*", help="额外小写 kebab-case 标签。")
    p_note.add_argument("--order", type=int, default=None, help="可选系列排序号。")
    p_note.add_argument("--status", default="draft", choices=VALID_STATUSES, help="初始状态（默认 draft）。")
    p_note.add_argument("--force", action="store_true", help="覆盖已存在文件。")
    p_note.add_argument("--dry-run", action="store_true", help="仅预览，不写磁盘。")
    p_note.set_defaults(func=cmd_note)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
