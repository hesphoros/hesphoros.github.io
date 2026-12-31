---
title: Git 日常高频命令速查手册
aliases:
  - Git
aliases:
  - Git基础命令
  - Git命令速查
tags:
  - git
  - cheatsheet
  - basics
domain: workflow-and-tools
topic: git
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[01-git-internals-and-object-model]]"
  - "[[02-branch-management-and-worktree]]"
  - "[[03-sync-merge-rebase-and-conflicts]]"
created: 2026-03-01
updated: 2026-12-31
---

# Git 日常高频命令速查手册

> [!abstract] 核心概要
> 汇总日常最高频的 Git 基础命令：对比远端差异、查看提交哈希与日志、基础版本回退、`.gitignore` 忽略规则以及远程分支拉取速查。完整原理与进阶操作详见 [[06-workflow-and-tools/git/00-moc|Git知识体系MOC]]。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 进阶分支管理：[[02-branch-management-and-worktree|02-Git分支管理全指南]] | 分支同步：[[03-sync-merge-rebase-and-conflicts|03-Git分支同步与合并策略]]

---

## 对比远程仓库和本地仓库的差异

~~~bash
git fetch origin
git diff origin/main
~~~

![image-20250507162053266](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20250507162053266.png)

![image-20250507162134478](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20250507162134478.png)

## 查看当前提交

~~~bash
git show
~~~

这将展示当前分支最新一次提交的：

- 提交哈希（commit hash）
- 作者
- 日期
- 提交信息
- 变动的文件和代码差异（diff）

### ✅ 只看当前提交的哈希（ID）：

```bash
git rev-parse HEAD
```

输出例子：

```
e5f6a8d09c62aaf643c89f0a5f56a4ef9890c0ba
```

------

### ✅ 简要格式查看最近一次提交：

~~~bash
git log -1
~~~

### ✅ 查看当前 HEAD 的提交哈希

```bash
git rev-parse HEAD
```

只输出类似这样的 SHA：

```bash
a1b2c3d4e5f67890123456789abcdef12345678
```



## **Git日志及状态查看**

查看所有提交的日志记录，命令如下

~~~bash
git log
~~~

效果如下图所示：

![image-20250526134159306](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20250526134159306.png)

当我们的日志越来越多，可能想要简化查看，可以输入如下命令

> –oneline：在一行显示简略信息

![image-20250526134318927](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20250526134318927.png)

## Git 版本回退

~~~bash
git reset --hard 版本号  
~~~

版本号使用以下命令查看

~~~
git log --oneline
~~~

## Git 忽略文件

在 .git 文件夹同级目录下新增`.gitignore`的忽略文件并写入忽略规则

![image-20250526134633203](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20250526134633203.png)

![image-20250526134751794](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20250526134751794.png)


## Git 拉取远程分支

```bash
# 查看远程分支
git branch -r

# 查看本地分支
git branch

# 拉取远程分支并创建本地分支（现代写法：git switch -c 本地分支 origin/远程分支）
git checkout -b 本地分支 origin/远程分支

# 拉取远程分支
git pull origin 远程分支

# 建立上游跟踪关系
git branch --set-upstream-to=origin/远程分支名 本地分支名

# 拉取分支
git pull

# 遇到本地冲突，放弃本地分支重新拉取远端（慎用！会丢弃本地独有提交）
git branch -D 本地分支名称
```

> [!tip] 延伸阅读
> 更多关于 `git switch`、Upstream 跟踪机制、`git fetch --prune` 与安全同步策略，见 [[02-branch-management-and-worktree|02-Git分支管理全指南]] 与 [[03-sync-merge-rebase-and-conflicts|03-Git分支同步与合并策略]]。
