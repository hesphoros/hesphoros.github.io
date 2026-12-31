---
title: 01 - GitHub Projects 核心概念、数据模型与选型定位
aliases:
  - 01-GitHub Projects核心概念、数据模型与选型定位
aliases:
  - GitHub Projects核心概念
  - GitHub Projects数据模型
  - Projects V2与Classic区别
  - GitHub Projects vs Jira
tags:
  - github
  - github-projects
  - project-management
  - issues
  - sub-issues
  - agile
domain: workflow-and-tools
topic: github-projects
order: 1
status: completed
related:
  - "[[06-workflow-and-tools/github-projects/00-moc]]"
  - "[[02-views-custom-fields-and-filters]]"
  - "[[03-workflows-actions-cli-and-graphql]]"
  - "[[04-insights-metrics-and-blueprints]]"
  - "[[05-team-branching-models-and-releases]]"
created: 2026-12-31
updated: 2026-12-31
---

# 01 - GitHub Projects 核心概念、数据模型与选型定位

> [!abstract] 核心概要
> **GitHub Projects（现代 V2 架构）** 不是传统意义上简单的“看板贴纸”，而是一个**与 GitHub Issues、Pull Requests 深度原生集成的、可定制关系型规划工作台**。本篇基于官方 [About Projects](https://docs.github.com/zh/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects) 文档，从底层数据模型出发，彻底厘清 Project 与仓库的层级关系、条目三形态、Sub-issues 树形拆解、权限继承模型以及与 Jira / Linear 的选型边界。

所属模块：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]] | 下一篇：[[02-views-custom-fields-and-filters|02-视图布局与筛选语法实战]]

---

## 一、重新认识 GitHub Projects：它到底是什么？

很多老用户的印象还停留在早已下线的 **Projects (Classic)**（简陋的单仓库三列看板）。现代 **GitHub Projects（API 中称 `ProjectV2`）** 已经彻底重构为一套**“单一数据源 + 多维自定义字段 + 多视角视图 + 事件驱动自动化”**的工程管理工具：

- **定位本质**：你可以把它理解为 **“原生绑定在 GitHub 代码与 PR 生命周期上的 Airtable / Notion Database + Jira 看板 + 甘特路线图”**。
- **核心优势**：代码提交（Commit）、分支（Branch）、Pull Request、Issue 与项目进度**全部在同一个平台上零同步延迟打通**——合并一个写着 `Closes #42` 的 PR，关联 Issue 自动关闭，看板卡片自动滑入 `Done`，燃起图实时跃升，彻底消灭“写完代码还要去第三方工具手动拖卡片”的割裂感。

---

## 二、核心数据模型与层级关系

理解 GitHub Projects 的钥匙在于看清：**Project 凌驾于单个仓库（Repository）之上**，它归属于 **User（个人账号）** 或 **Organization（组织）**，可以同时聚合任意多个仓库里的 Issue 与 PR。

```mermaid
flowchart TB
    OWNER["User / Organization（归属主体）"]
    PROJ["GitHub Project (ProjectV2)<br/>独立于单一仓库，可跨多仓聚合"]

    subgraph REPOS["关联的代码仓库 (1..N)"]
        R1["Repo A (frontend)"]
        R2["Repo B (backend)"]
        R3["Repo C (blog / docs)"]
    end

    subgraph ITEMS["Project Items（项目条目三形态）"]
        I1["Draft Issue（草稿条目）<br/>仅存在于当前 Project，零污染仓库"]
        I2["Issue（正式议题）<br/>支持 Parent / Sub-issues 多层拆解"]
        I3["Pull Request（拉取请求）<br/>直接追踪代码评审与合并状态"]
    end

    subgraph META["两层字段数据"]
        M1["仓库原生元数据（只读/同步）<br/>Assignees · Labels · Milestone · Linked PRs · Sub-issues progress"]
        M2["Project 自定义字段（项目私有）<br/>Status · Priority · Iteration · Size · Start/Target Date"]
    end

    subgraph VIEWS["多维持久化视图 (Views)"]
        V1["Table 表格视图"]
        V2["Board 看板视图"]
        V3["Roadmap 路线图"]
        V4["Insights 图表洞察"]
    end

    OWNER --> PROJ
    R1 & R2 & R3 -.引用挂载.-> I2 & I3
    PROJ --> ITEMS
    ITEMS --> META
    META --> VIEWS
```

### 1. 项目条目的三种形态（Items）

| 条目形态 | 物理归属 | 适用场景 | 工程最佳实践 |
| :--- | :--- | :--- | :--- |
| **Draft Issue（草稿）** | 仅存于当前 Project，**不在任何仓库生成 Issue** | 头脑风暴、早期需求粗略占位、私密备忘、跨仓规划占位 | 想好再点击 `Convert to issue` 指定目标仓库转为正式 Issue，避免仓库 Issues 列表被半成品垃圾刷屏 |
| **Issue（正式议题）** | 归属于具体 Repository，被一个或多个 Project **引用** | 功能需求、Bug 追踪、学习清单（如本仓 Issue #5）、技术调研 | **同一个 Issue 可以同时挂载到多个 Project**（例如既在“Q1 产品总路线图”也在“后端双周冲刺板”），状态各自独立不打架！ |
| **Pull Request** | 归属于具体 Repository | 追踪无对应 Issue 的独立重构/依赖升级 PR、代码审查队列 | 对于已关联 Issue（`Closes #xx`）的 PR，通常只需把 **Issue** 入板，利用原生 `Linked pull requests` 列直接展示关联 PR，避免看板上 Issue 和 PR 双重重复！ |

