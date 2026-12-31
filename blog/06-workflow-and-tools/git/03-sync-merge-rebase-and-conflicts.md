---
title: 03 - Git 分支同步与合并策略深度详解：Fetch、Pull、Merge、Rebase 与冲突解决
aliases:
  - 03-Git分支同步与合并策略深度详解：Fetch、Pull、Merge、Rebase与冲突解决
aliases:
  - Git分支同步详解
  - Git Merge与Rebase对比
  - Git冲突解决与Fork同步
tags:
  - git
  - branch-sync
  - merge
  - rebase
  - cherry-pick
  - conflict-resolution
domain: workflow-and-tools
topic: git
order: 3
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[01-git-internals-and-object-model]]"
  - "[[02-branch-management-and-worktree]]"
  - "[[04-undo-recovery-reflog-and-bisect]]"
  - "[[05-team-branching-models-and-releases]]"
created: 2026-12-30
updated: 2026-12-31
---

# 03 - Git 分支同步与合并策略深度详解：Fetch、Pull、Merge、Rebase 与冲突解决

> [!abstract] 核心概要
> 多人协作中最频繁、也最容易翻车的操作就是**分支同步**：如何把远端最新提交拉回本地？特性分支落后 `main` 时该用 `merge` 还是 `rebase`？`rebase` 后为什么要强推，为什么必须用 `--force-with-lease`？Fork 开源仓库怎么同步 `upstream`？发生冲突时 `ours` 与 `theirs` 为什么在 `rebase` 里会反过来？本文用图解和实战命令一次性彻底讲透。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 上一篇：[[02-branch-management-and-worktree|02-Git分支管理全指南]] | 下一篇：[[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]

---

## 一、`git fetch` vs `git pull`：同步远端的第一道选择题

### 1. `git fetch`：绝对安全的“只看不动”
```bash
git fetch origin           # 拉取 origin 的所有最新提交和分支指针到 refs/remotes/origin/*
git fetch --all --prune    # 拉取所有远端，并自动清除远端已删除的跟踪分支
```
- **核心特点**：`git fetch` **绝不修改你的工作区、暂存区或任何本地分支指针**！它只更新隐藏的远程跟踪分支 `origin/main`、`origin/feat/*`。
- **最佳实践**：拉完后先预览差异再决定怎么合：
  ```bash
  git log --oneline --graph HEAD..origin/main   # 看远端比我多了哪些提交
  git diff HEAD origin/main --stat              # 看改了哪些文件
  ```

### 2. `git pull` 的三种模式（以及为什么经常产生丑陋的 Merge Commit）

`git pull` 本质上是 **`git fetch` + 一次本地整合操作**。当本地分支与远端同名分支分叉（Diverged）时，有三种整合策略：

| 模式 | 命令 | 行为 | 推荐场景 |
| :--- | :--- | :--- | :--- |
| **Merge 模式（旧默认）** | `git pull --no-rebase` | 在本地生成一个 `Merge branch 'main' of origin` 合并提交 | 容易在多人高频提交时造出大量毫无意义的菱形蜘蛛网历史 |
| **Rebase 模式（个人开发强烈推荐）** | `git pull --rebase` | 先把远端最新提交铺在下面，再把你本地尚未推送的提交**顺次重放**到顶部，保持完全线性 | **日常拉取本人或未推送提交的最清爽方案** |
| **Fast-Forward Only（最安全防意外）** | `git pull --ff-only` | 仅当本地完全没有分叉时快进更新；**一旦分叉立刻报错停止**，把决定权交还给你 | 拉取 `main` / `develop` 等公共主干分支的铁律 |

```bash
# 强烈推荐的全局拉取配置（二选一）：
git config --global pull.ff only      # 最保守安全：分叉时显式决定 merge 还是 rebase
# 或
git config --global pull.rebase true  # 最省心线性：自动将本地未推提交变基到远端之上
```

---

## 二、四大合并策略（Merge Strategies）图解与本质对比

假设从 `main` 的 `C2` 切出 `feat` 分支开发了 `F1`、`F2`；与此同时 `main` 可能没动，也可能推进到了 `M3`。

### 1. Fast-Forward（快进合并）
- **前提**：切出 `feat` 后，`main` 没有任何新提交。
- **操作**：`git switch main && git merge feat`
- **原理**：Git 不创建任何新 Commit，直接把 `main` 指针从 `C2` 瞬间前移到 `F2`！
```text
合并前： C1 ── C2 (main) ── F1 ── F2 (feat)
合并后： C1 ── C2 ── F1 ── F2 (main, feat)     <-- 历史完全线性，无合并节点
```

### 2. `--no-ff`（禁用快进的三方拓扑合并）
- **操作**：`git switch main && git merge --no-ff feat`
- **原理**：即使可以快进，也强制创建一个双父提交 `M`，清晰保留“这里曾有一条完整特性分支合入”的历史分组，方便未来一键 `git revert -m 1 M` 回滚整个功能！
```text
合并后：
C1 ── C2 ──────────── M (main)
        \            /
         F1 ──── F2 (feat)
```

### 3. Three-Way Merge（真正分叉时的三方合并）
- **前提**：`main` 推进到了 `M3`，`feat` 推进到了 `F2`。
- **原理**：Git 自动找到两者最近的**共同祖先（Merge Base）** `C2`（可用 `git merge-base main feat` 查看），对比三份快照：`C2 → M3`（主干改了什么）与 `C2 → F2`（特性改了什么）：
  - 改动互不重叠 → 自动合并并生成双父节点 `M4`；
  - 修改了同一文件的同一区域 → 暂停合并，标记冲突等你手工裁决！
```text
合并前：
C1 ── C2 ── M3 (main)
        \
         F1 ── F2 (feat)

合并后：
C1 ── C2 ── M3 ────── M4 (main)
        \            /
         F1 ──── F2 (feat)
```

### 4. Squash Merge（压缩合并）
- **操作**：`git switch main && git merge --squash feat && git commit -m "feat: xxx"`（或在 GitHub PR 点 **Squash and merge**）
- **原理**：把 `F1 + F2`（哪怕特性分支里有 30 个 `"fix typo"`、`"wip"` 脏提交）**全部压缩成工作区改动，在 `main` 上生成唯一一个干干净净的新提交 `S`**！
```text
合并后：
C1 ── C2 ── M3 ── S (main)     <-- S 只有 1 个父节点 M3，不指向 F2！
        \
         F1 ── F2 (feat)       <-- 合并完应立即删除 feat 分支！
```
> [!warning] Squash Merge 后的常见大坑
> 因为新提交 `S` 与原 `feat` 分支的 `F2` **没有父子拓扑关联**，如果你在 PR Squash 合并后**不删 `feat` 分支而是继续在上面开发再提第二次 PR**，下次合并时 Git 会把 `F1 / F2` 当成未合并改动重新比对，引发海量虚假冲突！
> **铁律**：Squash 合并后，原特性分支**立即删除**，新需求一律从最新 `main` 重开分支！

---

## 三、`git rebase`（变基同步）深度精通

`rebase` 的中文“变基”非常传神——**把你当前分支的“基底（Base）”从旧的 `C2` 搬到最新的 `M3` 上**。

### 1. 普通变基：把特性分支同步到最新 `main`

```bash
git fetch origin
git switch feat/pay
git rebase origin/main
```

```text
变基前：
C1 ── C2 ── M3 (origin/main)
        \
         F1 ── F2 (feat/pay)

变基过程：提取 F1、F2 的补丁，依次在 M3 之上重新应用，生成全新的 F1'、F2'！

变基后：
C1 ── C2 ── M3 (origin/main) ── F1' ── F2' (feat/pay)
```

> [!important] 为什么 `F1'`、`F2'` 的 Commit Hash 变了？
> 回顾 [[01-git-internals-and-object-model|第 01 篇]]：Commit 的哈希由 `tree + parent + timestamp + message` 共同算出！变基后 `F1'` 的 `parent` 从 `C2` 换成了 `M3`，**哈希必然全新生成**。因此原 `F1`、`F2` 被抛弃，本地分支与远端已推送的 `origin/feat/pay` 发生历史分叉！

### 2. 变基后如何安全推送？永远用 `--force-with-lease`！

```bash
# ❌ 危险！如果同事刚往该分支推了一个新提交，-f 会无情把它彻底覆盖抹掉！
git push -f origin feat/pay

# ✅ 安全强推：只有当远端分支当前哈希 == 我本地记忆的 origin/feat/pay 时才允许覆盖；
#    如果有人中途推了新提交，立即拒绝推送保护队友代码！
git push --force-with-lease origin feat/pay

# ✅ 进阶更稳（Git 2.30+）：同时确认远端提交确实已被整合进本地历史
git push --force-with-lease --force-if-includes origin feat/pay
```

> [!danger] Rebase 绝对不可逾越的“黄金法则”
> **绝对不要对 `main`、`develop` 或任何多人正在共同基于其开发的共享分支执行 `rebase`！**
> Rebase 只适合用于：
> 1. **你个人独占的特性分支**在提 PR 前同步 `main`、整理历史；
> 2. 团队已明确沟通好重推的极少数特殊分支。

### 3. 交互式变基 `git rebase -i`：把零碎草稿提交打磨成艺术品

提 PR 前发现自己提交了 5 条难看的记录（`wip`、`fix typo`、`debug log`、`remove debug log`）：

```bash
# 整理当前分支相对于 origin/main 的所有提交（或指定 HEAD~5）
git rebase -i origin/main
```

编辑器会弹出指令清单，常用动作速查：

| 动作 | 简写 | 效果 |
| :--- | :---: | :--- |
| `pick` | `p` | 保留该提交 |
| `reword` | `r` | 保留代码，仅重写提交信息 |
| `squash` | `s` | 合并到上一个提交，并允许合并编辑两者的提交信息 |
| `fixup` | `f` | 合并到上一个提交，**直接丢弃本条提交信息**（清理 typo 最爽！） |
| `edit` | `e` | 在该提交处暂停，允许你修改代码或拆分成多个提交后 `git rebase --continue` |
| `drop` | `d` | 彻底删除该提交 |

**隐藏效率神技：`--fixup` + `--autosquash`**
```bash
# 开发中发现 3 个提交前（hash=abc1234）漏了一个分号，直接打一条 fixup 提交：
git commit --fixup=abc1234

# 提 PR 前一行命令自动归位并合并，无需手动拖动编辑！
git rebase -i --autosquash origin/main
```

### 4. 进阶救命技：`git rebase --onto` 精准嫁接

**经典场景**：你在 `feat/A` 基础上切出了 `feat/B`（形成 `main → A1 → A2 (feat/A) → B1 → B2 (feat/B)`）。后来 `feat/A` 在 GitHub 上被 **Squash Merge** 进了 `main` 变成 `S_A`。现在你想把 `feat/B` 干净地搬到最新 `main` 上，不要把已经合过的 `A1 / A2` 再重放一遍！

```bash
# 语法：git rebase --onto <新基底> <旧基底(不含)> <要移动的分支>
git rebase --onto origin/main feat/A feat/B
```

```text
嫁接前：
main ──── S_A (origin/main)
  \
   A1 ── A2 (feat/A) ── B1 ── B2 (feat/B)

嫁接后（只精准搬运了 B1、B2！零多余冲突！）：
main ──── S_A (origin/main) ── B1' ── B2' (feat/B)
```

---

## 四、同步选型决策：分支落后主干时，选 `merge` 还是 `rebase`？

| 维度 | `git merge origin/main` | `git rebase origin/main` |
| :--- | :--- | :--- |
| **历史图结构** | 真实记录时间线与合并拓扑（可能出现大量菱形交织） | **极致清爽的完全线性历史**，极易做 `git log` 阅读与 `git bisect` 二分排查 |
| **是否重写历史** | ❌ 不重写（无需强推，随时 `git push`） | ✅ 重写分支提交哈希（需要 `--force-with-lease`） |
| **解决冲突次数** | **一次性**解决全部冲突 | 若有 10 个提交，可能每个提交都要解一次（建议先 `squash` 合并或开启 `rerere`） |
| **多人共用同一特性分支** | ✅ **强烈推荐**（不会打乱队友本地历史） | ❌ 尽量避免 |
| **个人特性分支提 PR 前同步** | 可用 | ✅ **强烈推荐** |

---

## 五、多远端同步（Fork / Upstream 工作流）与 `cherry-pick`

### 1. 开源项目 Fork 仓库如何同步上游（`origin` vs `upstream`）

当你 Fork 了一个开源仓库时，本地需要管理**两个远端**：
- `origin`：你自己的 Fork 仓库（拥有读写权限）；
- `upstream`：原始上游官方仓库（通常只读）。

```bash
# 1. 首次添加上游远端
git remote add upstream https://github.com/original-org/project.git
git remote -v   # 确认 origin 与 upstream 均已就位

# 2. 同步上游 main 到本地并推回自己的 Fork
git fetch upstream
git switch main
git merge --ff-only upstream/main   # 若你从未直接改过自己的 main，必定无痛快进！
git push origin main

# 3. 把自己正在开发的 PR 分支变基到最新上游 main
git switch feat/my-pr
git rebase upstream/main
git push --force-with-lease origin feat/my-pr
```

### 2. 精准移植单个提交：`git cherry-pick`

当你只想把 `develop` 上的某 1–2 个 Bug 修复提交精准搬到 `release/v2.4` 分支，而**不想合并整个分支**时：

```bash
git switch release/v2.4

# 1. 拣选单个提交，并用 -x 自动在 commit message 末尾追加 "(cherry picked from commit <hash>)" 方便审计追溯！
git cherry-pick -x <commit-hash>

# 2. 拣选连续区间（左开右闭 A..B，若要包含 A 则写 A^..B）
git cherry-pick -x A^..B

# 3. 仅把改动应用到工作区和暂存区，不自动提交（方便把多个 cherry-pick 合并成一个提交）
git cherry-pick -n <hash1> <hash2>

# 4. 遇到冲突时
# 手动解决冲突 -> git add <file> -> git cherry-pick --continue
# 或彻底放弃：git cherry-pick --abort
```

---

## 六、合并与变基冲突解决全流程

### 1. 强烈建议开启 `zdiff3` 三方冲突样式（让冲突秒懂 10 倍！）

默认的 2-way 冲突标记只告诉你“我的代码”和“他的代码”，完全不知道**改之前原本长什么样**，导致极难判断哪一行是删掉的、哪一行是新增的！立刻全局开启 `zdiff3`（Git 2.35+，老版本用 `diff3`）：

```bash
git config --global merge.conflictStyle zdiff3
```

开启后，冲突块会清晰展示 **三方视角**：
```cpp
<<<<<<< HEAD (当前分支改动)
int timeout = 5000;
||||||| base (共同祖先原始代码 —— 一眼看清两边各自怎么改的！)
int timeout = 3000;
=======
int timeout = 10000; // 远端分支改动
>>>>>>> origin/main
```

### 2. 经典深坑：`--ours` 与 `--theirs` 在 `merge` 和 `rebase` 中的身份反转！

> [!danger] 90% 的开发者都在这里踩过坑！
> 当冲突发生时，如果你想整文件采用某一方版本（`git checkout --ours <file>` / `git checkout --theirs <file>`），一定要看清当前是 `merge` 还是 `rebase`：
>
> | 操作 | `HEAD` 当下是谁？ | `--ours` 代表谁？ | `--theirs` 代表谁？ |
> | :--- | :--- | :--- | :--- |
> | **`git merge other`** | 你当前所在分支 | **你当前分支的代码** | 合进来的 `other` 分支代码 |
> | **`git rebase main`** | Git 先切到了 `main` 上，再逐个重放你的提交！ | **`main` 分支的代码！** | **反而是你自己的特性提交！** |
> | **`git cherry-pick X`** | 你当前所在分支 | 你当前分支的代码 | 被拣选的 `X` 提交 |

记住本质就不可能错：**`--ours` 永远指代当前 `HEAD` 指针所在的那一侧！** 在 `rebase` 执行期间，`HEAD` 临时停在目标基底（`main`）上，所以身份正好互换！

### 3. 冲突解决标准 4 步与反悔逃生舱

```bash
# 1. 查看所有冲突文件清单
git status --short    # 标记为 UU (both modified) / AA / DU 等

# 2. 编辑文件解决冲突（或使用 VS Code / Beyond Compare / git mergetool）
# 3. 标记该文件冲突已解决
git add <resolved-file>

# 4. 继续完成操作（不同命令对应不同 continue / abort）
git merge --continue        # 或放弃：git merge --abort
git rebase --continue       # 或跳过当前提交：git rebase --skip  | 放弃：git rebase --abort
git cherry-pick --continue  # 或放弃：git cherry-pick --abort
```

### 4. 自动记忆冲突解法：`git rerere`（Reuse Recorded Resolution）

当你长期维护一个特性分支，每次 `rebase` 反复遇到同一处冲突，或者在演练合并后再取消重来，开启 `rerere` 后 Git 会自动记录你的冲突解法，下次遇到完全相同的冲突直接秒解！

```bash
git config --global rerere.enabled true
```

---

## 七、本篇小结

- 拉取远端推荐默认开启 `fetch.prune = true`，按习惯选择 `pull.ff = only` 或 `pull.rebase = true`；
- 个人特性分支同步主干优先 `rebase` + `--force-with-lease`，多人共享分支严禁 `rebase`；
- 开启 `merge.conflictStyle = zdiff3` 与 `rerere.enabled = true`，牢记 `rebase` 期间 `ours/theirs` 身份反转规律。

下一篇进入“后悔药与急救箱”专题：**`reset` / `revert` / `restore` / `stash` / `reflog` 数据救援与 `bisect` 二分查 Bug** → [[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]
