---
title: 02 - 视图布局、自定义字段与高效筛选语法实战
aliases:
  - 02-视图布局、自定义字段与高效筛选语法实战
aliases:
  - GitHub Projects视图与布局
  - GitHub Projects自定义字段与Iteration
  - GitHub Projects筛选语法速查
tags:
  - github
  - github-projects
  - kanban
  - roadmap
  - iteration
  - filter-syntax
domain: workflow-and-tools
topic: github-projects
order: 2
status: completed
related:
  - "[[06-workflow-and-tools/github-projects/00-moc]]"
  - "[[01-core-concepts-and-data-model]]"
  - "[[03-workflows-actions-cli-and-graphql]]"
  - "[[04-insights-metrics-and-blueprints]]"
created: 2026-12-31
updated: 2026-12-31
---

# 02 - 视图布局、自定义字段与高效筛选语法实战

> [!abstract] 核心概要
> GitHub Projects 真正的威力在于**“同一批 Issue 数据，同时衍生出 N 个聚焦不同视角的持久化视图”**。本篇详解 **Table / Board / Roadmap 三大视图布局**的组合打法、**五大自定义字段（尤其是 `Iteration` 迭代周期）的建模规范**，以及让你效率翻倍的**高阶动态筛选语法（`@me`、`@current`、`@today`）与快捷键体系**。

所属模块：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]] | 上一篇：[[01-core-concepts-and-data-model|01-GitHub Projects核心概念与数据模型]] | 下一篇：[[03-workflows-actions-cli-and-graphql|03-自动化工作流与GraphQL/CLI]]

---

## 一、三大核心视图布局（Layouts）与最佳实践

一个健康的 GitHub Project 通常不是只有一个大杂烩视图，而是按角色与工作节奏拆出 **4–6 个专属 Tab 视图**：

| 视图类型 | 核心交互特点 | 最佳使用场景 | 关键配置技巧 |
| :--- | :--- | :--- | :--- |
| **Table（表格视图）** | 类似 Excel/Airtable 的高密度行列电子表格，支持键盘方向键极速批量改字段 | **需求池（Backlog）梳理**、批量排优先级、估算工时、按模块/父任务分组汇总 | 开启 **`Group by`**（如按 `Priority` 或 `Parent issue` 分组）+ 在分组标题栏开启 **`Sum of Estimate`** 实时看总点数 |
| **Board（看板视图）** | 经典 Kanban 列式卡片，横向拖拽卡片即自动更新对应字段值 | **日常站会（Daily Standup）**、当前迭代推进、追踪卡在 `In Review` 的瓶颈任务 | 为 `In Progress` / `In Review` 列设置 **Column Limits（WIP 在制品上限，如 `3`）**，超限时列头变红预警，倒逼先收尾再开新坑！ |
| **Roadmap（路线图视图）** | 横向甘特时间轴，直接展示跨周/跨月/跨季度的起止排期 | **版本发布规划**、管理层/开源社区公开路线图、识别跨模块依赖冲突 | 绑定 `Start Date` + `Target Date` 或直接绑定 **`Iteration`** 字段；开启 **Markers（日期标记）** 标出 Milestone 截止日与发版节点；右上角可切换 `Month` / `Quarter` / `Year` 缩放级别 |

> [!tip] 超级实用小功能：**Slice by（侧边切片面板）**
> 在任意 Table / Board / Roadmap 视图菜单中开启 **`Slice by`**（例如按 `Assignees`、`Priority`、`Labels` 或 `Iteration` 切片），左侧会弹出一个快速筛选导航栏——站会过人时点一下成员名字即可瞬间聚焦该成员的任务，而**不会弄乱视图本身保存的筛选条件**！

---

## 二、五大自定义字段类型与标准建模规范

### 1. 支持的五种字段类型
| 字段类型 | 典型命名 | 能力亮点 |
| :--- | :--- | :--- |
| **`Single select`（单选）** | `Status`、`Priority`、`Size`、`Area` | 支持为每个选项配置**颜色徽章**与**描述文字**；是 Board 分列与自动化流转的核心载体 |
| **`Iteration`（迭代周期）** | `Iteration` / `Sprint` | **敏捷核心神器**：按固定周期（如 1 周或 2 周）自动排期，支持在周期之间插入休整期（Break），并天然解锁 `@current` / `@previous` / `@next` 动态筛选 |
| **`Date`（日期）** | `Start Date`、`Target Date` | 驱动 Roadmap 时间轴起止条，支持 `@today` 相对日期筛选 |
| **`Number`（数值）** | `Estimate` / `Story Points` / `Cost` | 支持在 Table 分组、Board 列头以及 Insights 图表 Y 轴中进行 **`Sum` / `Avg` / `Min` / `Max`** 聚合运算 |
| **`Text`（文本）** | `Notes`、`Doc Link`、`Release Version` | 存放简短备注、外部链接或版本号字符串 |

### 2. 推荐的“黄金 6 字段”起步模板（克制而够用）

> [!warning] 反模式警告：千万别一口气建 20 个自定义字段！
> 字段越多，录入成本越高，最终全员放弃维护导致看板沦为“数据坟场”。**一个字段如果既不用于筛选/分组，也不用于出图表，就不要建！**

