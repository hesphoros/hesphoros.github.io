---
title: Adding New Knowledge Topics & Notes Guide
aliases:
  - 新增知识库编写指南
  - 新建专题SOP手册
  - 知识库扩写指南
domain: meta
topic: meta
order: 3
status: completed
tags:
  - meta/guide
  - meta/standards
  - obsidian
  - workflow
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[99-meta/00-moc]]"
  - "[[style-guide]]"
  - "[[migration-plan]]"
  - "[[00-home-moc]]"
---

# Adding New Knowledge Topics & Notes Guide

> [!abstract] 核心概要
> 本手册是本知识库完成纯英文 `kebab-case` 领域重构后的**日常新增与扩写操作指南（SOP）**。无论你是手动在 Obsidian 中沉淀笔记，还是通过 AI Agent（调用工作区 Skill `vault-knowledge-author`）批量建设新专题，按本指南的 7 步流程与脚手架工具操作，即可确保新增内容天生符合规范并 100% 通过 `Lint Vault` CI 门禁。

所属模块：[[99-meta/00-moc|Meta MOC]] | 规范总则：[[style-guide|Style Guide]] | 全库首页：[[00-home-moc|Home MOC]]

---

## 一、落盘前决策树：新内容该放哪里？

```mermaid
flowchart TD
    START["产生新的知识 / 学习主题"] --> Q1{"内容是否还只是<br/>零散链接或未成型想法？"}
    Q1 -- 是 --> INBOX["放入 blog/00-inbox/<br/>status: seed<br/>（定期梳理归位）"]
    Q1 -- 否 --> Q2{"目标知识是否属于<br/>已有专题的补充？"}
    Q2 -- 是 --> EXISTING["归入对应 <domain>/<topic>/<br/>同步更新该专题 00-moc.md"]
    Q2 -- 否 --> Q3{"预计该主题是否会<br/>沉淀 ≥ 3 篇系统文档？"}
    Q3 -- "否 (1~2 篇)" --> SINGLE["放进最相近父专题目录<br/>如 02-languages/cpp/<slug>.md"]
    Q3 -- "是 (≥ 3 篇)" --> NEWTOPIC["在对应 NN-<domain>/ 下新建 <topic>/<br/>标配 00-moc.md + 01..NN-*.md + assets/"]
```

---

## 二、八大领域分类归属速查表

新增知识前先对照下表锁定唯一 `domain`（一级目录）与 `topic`（二级目录）：

| 一级目录 | YAML `domain` 值 | 涵盖主题范围 | 现有典型 `topic` 示例 |
| :--- | :--- | :--- | :--- |
| `00-inbox/` | `inbox` | 临时灵感、剪藏、未定型草稿 | `inbox` |
| `01-cs-fundamentals/` | `cs-fundamentals` | 数据结构算法、编码、差分/压缩、设计模式、计算机基础课程 | `algorithm`, `binary-diff`, `character-encoding`, `design-patterns`, `exam-408` |
| `02-languages/` | `languages` | 编程语言核心语法、运行时、标准库、第三方库生态 | `cpp`, `cpp-libraries`, `rust`, `go`, `python` |
| `03-systems-and-os/` | `systems-and-os` | 操作系统内核、文件系统、驱动、编译构建系统、硬件嵌入式 | `os-build-system`, `windows-internals`, `cmake-and-build`, `hardware-and-embedded` |
| `04-networking-and-security/` | `networking-and-security` | HTTP/API 协议、认证鉴权、密码学、RPC、高性能网络库 | `api-research`, `token-auth`, `ssl-tls`, `hmac`, `muduo`, `brpc`, `heartbeat-mechanism` |
| `05-architecture-and-plugins/` | `architecture-and-plugins` | 插件 ABI 架构、软件工程架构、自研框架与系统设计 | `clap-plugin-abi`, `engineering-structure`, `lusp-series` |
| `06-workflow-and-tools/` | `workflow-and-tools` | Git、GitHub Projects、文档工具、Agent Skills、研发提效 | `git`, `github-projects`, `agent-skills`, `doxygen`, `typora`, `windows-tweaks` |
| `07-study-and-exams/` | `study-and-exams` | 英语、外语备考及非计算机类专项学习 | `cet-4` |
| `99-meta/` | `meta` | 知识库规范、模板、迁移规划与博客元信息 | `meta` |

---

## 三、新增知识专题完整 7 步 SOP

### Step 1：使用脚手架一键初始化（推荐）

仓库工作区内置了零依赖脚手架脚本 `.agents/skills/vault-knowledge-author/scripts/scaffold_topic.py`，自动完成 `kebab-case` 校验、目录创建与标准 YAML Frontmatter 预填充：

