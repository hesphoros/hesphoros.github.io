---
description: Repository rules for hesphoros.github.io and its Obsidian knowledge vault under blog/.
---

# Repository Agent Guidelines (`hesphoros.github.io`)

## 1. Knowledge Vault (`blog/`) Authoring Rules

- Whenever adding, expanding, refactoring, or reorganizing knowledge topics or Markdown notes under `blog/`, activate and follow the workspace skill [vault-knowledge-author](.agents/skills/vault-knowledge-author/SKILL.md).
- **Strict Pure-English `kebab-case` Paths**: Every directory and file under `blog/` (excluding third-party subtrees inside `<topic>/vendor/<repo>/`) MUST match `^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$`. Put Chinese display titles and search aliases in YAML Frontmatter (`title`, `aliases`).
- **Two-Level Domain Architecture**: Place notes under the established domains (`00-inbox/`, `01-cs-fundamentals/` through `07-study-and-exams/`, `99-meta/`). Never create legacy `About <Topic>` top-level folders or loose files in `blog/` root (only `00-home-moc.md` belongs at `blog/` root).
- **Mandatory Frontmatter & Link Disambiguation**: Every note must include `title`, `domain`, `topic`, `status` (`seed | draft | completed | archived`), lowercase `tags`, `created`, and `updated`. Always path-qualify cross-topic `00-moc` wikilinks (e.g. `[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]]`).

## 2. Verification Gate (Required Before Finishing Any `blog/` Change)

Run both commands from the repository root and ensure **0 errors**:

```bash
python3 scripts/lint_vault.py --strict-warnings
python3 generate.py --dry-run
```

## 3. Git & Build Artifact Hygiene

- Never commit `blog/.obsidian/`, `public/desktop_*.json`, `public/map.json`, `/docs/`, or binaries larger than 50 MB.
- For commits that rename many top-level directories, push with `git -c pack.useSparse=false push origin main` to avoid redundant blob re-uploads.
