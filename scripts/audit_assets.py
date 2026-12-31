#!/usr/bin/env python3
"""Asset size & knowledge-maturity auditor for hesphoros.github.io/blog.

Provides actionable visibility for rolling maintenance and repository slimming:
  1. Disk footprint by <domain>/<topic> (separating core notes/assets vs vendor/).
  2. Footprint breakdown by file extension (.pdf, .jsonl, .png, .gif, .md, ...).
  3. Top-N largest files (and files exceeding --threshold-mb).
  4. Knowledge maturity scorecard (completed / draft / seed count per topic).

Zero external dependencies (Python 3.8+ standard library only).
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

IGNORED_DIRS = {".obsidian", ".git", ".trash", "node_modules"}
STATUS_RE = re.compile(r"^status\s*:\s*(\S+)", re.MULTILINE)


def fmt_mb(num_bytes: int) -> str:
    return f"{num_bytes / (1024 * 1024):.2f} MiB"


def audit_blog(blog_dir: Path, top_n: int = 15, threshold_mb: float = 10.0) -> Dict[str, object]:
    topic_sizes: Dict[str, Dict[str, int]] = defaultdict(lambda: {"core_bytes": 0, "vendor_bytes": 0, "files": 0})
    ext_sizes: Dict[str, int] = defaultdict(int)
    ext_counts: Counter[str] = Counter()
    all_files: List[Tuple[int, str, bool]] = []
    maturity: Dict[str, Counter[str]] = defaultdict(Counter)
    total_status: Counter[str] = Counter()

    for root, dirs, files in os.walk(blog_dir):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS and not d.startswith("."))
        root_p = Path(root)
        for fname in sorted(files):
            if fname in {".DS_Store", ".gitkeep"} or fname.startswith("."):
                continue
            fp = root_p / fname
            if not fp.is_file():
                continue
            rel = fp.relative_to(blog_dir)
            parts = rel.parts
            in_vendor = "vendor" in parts[:-1]
            size = fp.stat().st_size
            ext = fp.suffix.lower() or "(no-ext)"

            topic_key = f"{parts[0]}/{parts[1]}" if len(parts) >= 3 else parts[0]
            if in_vendor:
                topic_sizes[topic_key]["vendor_bytes"] += size
            else:
                topic_sizes[topic_key]["core_bytes"] += size
            topic_sizes[topic_key]["files"] += 1

            ext_sizes[ext] += size
            ext_counts[ext] += 1
            all_files.append((size, rel.as_posix(), in_vendor))

            if ext == ".md" and not in_vendor and not ("templates" in parts and parts[0] == "99-meta"):
                try:
                    head = fp.read_text(encoding="utf-8", errors="ignore")[:1200]
                    m = STATUS_RE.search(head)
                    st = m.group(1) if m else "unknown"
                except Exception:
                    st = "unknown"
                maturity[topic_key][st] += 1
                total_status[st] += 1

    all_files.sort(reverse=True)
    threshold_bytes = int(threshold_mb * 1024 * 1024)
    over_threshold = [
        {"path": p, "bytes": s, "mb": round(s / 1048576, 2), "vendor": v}
        for s, p, v in all_files
        if s >= threshold_bytes
    ]

    total_core = sum(v["core_bytes"] for v in topic_sizes.values())
    total_vendor = sum(v["vendor_bytes"] for v in topic_sizes.values())

    return {
        "summary": {
            "total_bytes": total_core + total_vendor,
            "core_bytes": total_core,
            "vendor_bytes": total_vendor,
            "total_files": len(all_files),
            "over_threshold_count": len(over_threshold),
            "threshold_mb": threshold_mb,
            "status_totals": dict(total_status),
        },
        "by_topic": [
            {
                "topic": k,
                "total_bytes": v["core_bytes"] + v["vendor_bytes"],
                "core_bytes": v["core_bytes"],
                "vendor_bytes": v["vendor_bytes"],
                "files": v["files"],
            }
            for k, v in sorted(
                topic_sizes.items(),
                key=lambda kv: -(kv[1]["core_bytes"] + kv[1]["vendor_bytes"]),
            )
        ],
        "by_extension": [
            {"ext": ext, "bytes": sz, "count": ext_counts[ext]}
            for ext, sz in sorted(ext_sizes.items(), key=lambda kv: -kv[1])
        ],
        "largest_files": [
            {"path": p, "bytes": s, "mb": round(s / 1048576, 2), "vendor": v}
            for s, p, v in all_files[:top_n]
        ],
        "over_threshold": over_threshold,
        "maturity_by_topic": [
            {
                "topic": k,
                "total": sum(c.values()),
                "completed": c.get("completed", 0),
                "draft": c.get("draft", 0),
                "seed": c.get("seed", 0),
                "archived": c.get("archived", 0),
            }
            for k, c in sorted(maturity.items(), key=lambda kv: (-kv[1].get("seed", 0), kv[0]))
        ],
    }


def print_report(report: Dict[str, object]) -> None:
    s = report["summary"]
    print("=== Vault Asset & Maturity Audit ===")
    print(
        f"Total: {fmt_mb(s['total_bytes'])} (core={fmt_mb(s['core_bytes'])}, "
        f"vendor={fmt_mb(s['vendor_bytes'])}) | files={s['total_files']}"
    )
    print(f"Markdown status totals: {s['status_totals']}")

    print("\n--- Top Topics by Disk Size ---")
    for item in report["by_topic"][:12]:
        if item["total_bytes"] < 100 * 1024:
            continue
        print(
            f"  {item['topic']:<44} {fmt_mb(item['total_bytes']):>10} "
            f"(core={fmt_mb(item['core_bytes']):>9}, vendor={fmt_mb(item['vendor_bytes']):>10}, files={item['files']})"
        )

    print("\n--- Footprint by Extension (Top 10) ---")
    for item in report["by_extension"][:10]:
        print(f"  {item['ext']:<12} {fmt_mb(item['bytes']):>10}  ({item['count']} files)")

    print(f"\n--- Largest Files (Top {len(report['largest_files'])}, threshold >= {s['threshold_mb']} MiB: {s['over_threshold_count']}) ---")
    for item in report["largest_files"]:
        tag = "[vendor]" if item["vendor"] else "[core]  "
        print(f"  {item['mb']:6.2f} MiB  {tag}  {item['path']}")

    print("\n--- Rolling Maintenance Queue (Topics with `seed` notes) ---")
    for item in report["maturity_by_topic"]:
        if item["seed"] > 0 or item["draft"] > 0:
            pct = (item["completed"] / item["total"] * 100) if item["total"] else 0.0
            print(
                f"  {item['topic']:<44} total={item['total']:3d} | "
                f"completed={item['completed']:2d} draft={item['draft']:2d} seed={item['seed']:2d} ({pct:4.0f}%)"
            )


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="审计 blog/ 知识库的资产体积分布与笔记成熟度队列。")
    parser.add_argument("--blog-dir", default=str(repo_root / "blog"), help="知识库路径，默认 <repo>/blog。")
    parser.add_argument("--top", type=int, default=15, help="展示前 N 个最大文件（默认 15）。")
    parser.add_argument("--threshold-mb", type=float, default=10.0, help="大文件统计阈值 MiB（默认 10.0）。")
    parser.add_argument("--json", action="store_true", dest="as_json", help="输出 JSON 格式报告。")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    blog_dir = Path(args.blog_dir).resolve()
    report = audit_blog(blog_dir, top_n=args.top, threshold_mb=args.threshold_mb)
    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
