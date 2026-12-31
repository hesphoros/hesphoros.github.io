---
title: Git 常用分支命令极简速查
aliases:
  - Git-Quick Check of Common Branch Commands
aliases:
  - Git分支命令速查
  - Git Branch Cheatsheet
tags:
  - git
  - branch-management
  - cheatsheet
domain: workflow-and-tools
topic: git
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[02-branch-management-and-worktree]]"
  - "[[03-sync-merge-rebase-and-conflicts]]"
created: 2026-03-01
updated: 2026-12-31
---

# Git 常用分支命令极简速查

> [!abstract] 核心概要
> 1 分钟速查 Git 分支查看、创建、切换与本地/远端删除命令。如需深入学习 `git switch`、Upstream 跟踪、过期分支清理与 `git worktree`，请参阅 [[02-branch-management-and-worktree|02-Git分支管理全指南]]。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 完整深度指南：[[02-branch-management-and-worktree|02-Git分支管理全指南]]

---

## 1. 查看当前所在分支

```bash
git branch
```
或者带高亮显示当前分支（前面有 `*` 号）：

```bash
git status
```

## 2. 创建新分支

```bash
git branch 分支名
```
例如：

```bash
git branch feature/login
```

或**直接切换并创建新分支**：

```bash
git checkout -b 分支名
```
例如：

```bash
git checkout -b feature/login
```

## 3. 删除本地分支

```bash
git branch -d 分支名    # 安全删除（分支已合并到主分支才可删）
git branch -D 分支名    # 强制删除（未合并分支也可删，慎用）
```
例如：

```bash
git branch -d feature/login
git branch -D feature/login
```

## 4. 删除远程分支

```bash
git push origin --delete 分支名
```
例如：

```bash
git push origin --delete feature/login
```

---

**温馨提示：**
- 删除分支前建议先切换到其他分支（如 `main`）。
- 分支名区分大小写。
