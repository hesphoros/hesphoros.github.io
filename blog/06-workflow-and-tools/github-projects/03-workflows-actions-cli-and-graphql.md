---
title: 03 - 内置工作流、GitHub Actions 自动化与 GraphQL / CLI 编程控制
aliases:
  - 03-内置工作流、GitHub Actions自动化与GraphQL-CLI编程控制
  - GitHub Projects自动化工作流
  - GitHub Actions自动加入Project
  - gh project CLI命令指南
  - GitHub ProjectV2 GraphQL API
tags:
  - github
  - github-projects
  - github-actions
  - automation
  - graphql
  - gh-cli
domain: workflow-and-tools
topic: github-projects
order: 3
status: completed
related:
  - "[[06-workflow-and-tools/github-projects/00-moc]]"
  - "[[01-core-concepts-and-data-model]]"
  - "[[02-views-custom-fields-and-filters]]"
  - "[[04-insights-metrics-and-blueprints]]"
  - "[[token-overview]]"
created: 2026-12-31
updated: 2026-12-31
---

# 03 - 内置工作流、GitHub Actions 自动化与 GraphQL / CLI 编程控制

> [!abstract] 核心概要
> 手动维护看板是项目管理系统烂尾的第一大杀手。GitHub Projects 提供了由浅入深的 **四层自动化能力**：**零代码内置工作流（Built-in Workflows）** → **GitHub Actions 事件驱动编排** → **`gh project` 命令行脚本控制** → **GraphQL `ProjectV2` 全能力编程接口**。本篇逐层拆解并给出可直接复用的 YAML、CLI 与 GraphQL 模板。

所属模块：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]] | 上一篇：[[02-views-custom-fields-and-filters|02-视图布局与筛选语法实战]] | 下一篇：[[04-insights-metrics-and-blueprints|04-项目洞察与实战蓝图]]

---

## 一、四层自动化能力演进全景

```mermaid
flowchart LR
    L1["Layer 1: 内置工作流<br/>(零代码 · UI 点选)<br/>Auto-add · 状态流转 · 自动归档"]
    L2["Layer 2: GitHub Actions<br/>(YAML 编排 · 跨事件联动)<br/>打标签改优先级 · PR关联联动"]
    L3["Layer 3: gh project CLI<br/>(终端日常 & Shell 批处理)<br/>批量建字段 · 刷状态 · 查进度"]
    L4["Layer 4: GraphQL ProjectV2<br/>(全能力编程 API)<br/>自建机器人 · 同步外部系统"]

    L1 -->|"需要条件分支/改自定义字段"| L2
    L2 -->|"需要本地脚本/快速运维"| L3
    L3 -->|"需要复杂查询/外部集成"| L4
```

**选型铁律**：能用 Layer 1 内置工作流解决的绝不写 Actions YAML；只有在内置规则覆盖不了（例如“根据 Label 自动设 `Priority`”、“自动把新 Issue 塞进 `@current` 迭代”）时，再升级到 GitHub Actions 或 GraphQL！

---

## 二、Layer 1：零代码内置工作流（Built-in Workflows）

进入 Project 右上角菜单 `...` → **Workflows**，即可直接启用和微调以下开箱即用的内置规则：

| 内置工作流 | 触发事件 | 推荐动作配置 | 工程价值 |
| :--- | :--- | :--- | :--- |
| **`Auto-add to project`** | 指定仓库新建/更新满足筛选条件的 Issue 或 PR（如 `is:issue is:open`） | 自动加入当前 Project | **最重要规则！** 新建 Issue 永不漏入看板（最多支持多条规则覆盖多个仓库） |
| **`Item added to project`** | 条目首次加入 Project | 自动设置 `Status = Backlog`（或 `Todo`） | 保证每张新卡片都有初始列，不会落入 `No Status` 孤岛 |
| **`Item closed`** | Issue 关闭或 PR 关闭 | 自动设置 `Status = Done` | 配合 PR 正文写 `Closes #123`，合并代码即自动完结任务 |
| **`Pull request merged`** | PR 合并 | 自动设置 `Status = Done` | PR 追踪卡片零手动拖拽 |
| **`Item reopened`** | 已关闭 Issue 重新打开 | 自动把 `Status` 移回 `Todo` / `In Progress` | Bug 复发重新打开时立刻回到视线内 |
| **`Code changes requested`** | PR 评审被点 Request Changes | 自动移回 `In Progress` | 及时暴露被打回修改的评审项 |
| **`Pull request approved`** | PR 评审通过 | 自动设为 `Ready to Merge` / `In Review` | 加速合并流水线 |
| **`Auto-archive items`** | 定时扫描满足条件的旧条目（如 `is:closed updated:<@today-30d`；注意内置归档仅支持 `is:` / `reason:` / `updated:`，不支持 `status:` 自定义列筛选） | 自动归档（Archive） | **防爆库必备！** 保持看板清爽并远离 1,200 活跃条目上限 |

