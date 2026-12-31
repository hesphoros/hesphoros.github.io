---
title: 04 - 项目洞察（Insights）、敏捷度量与个人/团队实战蓝图
aliases:
  - 04-项目洞察（Insights）、敏捷度量与个人-团队实战蓝图
aliases:
  - GitHub Projects Insights图表
  - GitHub Projects燃起图Burn-up
  - GitHub Projects实战模板与蓝图
  - 个人知识管理与敏捷Sprint实战
tags:
  - github
  - github-projects
  - insights
  - agile
  - scrum
  - roadmap
  - best-practices
domain: workflow-and-tools
topic: github-projects
order: 4
status: completed
related:
  - "[[06-workflow-and-tools/github-projects/00-moc]]"
  - "[[01-core-concepts-and-data-model]]"
  - "[[02-views-custom-fields-and-filters]]"
  - "[[03-workflows-actions-cli-and-graphql]]"
  - "[[05-team-branching-models-and-releases]]"
created: 2026-12-31
updated: 2026-12-31
---

# 04 - 项目洞察（Insights）、敏捷度量与个人/团队实战蓝图

> [!abstract] 核心概要
> 建好了字段、视图和自动化之后，真正让 GitHub Projects 产生复利价值的是**数据可视化洞察（Insights）**与**贴合场景的工作流落地蓝图**。本篇详解当前快照图与历史燃起图（Burn-up）的指标解读，给出 **个人知识库/独立开发者**、**敏捷双周 Sprint 团队**、**多仓库大型发版**三套可直接复用的实战蓝图，并附上容量上限与避坑清单。

所属模块：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]] | 上一篇：[[03-workflows-actions-cli-and-graphql|03-自动化工作流与GraphQL/CLI]] | 返回总览：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]]

---

## 一、项目洞察（Insights）：用数据看清瓶颈与进度

点击 Project 右上角的折线图标进入 **Insights**，所有图表均直接复用项目数据并支持套用第 02 篇的完整筛选语法（例如仅看 `iteration:@current` 或 `label:bug`）。

### 1. 两类核心图表与核心指标

| 图表类型 | 代表形态 | 关键配置 | 核心管理洞察 |
| :--- | :--- | :--- | :--- |
| **历史趋势图（Historical）** | **Burn up（燃起图，内置默认）** | X 轴：时间（近 2 周 / 1 月 / 3 月 / 自定义）；分组：`Status`；Y 轴：`Count` 或 `Sum of Estimate` | **同时看见“总需求盘子”与“已完成曲线”！** 如果顶部总高度持续爬升，立刻暴露**范围蔓延（Scope Creep）**；如果 `In Review` 色带越来越厚，说明代码评审成为团队瓶颈 |
| **当前快照图（Current）** | **Stacked Column / Bar / Line** | X 轴：`Assignees` / `Iteration` / `Area` / `Priority`；分组：`Status` | 1. 按 `Assignees` 看谁的任务严重过载、谁空闲；<br/>2. 按 `Iteration` 看过去 5 个 Sprint 的真实交付速率（Velocity）；<br/>3. 按 `Area` 复盘团队精力有多少花在修 Bug 而不是做新特性 |

> [!tip] 为什么燃起图（Burn-up）比传统燃尽图（Burn-down）更诚实？
> 燃尽图只有一条“剩余工作量”曲线——当本周做完了 5 个任务但产品经理又中途硬塞进来 5 个新需求时，燃尽图会画成一条水平直线，看起来像“团队这周摸鱼零产出”。而 GitHub Projects 默认提供的 **Burn-up 燃起图**会清晰画出两条线：上面总范围跃升 +5，下面已完成同样跃升 +5，功劳与需求变更一目了然！

---

## 二、三大实战落地蓝图（直接抄作业）

### 蓝图 A：个人知识库 / 博客学习与独立开发者管理（如 `hesphoros.github.io`）

非常适合管理像 **`hesphoros.github.io#5`（Learn GitHub project）** 这样的个人学习课题、技术博客写作与开源小工具开发：

- **字段精简配置（4 个字段足矣）**：
  1. `Status`：`Inbox（想法池）` / `Learning（学习中）` / `Writing（成文中）` / `Done（已发布）`
  2. `Topic`：`C++` / `Linux & OS` / `Network & API` / `Security` / `DevOps & Git` / `Audio`
  3. `Priority`：`High` / `Medium` / `Low`
  4. `Iteration`：按 **2 周** 为一个学习冲刺期（防止同时开 10 个坑一个都写不完！）
- **推荐 3 个视图**：
  1. **`📚 本期聚焦`（Board）**：Filter `iteration:@current`，按 `Status` 分列，`Learning` 与 `Writing` 列均设 **WIP 上限 = 2**，强制聚焦完成！
  2. **`🗂️ 全部知识选题`（Table）**：Filter `is:open`，按 `Topic` 分组，配合 `Slice by: Priority` 挑选下期要攻克的主题。
  3. **`🗓️ 年度学习路线图`（Roadmap）**：按 `Iteration` 展示全年技术栈攻克轨迹，成就感拉满。
