---
title: Knowledge Base Architecture & Style Guide
aliases:
  - 知识库架构与命名规范
  - 博客文档编写规范
  - Vault Style Guide
  - kebab-case 规范
domain: meta
topic: meta
order: 1
status: completed
tags:
  - meta/standards
  - meta/naming-convention
  - obsidian
  - dataview
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-moc]]"
  - "[[migration-plan]]"
  - "[[note-template]]"
  - "[[moc-template]]"
---

# Knowledge Base Architecture & Style Guide

> [!abstract] 核心目标
> 本规范旨在彻底解决 [hesphoros.github.io#4](https://github.com/hesphoros/hesphoros.github.io/issues/4) 提出的路径空格与目录混乱问题，为整个 Obsidian Vault（`blog/`）与前端博客构建链路建立一套**纯英文 `kebab-case`、领域分层清晰、元数据统一、可自动化校验**的长期演进标准。

所属模块：[[00-moc]] | 迁移执行方案：[[migration-plan]]

---

## 一、顶层目录架构（2 层领域分类树 · 纯英文 `kebab-case`）

彻底废弃扁平的 `About [space]XXX` 命名方式，采用 **“一级稳定领域（带两位编号） + 二级专题目录（纯语义 `kebab-case`）”** 两层主结构：

- **一级目录（Domain）**：固定在 8–10 个以内，使用 `NN-<domain>` 锁定侧边栏逻辑顺序。
- **二级目录（Topic）**：按知识主题聚类，**不加数字前缀**，允许随时自由扩展、合并而无需重排兄弟目录。
- **三级目录（仅在大型专题下按需使用）**：如 `cpp/reflection/`、`api-research/01-http-fundamentals/`，全库嵌套深度一般不超过 **3 层**。

```text
blog/
├── 00-home-moc.md                      # 全库总入口（基于 Dataview 自动聚合各领域进度）
├── 00-inbox/                           # 临时速记、未分类草稿（定期梳理归位）
├── 01-cs-fundamentals/                 # 计算机核心基础
│   ├── algorithm/
│   ├── binary-diff/
│   ├── character-encoding/
│   ├── design-patterns/
│   └── exam-408/
├── 02-languages/                       # 编程语言与标准生态
│   ├── cpp/                            # 语言核心、内存、并发、底层机制、反射与模板
│   ├── cpp-libraries/                  # spdlog、magic-enum、tabulate、opencv-dlib 等第三方库
│   ├── go/
│   ├── python/
│   └── rust/
├── 03-systems-and-os/                  # 操作系统、内核驱动、编译构建与嵌入式
│   ├── cmake-and-build/
│   ├── hardware-and-embedded/
│   ├── os-build-system/
│   └── windows-internals/
├── 04-networking-and-security/         # 网络协议、API 体系、高并发网络库与安全认证
│   ├── api-research/
│   ├── brpc/
│   ├── heartbeat-mechanism/
│   ├── high-perf-upload/
│   ├── hmac/
│   ├── muduo/
│   ├── ssl-tls/
│   └── token-auth/
├── 05-architecture-and-plugins/        # 系统架构、插件 ABI 与自研框架专题
│   ├── clap-plugin-abi/
│   ├── engineering-structure/
│   └── lusp-series/
├── 06-workflow-and-tools/              # 研发工程效率、版本控制与工具链
│   ├── agent-skills/
│   ├── doxygen/
│   ├── git/
│   ├── github-projects/
│   ├── typora/
│   └── windows-tweaks/
├── 07-study-and-exams/                 # 非技术类学习与考试专项
│   └── cet-4/
└── 99-meta/                            # 知识库元规范、迁移规划与 Obsidian 模板
    ├── 00-moc.md
    ├── about-this-blog.md
    ├── migration-plan.md
    ├── style-guide.md
    └── templates/
        ├── moc-template.md
        └── note-template.md
```

---

## 二、路径、文件与附件命名规范（强制标准）

### 1. 铁律：全路径纯 ASCII 小写 `kebab-case`
所有**目录名**与**文件名**必须严格符合正则表达式：

```regex
^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$
```

| 类别 | 强制命名规则 | 正确示例 | 严禁写法 |
| :--- | :--- | :--- | :--- |
| **一级领域目录** | `NN-kebab-case` | `04-networking-and-security/` | `AboutAPIEngine/`、`About Git Usage/` |
| **二级专题目录** | `kebab-case`（无前缀 `About`） | `token-auth/`、`ssl-tls/`、`windows-internals/` | `About SSL TSL/`、`About NFTS/`、`About __builtin_.md/` |
| **专题总览 MOC** | 固定命名为 `00-moc.md` | `token-auth/00-moc.md` | `00-Token知识体系MOC.md`、`README.md` |
| **系列章节文档** | `NN-concise-english-slug.md` | `02-jwt-and-jose-spec.md` | `02-JWT与JOSE规范家族深度解析：....md` |
| **单篇独立文档** | `concise-english-slug.md` | `calling-convention.md`、`ntfs-overview.md` | `Git status 显示已修改但 git diff 为空.md` |
| **图片与附件** | 放入**当前专题目录下的 `assets/`**，小写连字符命名 | `token-auth/assets/oauth2-pkce-flow.png` | `blog/Pasted image 20260106183858.png` |

> [!tip] 英文文件名如何在 Obsidian 中保留极佳的中文检索与双链体验？
> **物理路径只负责稳定，展示标题交给元数据！**
> 1. 每篇文档的 YAML Frontmatter 必须填写清晰的中文 `title` 与常用中文 `aliases`（如 `aliases: [JWT深度解析, JOSE规范]`）；
> 2. 在 Obsidian 中输入 `[[JWT深度解析]]`，编辑器会自动补全并渲染为中文别名链接 `[[02-jwt-and-jose-spec|JWT深度解析]]`；
> 3. 同时彻底消除 Git 八进制中文转义、URL `%20`/`%E4%B8%AD` 乱码、Shell 脚本空格断词与跨平台（Windows/macOS/Linux）大小写不敏感冲突！

### 2. 专题内文件组织标准
- **单篇知识点**（如 `hmac`、`raii`）：不要为了 1 篇短笔记强行建深层目录，可直接作为 `topic.md` 放入对应父领域（如 `02-languages/cpp/raii.md`）；当某一主题积累达到 **≥ 3 篇关联笔记** 时，再升级为独立子目录并配备 `00-moc.md`。
- **大体积二进制资源红线**：PDF 教材、大型压缩包、录屏视频等尽量不直接提交入 Git 仓库（避免仓库体积永久膨胀），优先通过外部网盘/Release 链接或 Git LFS 管理。

---

## 三、统一 YAML Frontmatter 元数据规范

全库所有 Markdown 文档（模板文件除外）必须在文件顶部包含标准 YAML Frontmatter，以全面激活 Obsidian **Dataview** 动态看板与前端自动提取能力：

```yaml
---
title: JWT 与 JOSE 规范家族深度解析          # [必填] 完整展示标题（中英均可）
aliases:                                     # [推荐] 中文/英文搜索与双链别名
  - JWT深度解析
  - JOSE规范家族
domain: networking-and-security              # [必填] 对应一级领域 slug（去掉 NN- 前缀）
topic: token-auth                            # [必填] 对应二级专题 slug
order: 2                                     # [可选] 系列文档顺序（MOC 固定为 0）
status: completed                            # [必填] 生命周期四态：seed | draft | completed | archived
tags:                                        # [必填] 层级标签，全小写 kebab-case
  - security/jwt
  - protocol/oauth2
rfc:                                         # [可选] 关联 RFC / 规范编号
  - RFC 7519
created: 2026-12-30                          # [必填] YYYY-MM-DD
updated: 2026-12-31                          # [必填] YYYY-MM-DD
related:                                     # [推荐] 跨笔记双链（使用规范别名）
  - "[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]]"
---
```

### 1. `status` 四态生命周期定义
| 状态值 | 含义 | 适用阶段 |
| :--- | :--- | :--- |
| **`seed`** | 零散摘录、外部链接、待整理的初始想法（类似 `00-inbox/`） | 刚开始记录、尚未系统化 |
| **`draft`** | 已有主体结构但仍需补充案例、代码或校对 | 编写重构中 |
| **`completed`** | 结构完整、逻辑自洽、完成链接与排版校对的高质量文档 | 可直接作为长期参考与对外发布 |
| **`archived`** | 过时技术版本、历史留档或已合并替代的旧笔记 | 仅作历史检索保留 |

### 2. 层级标签规范（Hierarchical Tags）
- 统一全小写 `kebab-case`，鼓励使用两级斜杠分组（如 `lang/cpp`、`security/oauth2`、`os/windows`、`tool/git`、`cs/encoding`、`meta/moc`），避免标签池失控膨胀。

---

## 四、正文排版与写作规范

1. **一级标题唯一性**：正文只允许一个 `# <Title>`，内容与 Frontmatter 的 `title` 保持一致。
2. **摘要与导览头**：专题正文开头使用 Obsidian `> [!abstract] 核心概要` Callout 交代核心问题，紧接一行模块导航（所属 MOC / 上一篇 / 下一篇）。
3. **图表优先于大段纯文本**：状态机、协议时序、分层架构统一使用 **Mermaid**（`flowchart` / `sequenceDiagram` / `stateDiagram-v2`），尽量减少易失效的外部截图。
4. **双链消歧规范**：由于不同专题下都会存在 `00-moc.md`，跨专题引用另一个模块的 MOC 时，**必须携带相对路径前缀 + 别名**，例如：`[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]]`，杜绝 Obsidian 同名链接歧义！

---

## 五、自动化质量门禁与构建适配要求

为确保规范长期不腐化，后续在 `scripts/` 下配套两项工程保障：

1. **自动化检查脚本 `scripts/lint_vault.py`**（支持本地运行及 GitHub Actions CI 拦截）：
   - **路径检查**：阻断任何包含空格、大写字母、中文或非法符号的新增路径，阻断以 `.md` 命名的目录；
   - **Frontmatter 检查**：验证必填字段（`title` / `domain` / `topic` / `status` / `tags` / `created` / `updated`）及合法枚举值；
   - **链接完整性检查**：全库扫描 `[[wikilink]]` 与图片相对路径，确保 **0 断链、0 重名歧义**；
   - **孤立附件检查**：报告未被任何文档引用的 `assets/` 图片文件。
2. **前端生成脚本 `generate.py` 适配**：
   - 解析 `.md` 时优先读取 YAML Frontmatter 中的 `title`（跳过 `---` 元数据块再提取正文摘要），并支持根据 `status: completed` 按需筛选对外展示文章；
   - 移除因历史空格被迫引入的 `.replace(' ', '_')` 临时补丁逻辑。

---

## 六、关联文档

- **返回总览**：[[00-moc]]
- **全量映射与四阶段迁移方案**：[[migration-plan]]
- **标准模板**：[[note-template]] | [[moc-template]]
