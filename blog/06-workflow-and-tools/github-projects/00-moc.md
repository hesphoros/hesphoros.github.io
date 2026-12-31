---
title: 00 - GitHub Projects 学习资料与知识体系总览 (MOC)
aliases:
  - 00-GitHub Projects知识体系MOC
aliases:
  - GitHub Projects知识体系MOC
  - GitHub Projects MOC
  - Learn GitHub project
  - GitHub项目规划与追踪指南
tags:
  - github
  - github-projects
  - project-management
  - agile
  - automation
  - graphql
  - moc
domain: workflow-and-tools
topic: github-projects
order: 0
status: completed
related:
  - "[[01-core-concepts-and-data-model]]"
  - "[[02-views-custom-fields-and-filters]]"
  - "[[03-workflows-actions-cli-and-graphql]]"
  - "[[04-insights-metrics-and-blueprints]]"
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[05-team-branching-models-and-releases]]"
  - "[[token-overview]]"
created: 2026-12-31
updated: 2026-12-31
---

# 00 - GitHub Projects 学习资料与知识体系总览 (MOC)

> [!abstract] 模块定位
> 本模块对应学习追踪议题 **[hesphoros.github.io#5 - Learn GitHub project](https://github.com/hesphoros/hesphoros.github.io/issues/5)** 与官方指南 **[About Projects](https://docs.github.com/zh/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)**，系统梳理现代 **GitHub Projects (ProjectV2)** 的底层数据模型、多视图与动态筛选、四层自动化编排（Built-in / Actions / CLI / GraphQL）以及 Insights 敏捷度量与个人/团队落地蓝图。

---

## 知识演进图谱

```mermaid
flowchart TD
    P01["01 核心概念与数据模型<br/>跨仓聚合 · 条目三形态 · Sub-issues · 权限与选型"]
    P02["02 视图布局、字段与筛选<br/>Table/Board/Roadmap · 黄金6字段 · @me/@current/@today"]
    P03["03 自动化与编程控制<br/>Built-in Workflows · Actions鉴权 · gh project CLI · GraphQL"]
    P04["04 Insights 洞察与实战蓝图<br/>Burn-up燃起图 · 个人知识库/敏捷Sprint/多仓发版 · 避坑清单"]

    P01 --> P02
    P02 --> P03
    P02 --> P04
    P03 --> P04

    P01 -.分支与PR闭环.-> G1["05-团队协作分支模型与发布治理 / 00-Git知识体系MOC"]
    P03 -.PAT与App鉴权.-> T1["token (API Key & OAuth/PAT 安全)"]
```

---

## 一、核心体系学习专题（建议按顺序实践）

| 序号 | 笔记文档 | 核心关键词 | 解决的核心问题 |
| :---: | :--- | :--- | :--- |
| 01 | [[01-core-concepts-and-data-model|01-GitHub Projects核心概念与数据模型]] | ProjectV2 跨仓架构、Draft / Issue / PR 三形态、Sub-issues (8 层嵌套)、仓库字段 vs 项目字段、权限继承、vs Jira/Linear | 彻底建立正确的空间层级心智模型，避免把 Project 当成旧式单仓贴纸看板 |
| 02 | [[02-views-custom-fields-and-filters|02-视图布局与筛选语法实战]] | Table / Board (WIP 限流) / Roadmap、Slice by、黄金 6 字段、Iteration 迭代周期、`@me`/`@current`/`@previous`/`@next`/`@today` | 同一批数据衍生多视角工作台，用动态筛选让视图永不过期 |
| 03 | [[03-workflows-actions-cli-and-graphql|03-自动化工作流与GraphQL/CLI]] | Auto-add / Auto-archive、`GITHUB_TOKEN` 权限坑与 PAT/App 鉴权、`actions/add-to-project`、`gh project` CLI、GraphQL `ProjectV2` | 打通零手动拖拽的研发自动化闭环，并掌握命令行与 API 编程扩展 |
| 04 | [[04-insights-metrics-and-blueprints|04-项目洞察与实战蓝图]] | Current 快照图、Historical Burn-up 燃起图、个人博客/敏捷 Sprint/多仓发版三大模板、1,200 条目容量防爆策略 | 从“会建看板”升级为“会用数据度量瓶颈、按场景直接落地运转” |

---

## 二、高频场景速查：遇到状况看哪篇？

- **不知道新建任务该建 Draft Issue 还是直接建仓库 Issue，或者担心公开看板泄露私有仓内容** → [[01-core-concepts-and-data-model|01-GitHub Projects核心概念与数据模型]]
- **想配置永远指向“当前两周冲刺”和“指派给我且未逾期”的自动更新视图** → [[02-views-custom-fields-and-filters#三、高阶筛选语法（Filter Syntax）完全速查|02-视图布局与筛选语法实战]]
- **写 GitHub Actions 自动把 Issue 加入 Project 报错 `Resource not accessible by integration`** → [[03-workflows-actions-cli-and-graphql#三、Layer 2：GitHub Actions 事件驱动自动化实战|03-自动化工作流与GraphQL/CLI]]
- **想在终端用 `gh` 一键把 Issue 入板、改状态或拆 Sub-issues** → [[03-workflows-actions-cli-and-graphql#四、Layer 3：`gh project` CLI 终端高频命令速查|03-自动化工作流与GraphQL/CLI]]
- **想直接抄一套适合本博客学习管理、敏捷双周 Sprint 或多仓发布的字段与视图方案** → [[04-insights-metrics-and-blueprints#二、三大实战落地蓝图（直接抄作业）|04-项目洞察与实战蓝图]]

---

## 三、官方权威参考与跨模块关联

- **对应 Issue 追踪**：[hesphoros/hesphoros.github.io#5](https://github.com/hesphoros/hesphoros.github.io/issues/5)
- **GitHub 官方中文文档**：[关于项目 (About Projects)](https://docs.github.com/zh/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)
- **GitHub CLI 手册**：[`gh project` Manual](https://cli.github.com/manual/gh_project)
- **本库跨模块关联**：
  - Git 分支协作与 PR 合并规范：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | [[05-team-branching-models-and-releases|05-团队协作分支模型与发布治理]]
  - PAT / GitHub App Token 鉴权底层：[[token-overview|Token全景速览]]
