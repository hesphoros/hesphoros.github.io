---
title: 01 - Git 底层原理与四区对象模型
aliases:
  - 01-Git底层原理与四区对象模型
aliases:
  - Git底层原理
  - Git对象模型与四区架构
  - Git DAG与HEAD原理
tags:
  - git
  - internals
  - dag
  - version-control
domain: workflow-and-tools
topic: git
order: 1
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[02-branch-management-and-worktree]]"
  - "[[03-sync-merge-rebase-and-conflicts]]"
  - "[[04-undo-recovery-reflog-and-bisect]]"
  - "[[troubleshooting-dirty-status-empty-diff]]"
created: 2026-12-30
updated: 2026-12-31
---

# 01 - Git 底层原理与四区对象模型

> [!abstract] 核心概要
> 绝大多数人对 `rebase`、`reset`、分离头指针（Detached HEAD）、远程跟踪分支感到困惑，根源在于把 Git 当成了“一堆零散命令的集合”，而没有看清它底层极其优雅的**内容寻址文件系统（Content-Addressable Filesystem）与有向无环图（DAG）**。掌握本篇的四区流转、四大核心对象与指针机制后，所有高级分支操作都将一目了然。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 下一篇：[[02-branch-management-and-worktree|02-Git分支管理全指南]]

---

## 一、Git 的四个核心区域与数据流向

Git 管理代码并不是“直接存到服务器”，而是由 **4 个独立区域**协同工作：

```mermaid
flowchart LR
    WT["1. 工作区<br/>Working Tree<br/>(当前磁盘可见文件)"]
    IDX["2. 暂存区 / 索引<br/>Index / Stage<br/>(.git/index 二进制快照表)"]
    REPO["3. 本地仓库<br/>Local Repository<br/>(.git/objects & refs)"]
    REM["4. 远程仓库<br/>Remote Repository<br/>(origin / upstream)"]

    WT -- "git add" --> IDX
    IDX -- "git commit" --> REPO
    REPO -- "git push" --> REM

    REM -- "git fetch (仅更新 refs/remotes/*)" --> REPO
    REPO -- "git merge / rebase" --> WT
    REM -. "git pull (= fetch + merge/rebase)" .-> WT

    IDX -- "git restore <file>" --> WT
    REPO -- "git restore --staged <file>" --> IDX
    REPO -- "git switch / reset --hard" --> WT
```

| 区域 | 物理位置 | 核心作用 | 关键认知 |
| :--- | :--- | :--- | :--- |
| **工作区（Working Tree）** | 项目根目录（除 `.git/` 外） | 你用编辑器直接读写的文件 | 未 `git add` 的修改仅存在于工作区，Git 尚未为它生成快照对象 |
| **暂存区（Index / Stage）** | `.git/index` 二进制文件 | 准备进入**下一次提交**的精确文件清单（路径 + 权限 + Blob 哈希 + 文件 stat 缓存） | `git add` 本质是把文件内容压缩成 Blob 写入 `.git/objects`，并把哈希登记进 `.git/index`（stat 缓存异常会导致 [[troubleshooting-dirty-status-empty-diff|Git status显示已修改但diff为空]]） |
| **本地仓库（Local Repo）** | `.git/objects/` + `.git/refs/` | 存放完整提交历史、所有分支指针与标签 | **99% 的 Git 操作（提交、建分支、切分支、合并、查看历史）完全离线在本地完成** |
| **远程仓库（Remote Repo）** | GitHub / GitLab / Gitea 等 | 团队共享协作的远端镜像 | 本地通过 `.git/refs/remotes/<remote>/*` 缓存远端分支上一次同步时的位置快照 |

---

## 二、Git 不是按“差异”存文件，而是按“完整快照”存对象

与 SVN/CVS 记录每个文件的逐版本文本补丁不同，**Git 每次提交都会记录整个项目的一份完整快照（Snapshot）**——如果某个文件没改，新快照只需直接复用旧文件的指针，无需重复存储！（底层打包 `git gc` 生成 `.pack` 时才会用类似二进制增量的方式压缩物理磁盘空间。）

### Git 的四大底层对象（全部存于 `.git/objects/`）

每个对象都根据其**类型 + 长度 + 内容**计算 SHA-1（或 SHA-256）哈希作为全局唯一 ID，内容一变哈希必变（不可变对象）：

```mermaid
flowchart TB
    TAG["Tag 对象 (附注标签 v1.0.0)<br/>指向某个 Commit + 签名/附注"] --> C2["Commit 对象 C2<br/>tree: T2<br/>parent: C1<br/>author / committer / message"]
    C2 --> C1["Commit 对象 C1<br/>tree: T1<br/>parent: null"]

    C2 --> T2["Tree 对象 T2 (根目录清单)"]
    T2 --> B1["Blob 对象 (README.md 内容)"]
    T2 --> TSub["Tree 对象 (src/ 子目录)"]
    TSub --> B2["Blob 对象 (main.cpp v2 内容)"]

    C1 --> T1["Tree 对象 T1"]
    T1 --> B1
    T1 --> B3["Blob 对象 (main.cpp v1 内容)"]
```

| 对象类型 | 存储内容 | 注意点 |
| :--- | :--- | :--- |
| **`blob`** | 单个文件的纯字节内容（**不含文件名和路径**！） | 两个不同路径下内容完全相同的文件，共享同一个 `blob` 对象 |
| **`tree`** | 目录清单：记录每个子项的权限模式（`100644`/`100755`/`040000`/`160000`）、对象类型、哈希值与文件名 | 类似操作系统的目录 inode 表；`160000` 代表 [[git-submodule-guide|Git Submodule]] 指针 |
| **`commit`** | 指向根 `tree` 的哈希 + 0 个或多个 `parent` 提交哈希 + 作者/提交者/时间戳 + 提交说明 | 普通提交 1 个 parent；初始提交 0 个；**Merge Commit 有 2 个（或更多）parent**！正因为 Commit 通过 `parent` 反向链接，所有提交构成了一张**有向无环图（DAG）** |
| **`tag`** | 附注标签（Annotated Tag）：指向目标 `commit` + 标签名 + 打标人 + 说明 + 可选 GPG/SSH 签名 | 轻量标签不是对象，只是一个普通引用文件 |