| 字段名 | 类型 | 推荐选项 / 规范 | 核心用途 |
| :--- | :--- | :--- | :--- |
| **`Status`** | Single select | `Backlog` / `Ready` / `In Progress` / `In Review` / `Done` | 驱动 Board 主看板与内置自动化 |
| **`Priority`** | Single select | `P0 - Urgent` / `P1 - High` / `P2 - Medium` / `P3 - Low` | 排序与高危缺陷聚焦 |
| **`Size`** | Single select | `XS` / `S` / `M` / `L` / `XL`（或数值 `Estimate` 斐波那契 `1,2,3,5,8`） | 工作量评估与燃起图加权度量 |
| **`Iteration`** | Iteration | 2 周一周期（如 `Sprint 12`、`Sprint 13`） | 聚焦当下冲刺、历史复盘与路线图 |
| **`Start Date` / `Target Date`** | Date | `YYYY-MM-DD` | 支撑 Roadmap 跨月甘特图 |
| **`Area`** | Single select | 按业务模块或知识领域划分（如 `Backend`, `Frontend`, `Docs`, `Infra`） | `Slice by` 切片与资源投入统计 |

---

## 三、高阶筛选语法（Filter Syntax）完全速查

掌握筛选语法是使用 GitHub Projects 的分水岭——它不仅能固化成各种智能视图，还能直接用在 **Insights 图表** 和 **Auto-archive 自动归档规则**中。

### 1. 基础逻辑组合规则
| 语法特性 | 写法示例 | 语义说明 |
| :--- | :--- | :--- |
| **逻辑与（AND）** | `status:"In Progress" priority:P0` | 空格分隔多个条件，同时满足（含空格的值必须用双引号括起） |
| **逻辑或（OR）** | `label:bug,security` | 同一字段下用**逗号**分隔，匹配其一即可 |
| **逻辑非（NOT）** | `-status:Done -label:wontfix` | 字段前加减号 `-` 排除匹配项 |
| **空值 / 非空判定** | `no:assignee` / `has:milestone` / `no:iteration` | 极适合排查“漏指派”或“未排期”的孤儿任务 |
| **条目类型过滤** | `is:issue` / `is:pr` / `is:draft` / `is:open` / `is:closed` | 精准隔离草稿、正式 Issue 与 PR |
| **跨仓与父子过滤** | `repo:org/backend` / `parent-issue:org/repo#10` | 在多仓项目中按仓库或按 Epic 父任务聚焦 |
| **数值/日期比较** | `estimate:>=5` / `target-date:<2026-12-31` | 支持 `>`, `>=`, `<`, `<=` 及范围 `estimate:3..8` |

### 2. 动态相对关键字（让视图永不过期！）

绝不要在视图里写死 `iteration:"Sprint 12"`（否则每两周都要手动改一遍视图！）。GitHub Projects 内置了强大的动态占位符：

| 关键字 | 适用字段 | 动态解析语义 | 实战示例 |
| :--- | :--- | :--- | :--- |
| **`@me`** | `assignee` / `author` | 自动匹配当前登录浏览者本人 | `assignee:@me -status:Done`（全团队共用同一个“我的待办”视图！） |
| **`@current`** | `iteration` | 自动锁定当前日期所处的激活迭代 | `iteration:@current`（永久指向本周期 Sprint！） |
| **`@previous`** | `iteration` | 上一个刚结束的迭代 | `iteration:@previous -status:Done`（复盘会秒查上期遗留未完成项！） |
| **`@next`** | `iteration` | 下一个即将开始的迭代 | `iteration:@next`（提前做下期 Sprint Planning！） |
| **`@current+N`** | `iteration` | 未来第 N 个迭代的范围运算 | `iteration:@current..@current+2`（路线图永远展示未来 6 周排期！） |
| **`@today`** | `Date` 类字段 | 自动指向当天日期，支持加减天数 | `target-date:<@today -status:Done`（秒抓全部已逾期任务！） |

### 3. 五个开箱即用的经典视图配方（直接抄作业）

```text
1. [Board] 🎯 当前迭代看板 (Current Sprint)
   Filter: iteration:@current
   Columns: Status | WIP Limit: In Progress (3), In Review (3)

2. [Table] 👤 我的待办 (My Work)
   Filter: assignee:@me -status:Done
   Group by: Status | Sort by: Priority (asc)

3. [Table] 📥 待分诊积压池 (Backlog Triage)
   Filter: is:open no:iteration -status:Done
   Group by: Priority | Slice by: Area

4. [Table] 🚨 逾期与高危预警 (Overdue & Urgent)
   Filter: -status:Done target-date:<@today
   Sort by: Target Date (asc)

5. [Roadmap] 🗺️ 季度路线图 (Quarterly Roadmap)
   Filter: iteration:@current..@current+5
   Date fields: Start Date → Target Date | Zoom: Quarter
```

---

## 四、高频键盘快捷键速查

在 Table / Board 中脱离鼠标操作效率极高：
- **`⌘K` / `Ctrl + K`**：打开全局命令面板（切换视图、新建字段、开关切片器、跳转工作流）。
- **`Space` / `Enter`**：进入当前选中单元格编辑模式，或打开右侧 Issue 抽屉详情页（无需跳离当前看板页面！）。
- **`e`**：编辑当前条目单元格内容。
- **`Shift + ↑ / ↓`**：在表格中批量选中多行条目，配合鼠标或命令批量修改状态/迭代/指派人。
- **`c`**：在表格底部快速创建一条新草稿（Draft）或按 `#` 引用已有仓库 Issue。

---

## 五、导航与关联阅读

- **上一篇**：[[01-core-concepts-and-data-model|01-GitHub Projects核心概念与数据模型]]
- **下一篇（自动化、Actions、CLI 与 GraphQL）**：[[03-workflows-actions-cli-and-graphql|03-自动化工作流与GraphQL/CLI]]
- **返回总览**：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]]