---

## 三、Layer 2：GitHub Actions 事件驱动自动化实战

### ⚠️ 新手必踩第一大坑：为什么默认 `GITHUB_TOKEN` 操作不了 Project？

> [!danger] 权限核心机制（衔接 [[token-overview|Token全景速览]]）
> GitHub Actions 运行时自动注入的 `${{ secrets.GITHUB_TOKEN }}` 权限作用域**仅限于当前单个仓库**；而 GitHub Projects (V2) 归属于 **User 或 Organization 层级**（跨仓库实体），因此 `GITHUB_TOKEN` **无权访问或修改任何 User/Org Project**（报错 `Resource not accessible by integration`）！
>
> **正确鉴权方案（二选一）**：
> 1. **个人仓库 / 小团队**：创建一个 **Classic PAT**（勾选 `project` 权限，若涉及私有仓库额外勾选 `repo`）或组织级 **Fine-grained PAT**（开启 Organization `Projects: Read & Write`），存入仓库 Secrets（如 `PROJECT_TOKEN`）。
> 2. **企业 / 组织生产推荐**：创建 **GitHub App**（授予 `Organization Projects: Read & Write`），在 Workflow 中通过 `actions/create-github-app-token` 动态签发短期 1 小时 Token（彻底避免人员离职 PAT 失效风险！）。

### 实战示例 1：使用官方 `actions/add-to-project` 自动入板
```yaml
name: Auto Add Issue to Project
on:
  issues:
    types: [opened, labeled]

jobs:
  add-to-project:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/add-to-project@v1
        with:
          project-url: https://github.com/users/hesphoros/projects/1
          github-token: ${{ secrets.PROJECT_TOKEN }}
          labeled: bug,enhancement,learning   # 仅含这些标签时自动加入（可省略表示全部）
          label-operator: OR
```

### 实战示例 2：新 Issue 自动入板并按标签设置自定义字段 `Priority`（借助 `gh project`）
```yaml
name: Triage Issue Priority on Project
on:
  issues:
    types: [labeled]

jobs:
  set-priority:
    if: github.event.label.name == 'P0' || github.event.label.name == 'bug'
    runs-on: ubuntu-latest
    env:
      GH_TOKEN: ${{ secrets.PROJECT_TOKEN }}
      OWNER: hesphoros
      PROJECT_NUM: 1
      ISSUE_URL: ${{ github.event.issue.html_url }}
    steps:
      - name: Add item and set Priority to P1 - High
        run: |
          # 1. 确保条目已加入 Project（若已存在会幂等返回该 item id）
          ITEM_ID=$(gh project item-add "$PROJECT_NUM" --owner "$OWNER" --url "$ISSUE_URL" --format json | jq -r '.id')

          # 2. 查询 Project Node ID 与 Priority 字段/选项 ID
          PROJECT_ID=$(gh project view "$PROJECT_NUM" --owner "$OWNER" --format json | jq -r '.id')
          FIELD_JSON=$(gh project field-list "$PROJECT_NUM" --owner "$OWNER" --format json)
          FIELD_ID=$(echo "$FIELD_JSON" | jq -r '.fields[] | select(.name=="Priority") | .id')
          OPTION_ID=$(echo "$FIELD_JSON" | jq -r '.fields[] | select(.name=="Priority") | .options[] | select(.name=="P1 - High") | .id')

          # 3. 更新单选自定义字段
          gh project item-edit \
            --project-id "$PROJECT_ID" \
            --id "$ITEM_ID" \
            --field-id "$FIELD_ID" \
            --single-select-option-id "$OPTION_ID"
```

---

## 四、Layer 3：`gh project` CLI 终端高频命令速查

