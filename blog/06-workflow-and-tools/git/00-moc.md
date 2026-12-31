---
title: 00 - Git 完整知识体系总览 (MOC)
aliases:
  - 00-Git知识体系MOC
aliases:
  - Git知识体系MOC
  - Git MOC
  - Git学习路线
  - Git分支管理与同步总览
tags:
  - git
  - version-control
  - branch-management
  - workflow
  - moc
domain: workflow-and-tools
topic: git
order: 0
status: completed
related:
  - "[[01-git-internals-and-object-model]]"
  - "[[02-branch-management-and-worktree]]"
  - "[[03-sync-merge-rebase-and-conflicts]]"
  - "[[04-undo-recovery-reflog-and-bisect]]"
  - "[[05-team-branching-models-and-releases]]"
  - "[[git-commands-cheatsheet]]"
  - "[[branch-commands-quick-ref]]"
  - "[[large-project-collaborative-workflow]]"
  - "[[large-project-workflow-recommendations]]"
  - "[[git-submodule-guide]]"
  - "[[conventional-commits-guide]]"
  - "[[commitizen-tutorial]]"
  - "[[set-custom-commit-time]]"
  - "[[troubleshooting-dirty-status-empty-diff]]"
created: 2026-12-30
updated: 2026-12-31
---

# 00 - Git 完整知识体系总览 (MOC)

> [!abstract] 模块定位
> `About Git Usage` 系统梳理 **Git 从底层数据模型到大型团队工程协作** 的完整知识体系：以 **四区架构与对象图（DAG）** 为底座，重点深挖 **分支全生命周期管理、分支同步（Fetch / Pull / Merge / Rebase / Fork Upstream / Cherry-pick）、冲突处理、撤销与 Reflog 数据救援、团队分支模型与发布治理**，并串联本库已有的 Submodule、Commit 规范与线上排障实战笔记。

---

## 知识演进图谱

```mermaid
flowchart TD
    G01["01 Git 底层原理与四区对象模型<br/>Blob/Tree/Commit/Tag · DAG · HEAD/Index"] --> G02["02 分支管理全指南<br/>switch/restore · 跟踪分支 · 清理 · Worktree"]
    G01 --> G04["04 撤销回退与数据救援<br/>reset/revert/restore · stash · reflog · bisect"]
    G02 --> G03["03 分支同步与合并策略<br/>fetch/pull · FF/3-way/Squash · rebase · 冲突"]
    G03 --> G05["05 团队协作分支模型与发布治理<br/>Git Flow/GitHub Flow/TBD · Tag/签名 · LFS"]
    G03 --> G04

    G02 -.速查与实践.-> L1["Git-Quick Check / Git基础命令"]
    G05 -.提交规范.-> L2["How to write a good Git commit / Commitizen"]
    G05 -.多仓依赖.-> L3["Submodule 子模块实战"]
    G01 -.排障案例.-> L4["Git status 显示已修改但 git diff 为空"]
```

---

## 一、核心体系深度专题（推荐按顺序精读）

| 序号 | 笔记文档 | 核心关键词 | 解决的核心问题 |
| :---: | :--- | :--- | :--- |
| 01 | [[01-git-internals-and-object-model|01-Git底层原理与四区对象模型]] | 工作区/暂存区/本地仓/远端仓、Blob/Tree/Commit/Tag、DAG、`HEAD`、分离头指针 | 从数据结构视角看透 Git，从此不再死记硬背命令 |
| 02 | [[02-branch-management-and-worktree|02-Git分支管理全指南]] | 分支指针、`git switch`、`git restore`、Upstream 跟踪分支、重命名/删除、`prune`、`git worktree` | 彻底掌握本地/远程分支全生命周期管理与多分支并行开发 |
| 03 | [[03-sync-merge-rebase-and-conflicts|03-Git分支同步与合并策略]] | `fetch` vs `pull`、FF / `--no-ff` / 三方合并 / Squash、`rebase` / `-i` / `--onto`、`--force-with-lease`、Fork 同步、`cherry-pick`、`zdiff3`、`rerere` | 搞定多人协作分支同步、变基整理历史与复杂合并冲突 |
| 04 | [[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]] | `reset (--soft/--mixed/--hard)`、`revert -m 1`、`stash`、`reflog`、`fsck`、`bisect`、`git filter-repo` | 覆盖从日常反悔、回滚线上合并到误删分支/清理泄露密钥的全部救援场景 |
| 05 | [[05-team-branching-models-and-releases|05-团队协作分支模型与发布治理]] | Git Flow、GitHub Flow、GitLab Flow、Trunk-Based、PR 合并规范、SemVer Tag、GPG/SSH 签名、`.gitattributes`、Git LFS | 建立团队级分支规范、发布门禁与仓库长期治理体系 |

