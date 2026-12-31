---
title: 02 - Git 分支管理全指南：创建、切换、跟踪、清理与 Worktree
aliases:
  - 02-Git分支管理全指南：创建、切换、跟踪、清理与Worktree
aliases:
  - Git分支管理详解
  - Git Branch与Worktree指南
  - Git远程跟踪分支管理
tags:
  - git
  - branch-management
  - worktree
  - upstream
domain: workflow-and-tools
topic: git
order: 2
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[01-git-internals-and-object-model]]"
  - "[[03-sync-merge-rebase-and-conflicts]]"
  - "[[05-team-branching-models-and-releases]]"
  - "[[branch-commands-quick-ref]]"
created: 2026-12-30
updated: 2026-12-31
---

# 02 - Git 分支管理全指南：创建、切换、跟踪、清理与 Worktree

> [!abstract] 核心概要
> 分支是 Git 最具生产力的特性。本文系统覆盖**现代分支切换命令（`git switch` / `git restore`）、分支全生命周期操作（查看/创建/重命名/安全删除/孤儿分支）、本地分支与远程跟踪分支（Upstream）的绑定与排错、过期分支批量清理**，以及被严重低估的高效神器 **`git worktree`（同时检出多个分支并行开发）**。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 上一篇：[[01-git-internals-and-object-model|01-Git底层原理与四区对象模型]] | 下一篇：[[03-sync-merge-rebase-and-conflicts|03-Git分支同步与合并策略]]

---

## 一、拥抱现代命令：`git switch` 与 `git restore`（告别过载的 `checkout`）

传统 `git checkout` 一个人干了太多完全不相关的事（切换分支、创建分支、丢弃工作区文件修改、检出历史文件），极其容易手滑把未提交代码直接覆盖丢掉。自 **Git 2.23** 起，官方将其清晰拆分为两条专职命令：

| 场景 | 现代推荐命令（强烈建议） | 传统等价命令 |
| :--- | :--- | :--- |
| 切换到已有分支 | `git switch main` | `git checkout main` |
| 创建并切换到新分支 | `git switch -c feat/pay` | `git checkout -b feat/pay` |
| 基于指定起点创建分支 | `git switch -c hotfix/v1 origin/main` | `git checkout -b hotfix/v1 origin/main` |
| 切回上一个所在分支 | `git switch -` | `git checkout -` |
| 仅丢弃工作区某文件改动 | `git restore src/app.cpp` | `git checkout -- src/app.cpp` |
| 取消暂存（保留工作区改动） | `git restore --staged src/app.cpp` | `git reset HEAD src/app.cpp` |

---

## 二、分支查看与全维度诊断

只会 `git branch` 远远不够，日常排查分支状态最常用的组合参数：

```bash
# 1. 查看本地分支 + 对应上游远程跟踪分支 + 领先/落后提交数（最推荐！）
git branch -vv
# 示例输出：
# * feat/auth  9a2f1c3 [origin/feat/auth: ahead 2, behind 1] feat: add jwt refresh
#   main       4e1b0a8 [origin/main] chore: bump version
#   old-demo   7c8d1e2 [origin/old-demo: gone] wip   <-- gone 表示远端已被删除！

# 2. 同时查看本地分支与所有远程跟踪分支
git branch -a

# 3. 仅查看远程跟踪分支
git branch -r

# 4. 按最近提交时间倒序查看分支（快速找到你上周改的那个分支名！）
git branch --sort=-committerdate -v

# 5. 查看哪些分支已经合并进当前分支 / 尚未合并进 main
git branch --merged main
git branch --no-merged main

# 6. 反查某个具体 Commit（如某次线上 Bug 修复）已经进入了哪些分支
git branch -a --contains <commit-hash>
```

---

## 三、分支创建、重命名与删除（本地 + 远端全套规范）

### 1. 创建分支的最佳实践

```bash
# 切记：创建特性分支前先拉取最新远端基线，避免基于一周前的旧 main 开分支！
git fetch origin
git switch -c feat/binary-delta origin/main

# 从某个历史 Tag 创建修复分支
git switch -c hotfix/2.4.1 v2.4.0

# 创建“孤儿分支”（没有任何父提交和历史，常用于 gh-pages 文档分支或全新独立分支）
git switch --orphan gh-pages
git rm -rf .    # 清空暂存区与工作区原文件后，再放入全新内容提交
```