```bash
# 场景 A：新建一整套多章节专题（自动生成 00-moc.md 与各章节骨架）
python3 .agents/skills/vault-knowledge-author/scripts/scaffold_topic.py topic \
  --domain 04-networking-and-security \
  --topic grpc-internals \
  --title "gRPC 协议与源码深度解析" \
  --alias "gRPC知识体系MOC" \
  --chapters \
    "01-http2-framing-and-multiplexing:01 - HTTP/2 帧协议与多路复用" \
    "02-protobuf-wire-format:02 - Protobuf 二进制编码原理" \
    "03-streaming-and-flow-control:03 - 流式通信与背压流控机制"

# 场景 B：在已有专题下新增一篇独立笔记
python3 .agents/skills/vault-knowledge-author/scripts/scaffold_topic.py note \
  --domain 02-languages \
  --topic rust \
  --slug ownership-and-lifetimes \
  --title "Rust 所有权、借用与生命周期详解" \
  --alias "Rust所有权" "Rust生命周期"
```

### Step 2：核对命名铁律（避开 90% 的 CI 拦截）
- **目录名与文件名**：100% 纯 ASCII 小写 `kebab-case`（正则 `^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$`），**零空格、零大写、零中文、零下划线、零标点**。
- **中文可读性交给元数据**：在 YAML Frontmatter 写清晰的中文 `title` 与常用中文 `aliases`，Obsidian 中输入 `[[中文别名]]` 依然支持自动补全。
- **附件归位**：本专题图片统一放入 `<topic>/assets/`，命名如 `assets/tls-handshake-sequence.png`；第三方克隆代码/词库/Skill 统一放入 `<topic>/vendor/<kebab-case-name>/`（CI 自动豁免 `vendor/` 内部上游命名）。

### Step 3：完善 YAML Frontmatter 必填字段
每篇笔记必须完整填写 7 个必填字段：
- `title`：完整展示标题（也是前端 `generate.py` 读取的首页标题）
- `domain`：一级领域 slug（**去掉 `NN-` 前缀**，如 `networking-and-security`）
- `topic`：二级专题 slug（如 `grpc-internals`）
- `status`：严格四选一（`seed` / `draft` / `completed` / `archived`）
- `tags`：全小写 `kebab-case` 层级标签（如 `network/grpc`, `protocol/http2`）
- `created` / `updated`：`YYYY-MM-DD` 格式日期

### Step 4：按高质量正文范式编写内容
1. 正文唯一一级标题 `# <Title>`（与 Frontmatter `title` 一致）；
2. 紧接 `> [!abstract] 核心概要` Callout（`generate.py` 会自动从中抽取网站摘要卡片！）；
3. 顶部与底部保留清晰的模块导航行（所属 MOC / 上一篇 / 下一篇）；
4. 架构、时序与状态机优先使用 **Mermaid** 图表（`flowchart` / `sequenceDiagram` / `stateDiagram-v2`）；
5. **跨专题引用 `00-moc.md` 必须带完整路径前缀消歧**：
   - ✅ `[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]]`
   - ❌ `[[00-moc]]`（跨专题裸链会触发 `ambiguous-wikilink` 报错！）
   - 在 Markdown 表格内写带别名的双链时，用 `\|` 转义管道符：`[[path/to/00-moc\|显示名]]`。

### Step 5：接入知识网络（双向关联）
- **登记总导航**：若新增了独立专题，将其入口添加到 [[00-home-moc|Home MOC]] 的核心专题导航表中；
- **建立双向链接**：在 `related:` 字段和正文末尾主动关联已有前置/延伸模块（例如写 gRPC 时关联 `07-https-tls-and-http-evolution` 与 `ssl-tls-overview`）。

### Step 6：本地跑通双门禁校验（提交前必做）
```bash
# 1. 全库命名、Frontmatter、双链与图片完整性校验（必须 0 errors）
python3 scripts/lint_vault.py --no-orphans

# 2. 验证前端静态索引生成无异常
python3 generate.py --dry-run
```

### Step 7：规范 Git 提交与推送
- 使用 Conventional Commits 格式：`docs(<topic>): 新增 <专题名> 知识体系文档`；
- 单个二进制文件严禁超过 50MB（大 PDF/视频走外部链接或 `.gitignore` 忽略）；
- 若未来发生大规模目录重命名推送，使用 `git -c pack.useSparse=false push origin main` 避免 Git 稀疏遍历重复上传历史大文件。

---

## 四、配合 AI Agent 一键扩写知识库

本仓库已在 `.agents/skills/vault-knowledge-author/` 内置专属工作区 Skill，并在根目录配置了 `AGENTS.md` 规则。

以后你只需要直接对 AI Agent 说类似：
- *“帮我在知识库里新增一个 eBPF 内核可观测性专题，拆成 5 篇深度文档”*
- *“在 Rust 专题下补充一篇异步运行时 Tokio 原理详解”*
- *“把 `00-inbox/` 里的草稿整理成正式笔记并归位”*

Agent 会自动激活 `vault-knowledge-author` Skill，完成 **领域归类 → 脚手架建档 → 深度内容编写 → `00-home-moc` 挂接 → `lint_vault.py` & `generate.py` 双校验** 的全自动闭环！

---

## 五、关联文档

- **返回元规范总览**：[[99-meta/00-moc|Meta MOC]]
- **核心架构与命名规范**：[[style-guide|Style Guide]]
- **标准模板**：[[note-template]] | [[moc-template]]
- **全库首页**：[[00-home-moc|Home MOC]]