- **自动化**：仅开两条内置工作流——`Auto-add`（自动收拢本仓所有新 Issue）+ `Item closed → Done`（写完博客推送时在 Commit 写 `Closes #5`，自动闭环！）。

---

### 蓝图 B：小型敏捷研发团队双周 Sprint（配合 [[05-team-branching-models-and-releases|GitHub Flow]]）

```mermaid
flowchart LR
    B1["1. Backlog 梳理<br/>Table 视图<br/>估算 Estimate & 排 Priority"] --> B2["2. Sprint 规划会<br/>拖入 iteration:@next<br/>Status 设为 Ready"]
    B2 --> B3["3. 日常开发与站会<br/>Board (iteration:@current)<br/>Slice by Assignee<br/>Ready → In Progress → In Review"]
    B3 --> B4["4. PR 合并自动闭环<br/>PR 写 Closes #xx<br/>内置工作流自动 → Done"]
    B4 --> B5["5. Sprint 复盘与度量<br/>Insights Burn-up & Velocity<br/>未完项筛选 @previous -status:Done 顺延"]
```

- **必备 5 视图**：
  1. `Sprint Board`（Board，`iteration:@current`，WIP 限流防堆积）
  2. `My Tasks`（Table，`assignee:@me -status:Done`）
  3. `Backlog`（Table，`no:iteration is:open`，按 `Priority` 分组）
  4. `Release Roadmap`（Roadmap，按 `Iteration` + Milestone Markers）
  5. `Retro / Spillover`（Table，`iteration:@previous -status:Done`，精准复盘上期未完成原因）
- **必备 Insights 图表**：
  - 图表 1：Current Sprint Burn-up（Filter `iteration:@current`，Y 轴 `Sum of Estimate`）
  - 图表 2：Team Workload（Stacked Column，X 轴 `Assignees`，Filter `iteration:@current -status:Done`）

---

### 蓝图 C：多仓库大型产品发布规划（Multi-Repo + Sub-issues）

面向前后端分离 + 移动端 + 基础设施多仓协作的大型版本（例如 `v2.0` 发布）：

1. **在主产品规划仓创建顶层 Epic Issue**（如 `Epic: v2.0 统一认证中心上线`）；
2. **用 Sub-issues 跨仓拆解子任务**：
   - `backend-auth#102`（实现 JWKS 与 Refresh Token Rotation）
   - `web-frontend#215`（实现多标签页无感刷新队列）
   - `mobile-app#88`（接入 PKCE 登录流）
   - `docs#41`（更新开发者接入文档）
3. **在组织级 Project 中聚合展示**：
   - **高层视角（Roadmap 视图）**：仅筛选 `label:epic`（或 `no:parent-issue`），只看粗粒度大版本时间轴与 `Sub-issues progress` 进度条（如 `75%`），清爽无噪音！
   - **执行视角（Table / Board 视图）**：按 **`Parent issue`** 分组，研发团队清晰看见每个大需求下前后端各仓库子任务的联调卡点。

---

## 三、生产级容量限制与常见避坑清单

| 坑位 / 限制 | 实际情况 | 规避与应对策略 |
| :--- | :--- | :--- |
| **活跃条目上限** | 单个 Project 最多容纳 **1,200 个活跃条目（Active Items）** + **10,000 个归档条目（Archived Items）** | 务必开启内置 **`Auto-archive items`**（如自动归档已关闭超过 14/30 天的 `Done` 条目），防止半年后项目爆满无法新增卡片 |
| **自定义字段上限** | 单个 Project 最多 50 个自定义字段、每个单选字段上限约 50 个选项 | 坚持“黄金 6 字段”极简原则，多余分类交给仓库 `Labels` 或 `Sub-issues` |
| **Issue 与 PR 同时入板导致双倍计数** | 既把 Issue 入板，又把解决该 Issue 的 PR 入板，导致 Insights 统计翻倍、燃起图失真 | 团队统一约定：**业务任务只让 Issue 入板**，在视图里勾选原生列 `Linked pull requests` 直接查看关联 PR 状态 |
| **视图筛选改完忘了点 Save** | 在公共视图里临时改了筛选或排序，未点击绿色 `Save changes` 按钮，刷新即丢失；或误点 Save 覆盖了全团队视图 | 临时看个人数据请优先使用 **`Slice by`** 或新建专属视图；团队主视图谨慎点 Save |
| **忘记配置 `Closes #xx` 关联关键词** | PR 合并了但 Issue 依然开着，看板状态不会自动流转到 `Done` | 在仓库 `.github/pull_request_template.md` 强制预置 `Closes #` 占位行，养成自动化闭环习惯 |

---

## 四、导航与关联阅读

- **上一篇**：[[03-workflows-actions-cli-and-graphql|03-自动化工作流与GraphQL/CLI]]
- **返回总览**：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]]
- **团队分支与 PR 协作联动**：[[05-team-branching-models-and-releases|05-团队协作分支模型与发布治理]] | [[06-workflow-and-tools/git/00-moc|Git知识体系MOC]]
