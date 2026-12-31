---
title: Asset Slimming & GitHub Projects Rolling Maintenance Guide
aliases:
  - 资产瘦身与滚动维护指南
  - 仓库瘦身与GitHub Projects运维手册
  - Rolling Maintenance Guide
domain: meta
topic: meta
order: 4
status: completed
tags:
  - meta/maintenance
  - meta/assets
  - github-projects
  - workflow
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[99-meta/00-moc]]"
  - "[[style-guide]]"
  - "[[adding-knowledge-guide]]"
  - "[[06-workflow-and-tools/github-projects/00-moc]]"
  - "[[06-workflow-and-tools/git/00-moc]]"
---

# Asset Slimming & GitHub Projects Rolling Maintenance Guide

> [!abstract] 核心概要
> 知识库完成架构重构只是起点，真正决定它能否长期保持高质量的是两套可持续机制：**资产瘦身防膨胀**（让 Git 仓库保持轻量、零冗余、零大文件推爆）与 **GitHub Projects 长期滚动维护**（将 190+ 篇存量 `seed` 笔记与新专题需求纳入双周节奏稳步推进）。本手册记录现网资产基线、分级瘦身策略、自动化审计脚本以及线上看板 **Project #5（Hesphoros Knowledge Vault）** 的标准运维流程。

所属模块：[[99-meta/00-moc|Meta MOC]] | 新增指南：[[adding-knowledge-guide|新增知识库操作指南]] | Projects 教程：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects MOC]]

---

## 一、资产容量基线与三级瘦身策略

### 1. 一键运行资产与成熟度审计脚本

