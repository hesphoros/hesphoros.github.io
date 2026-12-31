# Domain Taxonomy & Schema Reference

Quick reference for the `vault-knowledge-author` skill.

## 1. Official Domain Directories

Always map `domain` in YAML Frontmatter to the directory slug **without** the `NN-` prefix:

| Directory under `blog/` | YAML `domain` | Scope & Existing Topics |
| :--- | :--- | :--- |
| `00-inbox/` | `inbox` | Unsorted captures, scratch notes, temporary assets (`assets/`) |
| `01-cs-fundamentals/` | `cs-fundamentals` | `algorithm`, `binary-diff`, `character-encoding`, `design-patterns`, `exam-408` |
| `02-languages/` | `languages` | `cpp` (core, allocator, atomic, branch-prediction, lazy-importer, reflection, templates, type-traits, structured-binding), `cpp-libraries` (`magic-enum`, `opencv-dlib`, `spdlog`, `tabulate`), `go`, `python`, `rust` |
| `03-systems-and-os/` | `systems-and-os` | `cmake-and-build`, `hardware-and-embedded` (`flipperzero-dev`), `os-build-system`, `windows-internals` (`driver-development`, `ntfs`, `srv03rtm-on-win11`) |
| `04-networking-and-security/` | `networking-and-security` | `api-research` (`01-http-fundamentals`..`11-api-knowledge-base`), `brpc`, `heartbeat-mechanism`, `high-perf-upload`, `hmac`, `muduo`, `ssl-tls`, `token-auth` |
| `05-architecture-and-plugins/` | `architecture-and-plugins` | `clap-plugin-abi`, `engineering-structure`, `lusp-series` (`kernel-core`, `lusp-net`, `lncf`) |
| `06-workflow-and-tools/` | `workflow-and-tools` | `agent-skills`, `doxygen`, `git`, `github-projects`, `typora`, `windows-tweaks` |
| `07-study-and-exams/` | `study-and-exams` | `cet-4` (user study notes + `vendor/` datasets) |
| `99-meta/` | `meta` | `00-moc.md`, `style-guide.md`, `adding-knowledge-guide.md`, `migration-plan.md`, `about-this-blog.md`, `welcome.md`, `templates/` |

## 2. Mandatory YAML Frontmatter Schema

```yaml
---
title: "完整标题（中文或英文）"
aliases:
  - 中文检索别名
domain: networking-and-security
topic: token-auth
order: 1
status: completed        # ONLY: seed | draft | completed | archived
tags:
  - security/jwt         # lowercase kebab-case; '/' allowed for hierarchy
created: 2026-12-31      # YYYY-MM-DD
updated: 2026-12-31      # YYYY-MM-DD
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
---
```

## 3. Linter Rules Enforced by `scripts/lint_vault.py` & CI

- **Paths**: `^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$` for all dirs/files outside `vendor/` subtrees; directories must never end in `.md`; only `00-home-moc.md` is allowed directly under `blog/`.
- **Frontmatter**: All 7 required fields (`title`, `domain`, `topic`, `status`, `tags`, `created`, `updated`) non-empty; valid `status`; `YYYY-MM-DD` dates; lowercase `kebab-case` tags.
- **Wikilinks**: Zero missing targets, zero ambiguous stems (always qualify `00-moc` as `<NN-domain>/<topic>/00-moc`), valid heading anchors.
- **Assets**: Every relative Markdown/Obsidian image link must exist; keep topic images inside `<topic>/assets/`.
- **Vendored third-party repos**: Must live under `<topic>/vendor/<kebab-case-repo>/` (lint skips upstream internals inside `vendor/`).