### 2. 层级需求拆解：Sub-issues（子议题）与 Issue Types
过去 GitHub 长期缺乏原生父子任务层级（只能靠 Markdown Tasklist 勉强凑合），如今已全面原生支持 **Sub-issues**：
- **层级深度**：支持高达 **8 层嵌套**，每个父 Issue 最多挂载 **100 个 Sub-issues**（且支持跨仓库挂载子议题！）。
- **与 Projects 原生联动**：
  - 表格/看板中自动提供 **`Parent issue`** 与 **`Sub-issues progress`**（进度条，如 `4/10`）两个原生字段；
  - 可直接按 `Parent issue` 分组（Group by）查看每个大型 Epic 下的全部子任务推进情况。
- **Issue Types（组织级议题类型）**：在 Organization 下可定义结构化类型（如 `Bug`、`Feature`、`Task`、`Epic`），比容易拼错乱建的自由 `Labels` 更规范统一。

### 3. 仓库元数据 vs Project 自定义字段（核心分界线）

> [!important] 为什么 `Status` 存在 Project 里，而 `Labels` 存在仓库里？
> - **仓库原生字段**（`Title`, `Assignees`, `Labels`, `Milestone`, `Linked PRs`）：跟随着 Issue/PR 本身走，在仓库页面和所有关联的 Project 中**全局共享且实时一致**。
> - **Project 自定义字段**（`Status`, `Priority`, `Iteration`, `Estimate`, `Start Date`）：**作用域仅限当前 Project**！这意味着同一个 Issue 在“产品规划板”里可以处于 `Q2 Planned`，而在“开发执行板”里同时处于 `In Progress`，互不覆盖冲突。

---

## 三、可见性、权限隔离与项目模板（Templates）

### 1. 公开/私有与“细粒度仓库权限继承”
很多团队担心：“如果把我们的路线图 Project 设为 **Public** 对外展示，里面不小心关联了私有仓库的机密 Issue 会不会泄露？”
- **GitHub 的安全兜底机制**：**绝对不会泄露！** Project 严格遵循底层仓库的访问权限——未获授权的外部访客在公开 Project 上看到私有仓库的条目时，只会被隐藏（或仅显示受限占位计数），**完全无法看到私有 Issue 的标题、正文和标签**。

### 2. 项目协作者角色矩阵
| 角色 | 浏览视图与数据 | 修改条目/自定义字段值 | 修改视图/工作流/自定义字段结构 | 管理协作者/删项目/改可见性 |
| :--- | :---: | :---: | :---: | :---: |
| **Read** | ✅ | ❌ | ❌ | ❌ |
| **Write** | ✅ | ✅ | ✅（可新建/保存视图与筛选） | ❌ |
| **Admin** | ✅ | ✅ | ✅ | ✅ |

### 3. 组织级项目模板（Project Templates）
当团队每开启一个新版本或新项目都要重新建一遍 `Status`、`Priority`、`Iteration`、5 个视图和 3 张图表时，可以把一个配置完美的 Project 在设置中一键标记为 **Template**。
- 从模板新建项目时，会自动克隆：**所有自定义字段、所有视图布局与筛选、草稿条目、Insights 图表、以及大部分内置工作流**（*注意：`Auto-add` 自动入板规则因绑定具体仓库，不会被模板自动复制，需新建后单独启用*）。

---

## 四、选型对比：GitHub Projects vs Jira vs Linear vs Notion

没有放之四海而皆准的工具，明确边界才能发挥最大威力：

| 对比维度 | GitHub Projects (V2) | Jira | Linear | Notion |
| :--- | :--- | :--- | :--- | :--- |
| **代码与 PR 原生联动** | ⭐⭐⭐⭐⭐ **零配置原生一体** | ⭐⭐⭐ 需安装集成插件 | ⭐⭐⭐⭐ 极佳的 GitHub 双向同步 | ⭐⭐ 较弱（偏向文档百科） |
| **跨仓库多项目聚合** | ⭐⭐⭐⭐⭐ 原生设计亮点 | ⭐⭐⭐⭐⭐ 强项 | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **免费额度与门槛** | **个人与公开仓库全免费**，团队随 GitHub 账号即开即用 | 小团队免费，大团队昂贵且配置极重 | 免费版有条目数限制，收费偏高 | 免费版个人够用，研发工作流弱 |
| **上手速度与轻量度** | ⭐⭐⭐⭐ 现代简洁、键盘友好 | ⭐⭐ 界面臃肿、配置地狱 | ⭐⭐⭐⭐⭐ 极致丝滑 | ⭐⭐⭐⭐ |
| **复杂企业级审批/权限** | ⭐⭐⭐ 轻量够用，无复杂字段级写权限 | ⭐⭐⭐⭐⭐ 银行/大型政企合规首选 | ⭐⭐⭐ | ⭐⭐ |
| **最推荐场景** | **开源项目、个人开发者、GitHub 深度研发团队（1–100 人）** | 大型跨职能企业、强流程合规/ITSM | 追求极致速度的现代互联网产品研发团队 | 知识库、PRD 文档、非研发团队协作 |

---

## 五、导航与关联阅读

- **返回总览**：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]]
- **下一篇（视图、自定义字段与筛选语法）**：[[02-views-custom-fields-and-filters|02-视图布局与筛选语法实战]]
- **官方原文**：[GitHub Docs - 关于项目 (About Projects)](https://docs.github.com/zh/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)
- **分支与发布联动**：[[05-team-branching-models-and-releases|05-团队协作分支模型与发布治理]]
