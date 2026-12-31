---
name: vault-knowledge-author
description: >-
  Guides authoring, expanding, scaffolding, and reorganizing technical knowledge
  topics and Markdown notes in the hesphoros.github.io Obsidian vault (blog/).
  Use this skill whenever the user asks to add a new knowledge topic, write or
  expand study notes, organize inbox drafts, refactor vault documents, or create
  a MOC in blog/.
---

# Vault Knowledge Author (`hesphoros.github.io/blog`)

Follow this workflow whenever adding, expanding, or restructuring documentation inside `blog/` so all new knowledge strictly adheres to the repository's pure-English `kebab-case` domain architecture and passes the `Lint Vault` CI gate with zero errors.

## Prerequisites & References

- Read [Domain Taxonomy & Schema Reference](./references/domain-taxonomy.md) to pick the exact target `domain`, `topic`, Frontmatter fields, and wikilink disambiguation rules.
- Full human-facing standards live in `blog/99-meta/style-guide.md` and `blog/99-meta/adding-knowledge-guide.md`.

## Step-by-Step Workflow

### 1. Classify Scope & Target Location

1. Determine whether the request is:
   - **Temporary/unstructured capture** -> `blog/00-inbox/<slug>.md` (`status: seed`).
   - **Addition to an existing topic** -> locate the existing directory under `blog/01-*`..`blog/07-*` (inspect via `ls` first to avoid creating duplicate topics).
   - **New standalone topic (planned >= 3 notes)** -> create `blog/<NN-domain>/<topic-slug>/` with `00-moc.md` and ordered chapter files `01-<slug>.md`..`NN-<slug>.md`.
   - **Small 1-2 note topic** -> place inside the closest parent topic directory instead of creating a tiny single-file top-level folder.
2. Verify all proposed directory and file names strictly match pure ASCII lowercase `kebab-case`:
   `^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$`
   - Never use spaces, uppercase letters, underscores, Chinese characters, or special punctuation in file/directory paths.
   - Put Chinese display titles and search terms in YAML `title` and `aliases`.

### 2. Scaffold Files (Recommended)

Use the built-in zero-dependency scaffolder [scaffold_topic.py](./scripts/scaffold_topic.py) to guarantee compliant paths and Frontmatter from the start:

```bash
# Scaffold a full multi-chapter topic with 00-moc.md
python3 .agents/skills/vault-knowledge-author/scripts/scaffold_topic.py topic \
  --domain <NN-domain> \
  --topic <topic-slug> \
  --title "<专题中文/英文标题>" \
  --alias "<中文MOC别名>" \
  --chapters "01-<slug>:<章节标题>" "02-<slug>:<章节标题>"

# Scaffold a single note inside an existing topic
python3 .agents/skills/vault-knowledge-author/scripts/scaffold_topic.py note \
  --domain <NN-domain> \
  --topic <topic-slug> \
  --slug <note-slug> \
  --title "<文章完整标题>" \
  --alias "<中文别名>"
```

### 3. Author High-Signal Technical Content

1. **Frontmatter completeness**: Ensure every `.md` file contains `title`, `aliases`, `domain` (without the `NN-` prefix), `topic`, `order` (for series; `0` for `00-moc.md`), `status` (`seed | draft | completed | archived`), lowercase `tags` (hierarchical `category/tag` preferred), `created` (`YYYY-MM-DD`), `updated` (`YYYY-MM-DD`), and `related`.
2. **Document structure**:
   - Single `# <Title>` heading matching Frontmatter `title`.
   - Opening `> [!abstract] 核心概要` callout (automatically extracted by `generate.py` for website preview cards).
   - Top & bottom navigation bar linking the topic's `00-moc.md` and previous/next chapters.
   - Prefer Mermaid diagrams (`flowchart`, `sequenceDiagram`, `stateDiagram-v2`) over external screenshots; keep local images in `<topic>/assets/<kebab-case>.png`.
   - Place any third-party cloned repositories, skills, or datasets under `<topic>/vendor/<kebab-case-repo>/` (never mix upstream files with vault notes).
3. **Wikilink hygiene**:
   - **Always path-qualify `00-moc` links across topics** to prevent ambiguity: `[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]]`.
   - Inside Markdown tables, escape the alias pipe as `\|`: `[[path/to/00-moc\|显示名]]`.
   - Never link to headings that do not exist; verify anchor spelling matches target headings.

### 4. Wire Into the Knowledge Graph

1. If a new topic or major chapter was added, update its topic `00-moc.md` (Mermaid map, chapter table, quick-lookup index).
2. If a brand-new topic directory was created, add a row to `blog/00-home-moc.md` under the domain navigation table and its `related:` frontmatter.
3. Add reciprocal links to relevant prerequisite/companion notes already in `blog/`.

### 5. Mandatory Validation Gate

Run **both** validation commands from the repository root before finishing. Do not report completion until both exit with code `0` and `errors=0`:

```bash
python3 scripts/lint_vault.py --no-orphans
python3 generate.py --dry-run
```

If any newly added image triggers `orphan-asset` or `missing-asset`, verify with `python3 scripts/lint_vault.py --paths blog/<NN-domain>/<topic>` and fix immediately.

### 6. Git Hygiene (When User Asks to Commit / Push)

- Never commit `blog/.obsidian/`, `public/desktop_*.json`, `public/map.json`, or `/docs/`.
- Avoid committing binaries > 50 MB (add to `.gitignore` or store externally).
- Use Conventional Commits: `docs(<topic>): <concise summary>`.
- If a commit renames many top-level directories, push with `git -c pack.useSparse=false push origin main` so Git does not re-upload unchanged renamed blobs.