随时在仓库根目录运行 [audit_assets.py](file:///Users/hesphoros/codespace/hesphoros.github.io/scripts/audit_assets.py) 获取最新体积与 `seed` 队列全景：

```bash
# 查看各专题体积占比、扩展名分布、Top 15 最大文件与 seed 升级队列
python3 scripts/audit_assets.py

# 自定义展示 Top 25 大文件与 5 MiB 阈值，或导出 JSON
python3 scripts/audit_assets.py --top 25 --threshold-mb 5
python3 scripts/audit_assets.py --json
```

### 2. 当前仓库体积结构诊断（2026-12-31 基线）

| 区域 | 磁盘体积 | 主要构成 | 瘦身优先级 |
| :--- | :---: | :--- | :---: |
| `07-study-and-exams/cet-4/` | ~736 MiB | `vendor/english-vocabulary/` 全量词库（托福/GRE/SAT/专八/四六级 `jsonl` + `tsv` 双格式重复） | 🔴 **最高收益（外迁即减重 > 75%）** |
| `03-systems-and-os/windows-internals/` | ~139 MiB | 97 MiB 本地 `.gitignore` 参考书 + `windows-internals-4th-edition.pdf` (11.8 MiB) + NTFS PDF | 🟡 **中（PDF 外迁至 Release）** |
| `01-cs-fundamentals/exam-408/` | ~68 MiB | 433 张正常引用的复习图解（`.png` / `.gif`） | 🟢 **保留（有效核心学习资产）** |
| `02-languages/cpp/` | ~34 MiB | `template-metaprogramming/assets/` 下 5 本 PDF 电子书（含 4 份重复版本的 Modern C++ Design） | 🟡 **中（去重或外迁至 Release）** |
| **其余 20+ 个技术专题合计** | **< 5 MiB** | 纯 Markdown + Mermaid + 精简截图 | ✅ **极度健康** |

### 3. 三级资产瘦身操作准则

#### A 级（自动化常态守门 · 已生效）
- **孤立图片零容忍**：CI 已开启 `python3 scripts/lint_vault.py --strict-warnings`，任何未被 Markdown（`![](...)`、`![[...]]`、HTML `<img src=...>`）引用的本地图片都会直接阻断提交。
- **50 MiB 单文件红线**：`lint_vault.py` 内置 `--max-file-mb 50` 校验，任何未列入 `.gitignore` 且超过 50 MiB 的非 `vendor` 文件无法通过检查。
- **构建产物隔离**：`public/desktop_*.json`、`public/map.json`、`public/blog-assets/` 与 `/docs/` 均已纳入 `.gitignore`，可用 `python3 scripts/clean_generated_json.py --yes` 一键清空。

#### B 级（按需外迁大体积 PDF 与第三方语料）
当决定彻底卸载仓库里的第三方大词库或 PDF 电子书时，推荐走 **GitHub Release 托管 + 笔记留外链**（免费、不占 Git 对象库、国内可通过代理稳定下载）：
1. 在本仓库创建一个长期资源标签 Release（例如 `vault-resources-v1`），上传 PDF 教材或打包后的词库压缩包；
2. 在对应专题笔记（如 `02-languages/cpp/template-metaprogramming/learning-roadmap.md` 或 `07-study-and-exams/cet-4/resources.md`）记录下载链接；
3. 从工作区 `git rm` 移除本地大文件（或把目录加入 `.gitignore` 仅本地保留）。

#### C 级（仅当需要压缩 `.git/` 历史体积时执行）
`git rm` 只会减小未来拉取的工作区体积，旧对象仍留在 `.git/` 历史中。若后续希望将 `.git/`（当前 ~478 MiB）瘦身至 < 50 MiB，在确认无未合并分支且做好本地备份后，参考 [[04-undo-recovery-reflog-and-bisect|Git 数据救援与 filter-repo 指南]] 执行：
```bash
# 示例：从全历史彻底剥离指定大目录（需先备份仓库，执行后会重写提交哈希）
git filter-repo --invert-paths \
  --path "blog/07-study-and-exams/cet-4/vendor/english-vocabulary" \
  --path "blog/About CET-4/english-vocabulary"
git push --force-with-lease origin main
```

---

## 二、GitHub Projects 长期滚动维护体系（Project #5）

### 1. 线上看板架构：`Hesphoros Knowledge Vault`

已基于 [[04-insights-metrics-and-blueprints|GitHub Projects 个人知识库蓝图 A]] 在账号下配置正式看板：**[Hesphoros Knowledge Vault (Project #5)](https://github.com/users/hesphoros/projects/5)**，并与本仓库 `hesphoros/hesphoros.github.io` 关联。

#### 自定义字段模型（与 `blog/` 目录架构 1:1 对齐）
| 字段名 | 类型 | 选项 / 规则 | 用途 |
| :--- | :--- | :--- | :--- |
| **`Status`** | Single Select | `Todo` / `In Progress` / `Done` | 看板主工作流列（建议 `In Progress` 设置 **WIP 上限 = 2**） |
| **`Domain`** | Single Select | `01-cs-fundamentals` ~ `07-study-and-exams`, `99-meta` | 与一级目录完全一致，支持 `Slice by Domain` 秒级切片 |
| **`Priority`** | Single Select | `P0 - Urgent` / `P1 - High` / `P2 - Medium` / `P3 - Low` | 聚焦最高投入产出比任务 |
| **`Task Type`** | Single Select | `New Topic` / `Seed Upgrade` / `Asset Hygiene` / `Tooling & CI` | 区分新选题、存量精修、资产治理与工具升级 |
| **`Target Date`** | Date | `YYYY-MM-DD` | 驱动 Roadmap 时间轴与逾期筛选（`target-date:<@today`） |

#### 推荐在网页端固化的 4 个持久化视图
1. **`🎯 Focus Board`（Board）**：按 `Status` 分列，`Slice by: Domain`，日常推进只盯当前 `In Progress` 的 1–2 张卡片；
2. **`🌱 Seed Upgrade Queue`（Table）**：Filter `task-type:"Seed Upgrade" -status:Done`，按 `Priority` 分组，稳步清空存量 `seed`；
3. **`🧹 Asset & Tooling`（Table）**：Filter `task-type:"Asset Hygiene","Tooling & CI" -status:Done`，追踪瘦身与工具迭代；
4. **`🗺️ Learning Roadmap`（Roadmap）**：绑定 `Target Date`，按季度查看知识体系演进全貌。

#### 已在 Project #5 → Workflows 开启的内置自动化（UI 一键启用）
- **`Auto-add to project`**：仓库选 `hesphoros/hesphoros.github.io`，条件 `is:issue is:open`（今后用新模板提的 Issue 自动入板！）
- **`Item added to project`**：自动设 `Status = Todo`
- **`Item closed`**：自动设 `Status = Done`（Commit / PR 写 `Closes #xx` 即自动闭环）
- **`Auto-archive items`**：自动归档 `is:closed updated:<@today-30d`（注：GitHub 内置 Auto-archive 仅支持 `is:` / `reason:` / `updated:`，不支持 `status:` 字段；配合已开启的 `Item closed → Done` 规则，等效于已闭环满 30 天自动归档）

---

### 2. 标准化 Issue 模板联动（`.github/ISSUE_TEMPLATE/`）

仓库已内置 3 套结构化表单模板，新建 Issue 时直接点选即可对齐规范与看板：
- **📚 New Knowledge Topic**（`new-topic.yml`）：新建完整专题（选 Domain、填 `kebab-case` slug、列章节规划、带双门禁验收清单）
- **✨ Upgrade Seed Topic**（`seed-upgrade.yml`）：将存量 `seed` 专题重构升级为 `completed`
- **🧹 Asset Slimming & Repo Hygiene**（`asset-hygiene.yml`）：追踪大文件外迁与仓库瘦身

---

### 3. 双周 30 分钟滚动维护节奏（Rolling Maintenance Ritual）

每两周周末执行一次轻量例行维护，即可让知识库常年保持“零腐化 + 稳定增厚”：

1. **清空 `00-inbox/`（5 分钟）**：将近两周临时摘录整理归位到对应 `NN-<domain>/<topic>/` 或删掉过时碎片；
2. **跑一次资产与成熟度体检（5 分钟）**：
   ```bash
   python3 scripts/audit_assets.py
   python3 scripts/lint_vault.py --strict-warnings
   ```
3. **在 Project #5 挑选下期 1–2 个目标（10 分钟）**：
   - 从 `Seed Upgrade Queue` 挑 1 个存量专题（如 `muduo`、`hmac`、`design-patterns` 或 `cpp` 子模块）升级为 `completed`；
   - 或从 `New Topic` 挑 1 个新专题（如 Issue #6 跨平台 CLI、Issue #3 Modern C++、`api-research/02-restful-api-design`）移入 `In Progress`；
4. **收尾闭环（10 分钟）**：完成编写后在 Commit 中写 `Closes #<issue>` 推送，`Lint Vault` CI 自动校验通过、Project #5 卡片自动滑入 `Done`、`AutoUpdate` 自动发布上线！

---

## 三、关联文档

- **返回元规范总览**：[[99-meta/00-moc|Meta MOC]]
- **新增知识库 SOP**：[[adding-knowledge-guide|新增知识库操作指南]]
- **GitHub Projects 完整教程**：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]]
- **Git 历史瘦身与救援**：[[04-undo-recovery-reflog-and-bisect|Git撤销回退与数据救援]]