官方 GitHub CLI (`gh`) 内置了完整的 `gh project` 子命令群，非常适合开发者在终端里快速建任务、改看板、做批处理。

### 1. 首次使用先补充 `project` 授权范围
```bash
gh auth refresh -s project,read:project
```

### 2. 核心命令速查表
```bash
# 查看个人或组织下所有项目列表
gh project list --owner @me
gh project list --owner my-org --closed

# 在浏览器打开或查看项目 JSON 详情
gh project view 1 --owner @me --web
gh project view 1 --owner @me --format json

# 创建新自定义字段（支持 TEXT / SINGLE_SELECT / DATE / NUMBER）
gh project field-create 1 --owner @me \
  --name "Priority" \
  --data-type "SINGLE_SELECT" \
  --single-select-options "P0 - Urgent,P1 - High,P2 - Medium,P3 - Low"

# 查看项目的所有字段结构与 Option ID
gh project field-list 1 --owner @me --format json

# 列出当前项目全部活跃条目（支持 --jq 直接筛选分析）
gh project item-list 1 --owner @me --limit 100 --format json \
  --jq '.items[] | {title: .title, status: .status, url: .content.url}'

# 把已有 Issue / PR 添加进项目
gh project item-add 1 --owner @me \
  --url https://github.com/hesphoros/hesphoros.github.io/issues/5

# 直接在项目里新建一条草稿条目（Draft Issue）
gh project item-create 1 --owner @me \
  --title "整理 GitHub Projects GraphQL 笔记" \
  --body "补充 addProjectV2ItemById 与 updateProjectV2ItemFieldValue 示例"

# 配合 Sub-issues 在终端拆解子任务（gh v2.94+）
gh issue create --title "完成视图与筛选语法笔记" --parent 5
```

---

## 五、Layer 4：GraphQL `ProjectV2` API 编程指南

GitHub Projects V2 是 **GraphQL-First** 架构（旧版 REST v3 Projects API 仅适用于已废弃的 Classic Projects）。当你需要开发同步机器人、自定义周报生成器或企业内部研发效能平台时，可直接调用 GraphQL 端点 `https://api.github.com/graphql`（终端可通过 `gh api graphql` 零配置调试）。

### 1. 查询 Project 元数据、字段与单选选项 ID
```graphql
query GetProjectMeta($login: String!, $number: Int!) {
  user(login: $login) {           # 若为组织项目，将 user 替换为 organization
    projectV2(number: $number) {
      id
      title
      fields(first: 20) {
        nodes {
          ... on ProjectV2Field {
            id
            name
            dataType
          }
          ... on ProjectV2SingleSelectField {
            id
            name
            options { id name }
          }
          ... on ProjectV2IterationField {
            id
            name
            configuration {
              iterations { id title startDate duration }
            }
          }
        }
      }
    }
  }
}
```

### 2. 将 Issue/PR 加入项目（`addProjectV2ItemById`）
```graphql
mutation AddItemToProject($projectId: ID!, $contentId: ID!) {
  addProjectV2ItemById(input: {
    projectId: $projectId,
    contentId: $contentId   # Issue/PR 的 Global Node ID（如 I_kwDO...）
  }) {
    item { id }
  }
}
```

### 3. 更新自定义字段值（`updateProjectV2ItemFieldValue`）
`value` 是联合输入对象，根据字段类型传入对应键（`singleSelectOptionId` / `iterationId` / `number` / `date` / `text`）：
```graphql
mutation UpdateStatus($projectId: ID!, $itemId: ID!, $fieldId: ID!, $optionId: String!) {
  updateProjectV2ItemFieldValue(input: {
    projectId: $projectId,
    itemId: $itemId,
    fieldId: $fieldId,
    value: { singleSelectOptionId: $optionId }
  }) {
    projectV2Item { id }
  }
}
```

---

## 六、导航与关联阅读

- **上一篇**：[[02-views-custom-fields-and-filters|02-视图布局与筛选语法实战]]
- **下一篇（Insights 洞察与个人/团队落地蓝图）**：[[04-insights-metrics-and-blueprints|04-项目洞察与实战蓝图]]
- **Token 鉴权底层知识**：[[token-overview|Token全景速览]]
- **返回总览**：[[06-workflow-and-tools/github-projects/00-moc|GitHub Projects知识体系MOC]]