> [!warning] 切换分支时工作区有未提交修改会发生什么？
> - 如果修改的文件在目标分支与当前分支之间**没有差异**，Git 会把你的未提交修改“顺手带过去”；
> - 如果修改的文件在目标分支与当前分支之间**存在差异**，Git 会拒绝切换以防覆盖你的工作！此时应先 `git stash push -m "wip"` 或 `git commit`（更进阶方案见下方 `git worktree`）。

### 2. 重命名分支（本地 + 远端完整 4 步）

千万别只改本地名字就完事，远端和上游跟踪关系必须同步更新：

```bash
# Step 1: 重命名本地分支（-m 安全重命名，-M 强制覆盖同名）
git branch -m old-name new-name

# Step 2: 推送新分支到远端并绑定新的 upstream
git push -u origin new-name

# Step 3: 删除远端旧分支
git push origin --delete old-name

# Step 4: 若团队其他成员也拉过旧分支，让他们执行同步修复：
# git fetch origin --prune
# git branch -m old-name new-name
# git branch -u origin/new-name new-name
```

### 3. 删除分支（安全删除 vs 强制删除 vs 远端删除）

```bash
# 1. 安全删除本地分支：Git 会检查该分支是否已合并到当前分支或其上游，未合并则拒绝！
git branch -d feat/login

# 2. 强制删除本地分支（常用于 PR 在 GitHub 上被 Squash Merge 后，Git 识别不到原 commit 拓扑）
git branch -D feat/login

# 3. 删除远端分支（推荐明确写法，不推荐易手误的 git push origin :branch）
git push origin --delete feat/login
```

---

## 四、深入理解“本地分支 ↔ 远程跟踪分支（Upstream）”映射

很多同学疑惑：为什么有的分支直接 `git pull` / `git push` 就行，有的却报错 `There is no tracking information for the current branch`？

本质在于 `.git/config` 中是否为该本地分支配置了 **Upstream（上游跟踪关系）**：

```ini
[branch "feat/auth"]
    remote = origin
    merge = refs/heads/feat/auth
```

### 常见建立与修改 Upstream 的场景

```bash
# 场景 1：本地新建分支，首次推送到远端并自动绑定 upstream（-u 等价于 --set-upstream-to）
git push -u origin feat/auth

# 场景 2：拉取同事刚推到远端的分支到本地并自动建立跟踪
git fetch origin
git switch feat/colleague-work
# （Git 2.23+ 的 DWIM 特性：若本地不存在同名分支且唯一匹配 origin/feat/colleague-work，
#   git switch 会自动等价执行 git switch -c feat/colleague-work --track origin/feat/colleague-work！）

# 场景 3：为已存在的本地分支补绑或改绑上游
git branch -u origin/feat/auth                # 为当前分支绑定
git branch -u origin/main local-main          # 为指定分支绑定

# 场景 4：解除上游绑定
git branch --unset-upstream

# 场景 5：一劳永逸配置 Git 自动设置新分支推送 upstream（Git 2.37+ 强烈推荐！）
git config --global push.autoSetupRemote true
# 开启后，新建本地分支首次只需直接敲 git push，自动创建同名远端分支并绑定 upstream！
```

---

## 五、分支清理与垃圾回收（告别上百个僵尸分支）

团队协作几个月后，PR 合并完远端分支已经被 GitHub 自动删了，但本地 `git branch -a` 里还躺着几十个死分支：

```bash
# 1. 清理本地缓存的“远端已不存在”的跟踪分支（origin/*）
git fetch --prune
# 或设置为全局默认，以后每次 fetch/pull 自动修剪远端已删分支（强烈推荐！）
git config --global fetch.prune true

# 2. 查看哪些本地分支对应的远端分支已经 gone（已删除）
git branch -vv | grep ': gone]'

# 3. 安全批量删除本地所有【远端已 gone】的分支（macOS / Linux）
git fetch -p && git branch -vv | awk '/: gone]/{print $1}' | xargs -r git branch -d
# （若团队用 Squash Merge，可先人工核对列表，确认无误再将 -d 改为 -D）

# 4. 批量清理所有已合并进 main 的本地分支（排除 main/master/develop 及当前分支）
git branch --merged main | grep -vE '^\*|main|master|develop' | xargs -r git branch -d
```