---

## 二、专题速查、规范与排障实战（既有沉淀）

| 分类 | 笔记文档 | 内容速览 |
| :--- | :--- | :--- |
| **命令速查** | [[git-commands-cheatsheet|Git基础命令速查]] | 远端对比、日志查看、基础回退、`.gitignore` 与远程分支拉取速查 |
| **命令速查** | [[branch-commands-quick-ref|Git分支命令速查]] | 常用分支查看、创建、删除极简速查表 |
| **团队工作流** | [[large-project-collaborative-workflow|大型项目协作工作流]] | 大型协作项目日常 9 步开发与 PR 流程速览 |
| **团队工作流** | [[large-project-workflow-recommendations|大型项目工作流建议]] | 基于 Git Flow 的大型项目分支角色与发布建议 |
| **提交规范** | [[conventional-commits-guide|Conventional Commits规范]] | Conventional Commits 格式规范、正反示例与拆分建议 |
| **提交工具** | [[commitizen-tutorial|Commitizen教程]] | Commitizen + Husky + Commitlint 自动化提交校验配置 |
| **多仓管理** | [[git-submodule-guide|Git Submodule实战]] | Git Submodule 初始化、递归克隆、新增与子模块同步排坑 |
| **专项技巧** | [[set-custom-commit-time|Git自定义提交时间]] | 自定义 `GIT_AUTHOR_DATE` / `GIT_COMMITTER_DATE` 与补改历史提交时间 |
| **排障复盘** | [[troubleshooting-dirty-status-empty-diff|Git status显示已修改但diff为空]] | 索引 stat cache 不同步导致误报修改的完整排查与 `update-index --refresh` 修复 |

---

## 三、高频问题速查：遇到状况直接看这里

- **分支切来切去把代码改乱了 / 想知道 `HEAD` 和分支指针到底是什么** → [[01-git-internals-and-object-model|01-Git底层原理与四区对象模型]]
- **拉不到远端新分支 / 远端删了分支本地还在 / 想同时开两个分支编代码不来回 `stash`** → [[02-branch-management-and-worktree|02-Git分支管理全指南]]
- **纠结同步主干该用 `merge` 还是 `rebase` / `git pull` 老产生丑陋的 Merge Commit / Fork 仓库怎么同步上游 `upstream`** → [[03-sync-merge-rebase-and-conflicts|03-Git分支同步与合并策略]]
- **冲突时搞不清 `--ours` 和 `--theirs` 到底谁是谁（尤其是 `rebase` 时！）** → [[03-sync-merge-rebase-and-conflicts#六、合并与变基冲突解决全流程|03-Git分支同步与合并策略]]
- **误执行 `git reset --hard` 或 `git branch -D` 丢了代码 / 线上要撤销一个 Merge Commit / 误提交了密码密钥** → [[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]
- **不知道团队该选 Git Flow、GitHub Flow 还是 Trunk-Based / Windows 与 macOS 协作换行符乱跳** → [[05-team-branching-models-and-releases|05-团队协作分支模型与发布治理]]
- **`git status` 报改了但 `git diff` 什么都没有** → [[troubleshooting-dirty-status-empty-diff|Git status显示已修改但diff为空]]
