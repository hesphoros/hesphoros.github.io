---
title: Knowledge Vault Roadmap & TODO
aliases:
  - 知识库待办清单
  - 知识库演进路线与TODO
  - Vault TODO
domain: meta
topic: meta
order: 5
status: completed
tags:
  - meta/todo
  - meta/roadmap
  - github-projects
  - maintenance
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[99-meta/00-moc]]"
  - "[[00-home-moc]]"
  - "[[rolling-maintenance-guide]]"
  - "[[adding-knowledge-guide]]"
  - "[[06-workflow-and-tools/github-projects/00-moc]]"
---

# Knowledge Vault Roadmap & TODO

> [!abstract] 核心概要
> 本页汇总 `hesphoros.github.io` 知识库在完成纯英文 `kebab-case` 重构、双门禁 CI、Obsidian→Web 渲染与 **GitHub Project #5（Hesphoros Knowledge Vault）** 全自动 Workflow 之后的四大演进路线与详细待办清单（TODO），并与线上看板 [Project #5](https://github.com/users/hesphoros/projects/5) 的 `Todo` 列保持 1:1 双向同步。

所属模块：[[99-meta/00-moc|Meta MOC]] | 运维手册：[[rolling-maintenance-guide|资产瘦身与滚动维护指南]] | 新增 SOP：[[adding-knowledge-guide|新增知识库操作指南]] | 线上看板：[Project #5](https://github.com/users/hesphoros/projects/5)

---

## 一、当前基线快照（2026-12-31）

| 指标 | 当前值 | 目标状态 |
| :--- | :---: | :--- |
| **仓库磁盘总占用**（`audit_assets.py`） | `975.86 MiB`（`core=240.84 MiB`, `vendor=735.01 MiB`） | 外迁大词库与重复 PDF 后压降至 `< 120 MiB` |
| **Markdown 成熟度分布** | `completed: 80` / `seed: 196`（完成度 `29%`） | 按双周节奏优先清空核心技术栈 `seed` |
| **质量门禁状态** | `lint_vault.py --strict-warnings` `0 errors / 0 warnings` | 永久保持双门禁零告警 |
| **GitHub Project #5 自动化** | **8 条 Workflow 已开启**（含 `Auto-add`、`Item added`、`Item closed`、`Auto-archive`） | 补齐 4 个持久化看板视图 |

---

## 二、路线 1：仓库资产大瘦身（P1 · 最高收益，直降 > 750 MiB）

> [!tip] 对应 Project #5 卡片
> `[Assets] 外迁 cet-4/vendor/english-vocabulary (~730 MiB) 与重复 PDF 教材至 GitHub Release`

### 1.1 外迁 `cet-4` 第三方大词库（预计释放 ~735 MiB）
- [ ] 运行 `python3 scripts/audit_assets.py --top 25` 确认 `blog/07-study-and-exams/cet-4/vendor/english-vocabulary/`（311 个文件，共 `734.97 MiB`，含托福/GRE/SAT/专八/四六级 `jsonl` 与 `tsv` 双份重复）文件清单
- [ ] 将 `english-vocabulary` 打包压缩为 `english-vocabulary-archive.tar.zst`（或 `.zip`），通过 `gh release create vault-resources-v1` 上传至 GitHub Release 托管
- [ ] 在 `blog/07-study-and-exams/cet-4/` 相关笔记中补充 Release 下载外链与本地解压说明
- [ ] 执行 `git rm -r blog/07-study-and-exams/cet-4/vendor/english-vocabulary/`，并在 `.gitignore` 保留本地还原路径（如需本地使用可按需解压不入库）

### 1.2 外迁并去重大体积 PDF 教材（预计释放 ~45 MiB）
- [ ] 核查 `blog/02-languages/cpp/template-metaprogramming/assets/` 下的 5 本 PDF（总计 `~33 MiB`，含 `modern-cpp-design-zh.pdf` `19.56 MiB` 及多份重复版本），去重后上传至 `vault-resources-v1` Release
- [ ] 核查 `blog/03-systems-and-os/windows-internals/srv03rtm-on-win11/assets/windows-internals-4th-edition.pdf`（`11.78 MiB`）与 NTFS PDF，同步托管至 Release 并在对应笔记改留外链
- [ ] 保留 `blog/01-cs-fundamentals/exam-408/` 的 433 张有效学习图解（`67 MiB`，核心复习资产不删）
- [ ] 验收：运行 `python3 scripts/lint_vault.py --strict-warnings` 与 `python3 generate.py --dry-run` 均报 0 错误

### 1.3 可选：`.git/` 历史对象瘦身（压缩仓库克隆体积至 < 50 MiB）
- [ ] 先做好完整本地镜像备份（`git clone --mirror`）并确认无未合并分支
- [ ] 参考 [[04-undo-recovery-reflog-and-bisect|Git 撤销回退与数据救援]] 使用 `git filter-repo --invert-paths` 剥离历史中的 `english-vocabulary` 与旧目录大二进制对象
- [ ] 使用 `git push --force-with-lease origin main` 推送并重新验证 GitHub Actions 全绿

---

## 三、路线 2：Project #5 P1 新专题建设（走通「Issue → 自动闭环」实战）

### 2.1 Issue #6：跨平台命令行指令体系（P1 · `06-workflow-and-tools`）
> 关联 Issue：[hesphoros.github.io#6](https://github.com/hesphoros/hesphoros.github.io/issues/6)

- [ ] 使用脚手架创建新专题 `blog/06-workflow-and-tools/cross-platform-cli/`（`00-moc.md` + 分章笔记）
- [ ] 拆分核心章节：
  - `01-shell-foundations-bash-zsh-powershell.md`：Bash / Zsh / PowerShell / CMD 核心语法与变量/管道差异对照
  - `02-filesystem-and-text-processing.md`：文件查找、文本过滤、权限与软硬链接跨平台对照（`find`/`fd`、`grep`/`rg`、`sed`/`awk` vs PowerShell 对象管道）
  - `03-process-network-and-diagnostics.md`：进程管理、端口监听、网络排障与系统监控（Linux / macOS / Windows 速查矩阵）
  - `04-package-managers-and-env-setup.md`：包管理（`apt`/`brew`/`winget`/`scoop`）、`PATH` 环境变量与终端工作流配置
- [ ] 接入 [[00-home-moc|Home MOC]]，通过双门禁校验后在 Commit 中写 `Closes #6`，验证 Project #5 自动将卡片移入 `Done`

### 2.2 Issue #3：`modern-cpp-in-practice` 现代 C++ 深化（P1 · `02-languages`）
> 关联 Issue：[hesphoros.github.io#3](https://github.com/hesphoros/hesphoros.github.io/issues/3)

- [ ] 系统精读 [Modern C++ in Practice](https://unliftedq.github.io/modern-cpp-in-practice/zh-CN/02-values-identity-and-invariants.html) 并在 `blog/02-languages/cpp/` 规划子专题目录（如 `modern-cpp-in-practice/`）
- [ ] 沉淀核心笔记：值语义与对象身份（Values, Identity & Invariants）、RAII 与资源所有权、类型安全与零开销抽象、现代错误处理（`std::expected` / `std::optional`）与并发实践
- [ ] 挂载到 [[02-languages/cpp/00-moc|C++ 知识体系 MOC]] 并补充双向关联，提交时写 `Closes #3` 自动闭环

### 2.3 `api-research/02-restful-api-design` 专题推进（P1 · `04-networking-and-security`）
> 对应 Project #5 卡片：`[Topic] 推进 api-research/02-restful-api-design 专题文档建设`

- [ ] 承接 `01-http-fundamentals`，在 `blog/04-networking-and-security/api-research/` 补齐 `02-restful-api-design/` 系列（`00-moc.md` + 核心分章）
- [ ] 覆盖核心内容：资源建模与 URI 命名规范、HTTP 方法幂等性与状态码选型、分页/排序/过滤与统一错误体（RFC 9457 Problem Details）、API 版本演化与限流缓存策略
- [ ] 与 [[04-networking-and-security/api-research/00-moc|API Research MOC]] 及 [[04-networking-and-security/token-auth/00-moc|Token 知识体系 MOC]] 建立双向链接

### 2.4 金融股票与同花顺实战知识体系（P1 · `07-study-and-exams`）
> 对应 Project #5 卡片：`[Topic] 金融股票与同花顺实战知识体系（市场规则 / 财报基本面 / 量价盘口 / 同花顺问财与公式）`

- [ ] 使用脚手架创建新专题 `blog/07-study-and-exams/finance-and-stocks/`（`00-moc.md` + 分章笔记；若后续扩展为宏观/量化多子专题，可平滑升级）
- [ ] 规划并编写核心模块：
  - `01-market-rules-and-instruments.md`：A 股 / 港股 / 美股交易制度（T+1/T+0、集合竞价、涨跌幅、除权除息、费用结构）与常见品种（股票、宽基/行业 ETF、LOF、可转债、国债逆回购）
  - `02-financial-statements-and-valuation.md`：三大财报（资产负债表/利润表/现金流量表）速读与排雷清单（应收、商誉、存货、质押、现金流），PE/PB/PEG/ROE/股息率估值与宏观指标（利率、社融、CPI/PPI）
  - `03-technical-analysis-and-orderbook.md`：K 线、均线、量价关系、换手率、MACD/KDJ/BOLL 数学本质与局限，以及盘口语言（内外盘、量比、委比、筹码分布、龙虎榜与板块轮动）
  - `04-tonghuashun-workflow-and-wencai.md`：同花顺深度实操——自选股分组与多周期看板配置、F10 深度资料速查、**同花顺问财**自然语言选股策略语法、板块资金监控、条件单与预警规则、自编技术指标/选股公式语法
  - `05-position-sizing-risk-and-quant-bridge.md`：仓位管理、止盈止损、资产配置与交易复盘模板；附工程师向扩展（结合 Python / `akshare` 做数据拉取、简单回测与个人复盘脚本，衔接 `02-languages/python`）
- [ ] 挂载到 [[00-home-moc|Home MOC]] 并通过双门禁校验（所有笔记标注风险提示：仅作金融知识学习与工程研究，不构成投资建议）

---

## 四、路线 3：存量 `seed` 笔记分批精修升级（当前 `seed: 196`）

按「体量适中、复利最高」原则分 3 个批次稳步推进，每完成一个专题即把对应笔记的 `status` 从 `seed` 升为 `completed` 并补齐 `00-moc.md`：

### 3.1 第一批（小体量速通 · 共 10 篇，1 轮可清零）
- [ ] **`03-systems-and-os/cmake-and-build`（5 篇 `seed`）**：补齐 `00-moc.md`，梳理现代 Target-based CMake、`FetchContent` / 依赖管理、工具链文件与跨平台构建排坑
- [ ] **`04-networking-and-security/high-perf-upload`（5 篇 `seed`）**：完善 [[04-networking-and-security/high-perf-upload/00-moc|高性能上传 MOC]]，补充大文件分片、断点续传、秒传哈希与背压控流 Mermaid 时序图

### 3.2 第二批（网络与安全核心 · 共 13 篇）
> 对应 Project #5 卡片：`[Upgrade] 精修 04-networking-and-security/muduo 与 hmac（seed -> completed）`

- [ ] **`04-networking-and-security/muduo`（12 篇 `seed`）**：按 [[style-guide|Style Guide]] 补齐摘要 Callout、Reactor / `EventLoop` / `TcpConnection` 生命周期 Mermaid 图，完善 [[04-networking-and-security/muduo/00-moc|Muduo MOC]]
- [ ] **`04-networking-and-security/hmac`（1 篇 `seed`）**：精修 [[hmac-overview|HMAC 笔记]]，补充 HMAC-SHA256 构造原理、抗长度扩展攻击对比、防时序侧信道（constant-time compare）及与 JWT HS256 的双向链接

### 3.3 第三批（计算机基础与长线大块）
> 对应 Project #5 卡片：`[Upgrade] 精修 01-cs-fundamentals/design-patterns（seed -> completed）`

- [ ] **`01-cs-fundamentals/design-patterns`（9 篇 `seed`）**：将 GoF 设计模式升级为 `completed`，结合 [[05-architecture-and-plugins/clap-plugin-abi/00-moc|CLAP 插件 ABI MOC]]（扩展查询/微内核）与 [[04-networking-and-security/muduo/00-moc|Muduo]]（Observer/Reactor）补充真实工程映射
- [ ] **中长期大块队列**（按兴趣拆小 Issue 滚动推进）：
  - `04-networking-and-security/brpc`（7 篇 `seed`）
  - `01-cs-fundamentals/exam-408`（12 篇 `seed`）
  - `03-systems-and-os/os-build-system`（16 篇 `seed`）
  - `03-systems-and-os/windows-internals`（22 篇 `seed`）
  - `02-languages/cpp`（74 篇 `seed`，按内存管理 / 模板元编程 / 并发原子序 / 反射分模块拆批）

---

## 五、路线 4：看板视图收尾与 Web 博客体验升级

### 4.1 Project #5 持久化视图补齐（P1 · `99-meta`）
> 对应 Project #5 卡片：`[Meta] 在 Project #5 建齐 4 个持久化看板视图（Focus Board / Seed Queue / Asset & Tooling / Roadmap）`

- [ ] 在 [Project #5](https://github.com/users/hesphoros/projects/5) 网页端固化 4 个持久化视图：
  1. **`🎯 Focus Board`**（Board）：按 `Status` 分列，`Slice by: Domain`，`In Progress` 设置 WIP 上限 = 2
  2. **`🌱 Seed Upgrade Queue`**（Table）：Filter `task-type:"Seed Upgrade" -status:Done`，按 `Priority` 分组
  3. **`🧹 Asset & Tooling`**（Table）：Filter `task-type:"Asset Hygiene","Tooling & CI" -status:Done`
  4. **`🗺️ Learning Roadmap`**（Roadmap）：绑定 `Target Date`，按季度查看演进节奏
- [x] 已完成开启 `Auto-add to project`（`is:issue is:open`）与 `Auto-archive items`（`is:closed updated:<@today-30d`）并同步修正 `rolling-maintenance-guide.md` 与 `03-workflows-actions-cli-and-graphql.md` 的文档表述

### 4.2 Web 博客前端阅读体验升级（P2 · `99-meta`）
> 对应 Project #5 卡片：`[Web] 升级 hesphoros.github.io 博客阅读体验（Mermaid 渲染 / 文章 TOC / 全站即时搜索）`

- [ ] **Mermaid 前端渲染**：在 Vue 博客文章渲染器中接入 `mermaid`（或按需动态加载），让知识库内大量 `flowchart` / `sequenceDiagram` 在网页端原生可视化呈现
- [ ] **文章右侧目录大纲（TOC）**：解析 Markdown `h2` / `h3` 标题生成可点击跳转与滚动高亮的悬浮目录
- [ ] **全站即时搜索**：扩展 `generate.py` 生成轻量搜索索引（基于 Frontmatter `title`、`aliases`、`tags`、`domain`、`abstract`），在桌面/文章界面支持 `Cmd/Ctrl + K` 秒级模糊检索
- [ ] **Issue #2 跟进**：评估并推进 [hesphoros.github.io#2](https://github.com/hesphoros/hesphoros.github.io/issues/2)（`HesObsidianManger` 插件管理方案）

---

## 六、推荐执行顺序

```mermaid
flowchart LR
    S1["1. 路线 4.1<br/>建齐 Project #5 4 个视图<br/>(10 分钟)"] --> S2["2. 路线 1<br/>外迁 735 MiB 词库与重复 PDF<br/>(直降 > 75% 体积)"]
    S2 --> S3["3. 路线 2<br/>完成 Issue #6 / #3<br/>(验证全自动 Closes 闭环)"]
    S3 --> S4["4. 路线 3 & 4.2<br/>双周滚动精修 seed +<br/>博客 Mermaid / 搜索升级"]
```

---

## 七、关联文档

- **元规范总览**：[[99-meta/00-moc|Meta MOC]]
- **资产瘦身与滚动维护 SOP**：[[rolling-maintenance-guide|资产瘦身与滚动维护指南]]
- **新增知识库操作指南**：[[adding-knowledge-guide|新增知识库操作指南]]
- **知识库总导航**：[[00-home-moc|Home MOC]]