---

## 六、高效神器：`git worktree`（告别频繁 `stash` 与重新编译）

### 真实痛点场景
你正在 `feat/huge-refactor` 分支改了 30 个 C++ 文件，编译缓存跑了 10 分钟，代码改到一半根本编不过；突然线上告警，需要立刻切到 `main` 开一个 `hotfix/crash` 分支修 Bug 并跑完整测试！

传统做法：`git stash` → `git switch main` → 破坏所有 CMake/增量编译产物重新全量编译 10 分钟 → 修完切回去 → `git stash pop` → 又全量重编译 10 分钟！

### `git worktree` 的优雅解法

`git worktree` 允许你**基于同一个 `.git` 仓库对象库，在磁盘上同时检出多个互不干扰的分支目录**！它们共享同一份 `.git/objects` 和分支状态（零重复克隆），却各自拥有独立的工作区、暂存区和编译目录！

```bash
# 1. 在当前仓库同级目录，为 hotfix 分支新开一个独立工作树
git worktree add ../myproj-hotfix -b hotfix/crash origin/main

# 2. 立刻在新目录里修 Bug、编译、测试、提交、推送，原目录的修改和编译缓存毫发无损！
cd ../myproj-hotfix
# ... fix, test, commit, push ...

# 3. 查看当前仓库挂载的所有工作树
git worktree list

# 4. 用完清理该工作树（会删除对应目录并注销关联）
cd ../myproj
git worktree remove ../myproj-hotfix

# 5. 若手动 rm -rf 了工作树目录，清理残留元数据
git worktree prune
```

> [!warning] `git worktree` 唯一规则
> **同一条分支不能同时在两个 worktree 中被检出**（否则两个目录会互相抢着推进同一个分支指针）。一个 worktree 检出 `feat/a`，另一个检出 `hotfix/b` 或 Detached HEAD，完全互不冲突！

---

## 七、分支命名规范与仓库保护规则

### 1. 工业级分支命名约定（用 `/` 形成层次化分组）

| 前缀 | 定位 | 命名示例 | 生命周期 |
| :--- | :--- | :--- | :--- |
| `main` | 生产稳定主干（随时可发布） | `main` | 永久受保护 |
| `develop` | 集成分支（Git Flow 使用） | `develop` | 永久受保护 |
| `feat/` | 新功能开发 | `feat/128-binary-delta-zstd` | 合并后即删 |
| `fix/` / `bugfix/` | 常规缺陷修复 | `fix/path-sanitizer-ads` | 合并后即删 |
| `hotfix/` | 生产紧急热修 | `hotfix/v2.4.1-oom-guard` | 合入 main 后即删 |
| `release/` | 发版稳定化准备 | `release/v2.5.0` | 打 Tag 合并后删 |
| `refactor/` / `docs/` / `chore/` | 重构 / 文档 / 构建依赖 | `docs/git-branch-guide` | 合并后即删 |

### 2. 服务端分支保护规则（GitHub Rulesets / GitLab Protected Branches）
对 `main` / `release/*` 至少应开启以下保护：
- 禁止直接 `push`，必须通过 Pull Request / Merge Request 合入；
- 禁止 `force push`（重写主干历史）与禁止删除分支；
- 要求至少 1–2 名 `CODEOWNERS` 评审通过 + 必选 CI Status Checks 全绿；
- （可选）要求“提交前分支必须与 `main` 保持最新” + 强制线性历史（Require linear history）。

---

## 八、本篇小结

- 用 `git switch` / `git restore` 替代过载的 `git checkout`，配置 `push.autoSetupRemote = true` 与 `fetch.prune = true` 消除 80% 的日常分支摩擦；
- 用 `git branch -vv` 一眼看穿本地、远端跟踪与 `gone` 僵尸分支；
- 遇到紧急热修、并行 Code Review 或大型 C++ 项目切分支重编译痛点时，果断使用 `git worktree`。

下一篇直击团队协作最核心也最容易踩坑的领域：**分支同步与合并策略全解（Fetch / Pull / Merge / Rebase / Fork 同步 / Cherry-pick 与冲突实战）** → [[03-sync-merge-rebase-and-conflicts|03-Git分支同步与合并策略]]