### 动手亲眼验证底层对象（Plumbing 命令）

```bash
# 查看当前 HEAD 指向的 Commit 原始结构
git cat-file -p HEAD

# 查看该 Commit 对应的根 Tree（目录清单）
git cat-file -p HEAD^{tree}

# 查看某个对象的类型与大小
git cat-file -t <hash>
git cat-file -s <hash>
```

---

## 三、引用（Refs）、分支指针与 `HEAD` 的本质

理解下面三句话，你就彻底打通了 Git 分支的任督二脉：

1. **分支（Branch）根本不是“代码的副本”，而只是一个 41 字节的纯文本文件**（位于 `.git/refs/heads/<branch>`），里面仅仅记录了它当前指向的那个 Commit 的 40 位十六进制 SHA-1 哈希！
   - 所以在 Git 里创建分支、切换分支、删除分支都是**微秒级、几乎零磁盘开销**的指针操作。
2. **远程跟踪分支（Remote-Tracking Branch）** 存于 `.git/refs/remotes/<remote>/<branch>`，同样是 41 字节文本文件，记录“上一次 `git fetch` 或 `git push` 时，远端那条分支停在哪个 Commit”。它只能由 Git 网络同步命令自动更新，你**不能直接站在远程跟踪分支上提交**。
3. **`HEAD` 是一个指向“当前所在分支”的符号引用**（位于 `.git/HEAD`），正常情况下内容为：
   ```text
   ref: refs/heads/main
   ```
   当你执行 `git commit` 时，Git 会做两件事：创建新 Commit `C_new`（parent 指向当前 `HEAD` 所指的 Commit），然后**自动把 `HEAD` 指向的那条分支指针往前拨动一格到 `C_new`**！

```text
正常附着状态 (Attached HEAD):
  HEAD ──▶ refs/heads/feature/auth ──▶ C3 ──▶ C2 ──▶ C1
                                              ▲
                         refs/heads/main ─────┘

分离头指针状态 (Detached HEAD，直接 checkout 某个 commit/tag/origin/main):
  HEAD ──────────────────────────────▶ C2 ──▶ C1
                                       ▲
                  refs/heads/main ─────┘
```

### 什么是“分离头指针（Detached HEAD）”？遇到怎么办？

当你执行 `git checkout <commit-hash>`、`git checkout v1.0.0` 或 `git checkout origin/main` 时，`.git/HEAD` 里直接写入了具体的 40 位哈希而不是 `ref: refs/heads/...`，这就进入了 **Detached HEAD** 状态。

- **只读查看/编译测试**：完全安全，看完直接 `git switch main` 切回去即可。
- **不小心在 Detached HEAD 下做了新提交**：这些提交没有被任何分支名指向，一旦切走就会变成“悬空提交（Dangling Commit）”，未来可能被 `git gc` 回收。
- **正确拯救方式**：立刻在当前位置新建分支把它“拴住”：
  ```bash
  git switch -c rescue/my-work
  # 或若已经切走了，用 git reflog 找回哈希后再建分支：
  git switch -c rescue/my-work <commit-hash>
  ```

---

## 四、Git 引用表达语法速查（精准定位任意提交）

后续分支管理、变基、回退命令都会高频用到以下定位语法：

| 写法 | 含义 | 常见误区提醒 |
| :--- | :--- | :--- |
| `HEAD~1` / `HEAD~3` | 沿**第一父提交**向上回溯 1 代 / 3 代 | 常用，线性回溯首选 |
| `HEAD^1` / `HEAD^2` | Merge Commit 的第 1 个父提交（被合入的目标分支） / 第 2 个父提交（合进来的特性分支） | `HEAD~2` 是爷爷，而 `HEAD^2` 是**合并提交的第二个爸爸**，二者完全不同！ |
| `A..B`（双点） | 在 `B` 可达、但不在 `A` 可达的提交集合（用于 `git log main..feature` 看特性分支独有提交） | 注意 `git diff A..B` 等价于比较两个端点快照，语义与 `log` 不同 |
| `A...B`（三点） | 在 `log` 中表示 `A` 和 `B` 各自独有的提交（对称差）；在 **`git diff A...B`** 中表示**从 `A` 和 `B` 的共同祖先到 `B` 的改动**（即 GitHub PR 的实际 Diff 算法！） | 强烈推荐看分支改动用 `git diff main...HEAD` |
| `@{u}` / `@{upstream}` | 当前分支绑定的上游远程跟踪分支（如 `origin/feature/x`） | 写脚本神器：`git log @{u}..HEAD` 看本地尚未推送的提交 |

---

## 五、本篇小结

- Git 的核心是**不可变内容寻址对象（Blob / Tree / Commit / Tag）+ 轻量的可变文本指针（Branches / HEAD / Remotes）**。
- 理解 `Working Tree → Index → Local Repo → Remote Repo` 四区边界与 `HEAD → Branch → Commit DAG` 指针链，就能精准预判每一条 Git 命令的副作用。

下一篇进入实战核心：**全面掌握 Git 分支管理、远程跟踪关系、清理策略与 `git worktree` 多分支并行开发** → [[02-branch-management-and-worktree|02-Git分支管理全指南]]
