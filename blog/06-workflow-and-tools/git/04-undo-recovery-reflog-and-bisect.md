---
title: 04 - Git 撤销回退与数据救援：Reset、Revert、Stash、Reflog 与 Bisect
aliases:
  - 04-Git撤销回退与数据救援：Reset、Revert、Stash、Reflog与Bisect
aliases:
  - Git撤销与回退详解
  - Git Reset与Revert对比
  - Git Reflog数据救援与Bisect
tags:
  - git
  - reset
  - revert
  - stash
  - reflog
  - bisect
  - filter-repo
domain: workflow-and-tools
topic: git
order: 4
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[01-git-internals-and-object-model]]"
  - "[[03-sync-merge-rebase-and-conflicts]]"
  - "[[05-team-branching-models-and-releases]]"
  - "[[set-custom-commit-time]]"
created: 2026-12-30
updated: 2026-12-31
---

# 04 - Git 撤销回退与数据救援：Reset、Revert、Stash、Reflog 与 Bisect

> [!abstract] 核心概要
> 写代码总会手滑：刚提交发现漏了一个文件、把不该推的改动合进了 `main`、不小心 `git reset --hard` 或 `git branch -D` 删掉了半天心血、或者线上冒出隐蔽 Bug 不知道是哪次提交引入的。本文把 Git 的**全套撤销矩阵（`restore` / `reset` / `revert`）、`stash` 暂存高阶用法、`reflog` + `fsck` 数据救援、`bisect` 二分抓虫**以及**彻底抹除历史敏感密钥（`git filter-repo`）**一网打尽。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 上一篇：[[03-sync-merge-rebase-and-conflicts|03-Git分支同步与合并策略]] | 下一篇：[[05-team-branching-models-and-releases|05-团队协作分支模型与发布治理]]

---

## 一、三剑客全景对比：`restore` vs `reset` vs `revert`

先看清每一条命令到底动了 [[01-git-internals-and-object-model|Git 四大区域]] 中的哪几层：

| 命令 | 移动分支指针 `HEAD`? | 修改暂存区 `Index`? | 修改工作区 `Working Tree`? | 是否重写历史? | 适用场景 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`git restore <file>`** | ❌ | ❌ | ✅ 丢弃工作区改动 | ❌ | 撤销单个文件的未暂存修改 |
| **`git restore --staged <file>`** | ❌ | ✅ 移出暂存区 | ❌ 保留工作区改动 | ❌ | 撤销 `git add` |
| **`git reset --soft <ref>`** | ✅ 回退指针 | ❌ 保留原暂存内容 | ❌ 保留工作区改动 | ✅（仅本地安全） | 撤销最近几次 `commit`，保留改动准备重新合并提交 |
| **`git reset --mixed <ref>`**（默认） | ✅ 回退指针 | ✅ 重置为 `<ref>` | ❌ 保留工作区改动 | ✅（仅本地安全） | 撤销提交并取消 `add`，准备重新挑文件分批提交 |
| **`git reset --hard <ref>`** | ✅ 回退指针 | ✅ 重置为 `<ref>` | ✅ **强制覆盖丢弃！** | ✅（高危！） | 彻底抛弃本地提交与未提交修改（使用前请确认无未提交心血） |
| **`git revert <commit>`** | ✅ **前进 1 格生成新提交** | ✅ | ✅ | ❌ **不重写历史！** | **公共分支（`main`/`develop`）唯一推荐的线上回滚方式！** |

---

## 二、常见日常撤销场景速查

### 1. 刚提交完发现漏了文件或 Commit Message 写错了（尚未推送）
```bash
# 仅修改最后一次提交的说明
git commit --amend -m "fix(auth): handle expired refresh token"

# 补加漏掉的文件，沿用原提交信息
git add missed_file.cpp
git commit --amend --no-edit
```

### 2. 把最近 3 次本地乱提交撤回，合并成 1 次干净提交
```bash
git reset --soft HEAD~3
git commit -m "feat(delta): implement streaming zstd plugin"
```

### 3. 彻底清空工作区中未跟踪（Untracked）的杂乱构建产物
```bash
# 先干跑预览将被删除哪些文件和目录（强烈建议每次先 -n！）
git clean -ndf

# 确认无误后再真正删除（-d 包含目录，-f 强制；加 -x 会连 .gitignore 里的也删，慎用！）
git clean -df
```

---

## 三、公共分支安全回滚：`git revert` 与回滚 Merge Commit 的隐蔽大坑

### 1. 回滚普通提交
```bash
# 回滚单个提交（生成一条反向抵消的新提交）
git revert <commit-hash>

# 回滚连续多个提交，且先不自动逐条提交，最后统一打成一个回滚提交
git revert -n <oldest-hash>^..<newest-hash>
git commit -m "revert: roll back experimental cache layer"
```

### 2. 回滚合并提交（Merge Commit）必须指定主线 `-m 1`

回滚双父节点 `M` 时，Git 不知道你认为哪一边是“主干”、哪一边是“合进来的分支”，直接 `git revert M` 会报错！必须加上 **`-m 1`**（保留第 1 父节点即主干 `main`，撤销第 2 父节点即合入的特性分支）：

```bash
# 先确认 M 的两个父节点顺序（第 1 个通常是被合入的 main）
git show --summary <merge-hash>

# 撤销该次合并带来的全部改动
git revert -m 1 <merge-hash>
```

> [!danger] 经典大坑：以后想把被 Revert 的特性分支“重新修好再合回 `main`”时，为什么代码全丢了？！
> 假设你把 `feat/pay` 合并到 `main`（产生 `M`），上线出 Bug 后在 `main` 上执行了 `git revert -m 1 M`（产生 `R`）。
> 一周后你在 `feat/pay` 上加了一个修复提交 `F3`，然后再次 `git merge feat/pay` 到 `main`——**你会惊恐地发现，原来 `feat/pay` 的 `F1 / F2` 代码全都消失了，只有 `F3` 进来了！**
>
> **根因**：因为 `F1 / F2` 在拓扑上早已是 `main` 的祖先（经由 `M`），Git 认为它们已经合过了，而 `R` 的撤销在后面生效，所以不会重新引入 `F1 / F2`！
>
> **正确解法（二选一）**：
> 1. **Revert the Revert（最标准）**：在 `main` 上先把那次撤销提交 `R` 再反向撤销回来：`git revert R` → 重新恢复 `F1 / F2`，然后再合入 `F3`；
> 2. **重放新提交**：用 `git rebase --no-ff` / `git cherry-pick` 给 `F1 / F2` 赋予全新 Commit Hash 后再合并。

---

## 四、`git stash` 暂存栈高阶用法

临时要切分支或拉代码，又不想打一条丑陋的 `wip` 提交，就用 `git stash` 把当前改动压入暂存栈：

```bash
# 1. 带备注暂存（强烈推荐加 -m，否则过两天根本不记得 stash@{2} 是啥！）
git stash push -m "wip: half-finished parser"

# 2. 同时暂存【未跟踪的新文件 (Untracked)】（默认 stash 不包含新建但未 add 的文件！）
git stash push -u -m "wip: new header files"

# 3. 交互式部分暂存（只把某几块改动藏起来，其余留在工作区继续提交）
git stash push -p -m "wip: debug logs only"

# 4. 只暂存指定文件
git stash push -m "wip: only config" -- config.json

# 5. 查看暂存栈列表 & 查看某条 stash 里的具体代码 diff
git stash list
git stash show -p stash@{0}

# 6. 恢复暂存：
git stash apply stash@{0}   # 恢复但保留栈内记录（更安全，防冲突时丢失）
git stash pop   stash@{0}   # 恢复并删除栈内记录（若发生冲突不会自动删除）

# 7. 把一条 stash 直接变成一个新分支（遇到直接 pop 冲突一团糟时的神器！）
git stash branch feat/from-stash stash@{0}

# 8. 清理单条或全部 stash
git stash drop stash@{1}
git stash clear
```

---

## 五、终极救命稻草：`git reflog` 与 `git fsck` 数据救援

> [!tip] 黄金定心丸
> 在 Git 里，**只要你的代码曾经被 `git commit` 过**（哪怕后来执行了 `git reset --hard`、`git branch -D`、或把 `git rebase` 搞炸了），默认 **90 天内**（悬空对象默认 **30 天**）都不会真正从 `.git/objects/` 物理消失！

### 场景 1：误执行 `git reset --hard` 或把 `rebase` 搞砸了

```bash
# 1. 查看 HEAD 的历史移动轨迹（reflog 是纯本地日志，记录每一次 commit / switch / reset / rebase）
git reflog -n 20
# 示例输出：
# 8a1b2c3 HEAD@{0}: reset: moving to HEAD~3
# f4e5d6a HEAD@{1}: commit: feat: finish critical algorithm   <-- 你丢掉的提交在这里！
# 1234567 HEAD@{2}: commit: feat: add unit tests

# 2. 瞬间时空倒流回操作前的提交！
git reset --hard f4e5d6a
# 或更稳妥：先在 f4e5d6a 上新建一个救援分支检查确认
git switch -c rescue/before-reset f4e5d6a
```

### 场景 2：误删了尚未合并的本地分支（`git branch -D feat/important`）

```bash
# 1. 在 reflog 中找到该分支最后一次的提交哈希（删除命令输出里通常也会直接打印出那个哈希）
git reflog | grep "feat/important"

# 2. 用该哈希重建分支，一切毫发无损！
git switch -c feat/important <last-commit-hash>
```

### 场景 3：极端救援——连 `git commit` 都没做，只执行过 `git add` 就被 `reset --hard` 清掉了！

因为 `git add` 已经把文件内容压缩成 `blob` 对象写进了 `.git/objects/`，可以用 `git fsck` 把悬空 Blob 捞出来：

```bash
# 扫描所有无引用指向的悬空对象（写入 .git/lost-found/）
git fsck --lost-found

# 列出最近生成的悬空 blob 并查看内容
find .git/lost-found/other -type f -exec ls -lt {} + | head -n 10
cat .git/lost-found/other/<blob-hash>
```

---

## 六、`git bisect`：二分查找 10 秒定位引入 Bug 的元凶提交

假设 `v2.0` 还是正常的，今天 `HEAD` 突然出现了一个诡异 Bug，中间隔了 **500 个提交**。人工一个个排查要一整天，而用 `git bisect` 二分查找最多只需要 $\lceil \log_2 500 \rceil = \mathbf{9}$ 次测试！

### 1. 手动交互式二分
```bash
git bisect start
git bisect bad HEAD          # 标记当前版本有 Bug
git bisect good v2.0         # 标记 v2.0 正常

# Git 自动切到中间提交，你编译测试后告诉它结果：
git bisect good   # 如果这个版本正常
git bisect bad    # 如果这个版本已经出 Bug

# 重复约 9 次后，Git 直接输出罪魁祸首 Commit！
# 排查结束后务必退出二分模式，回到原分支：
git bisect reset
```

### 2. 全自动脚本二分（最震撼的效率神技！）
如果你能写一个测试命令或脚本（正常退出码 `0`，复现 Bug 退出码非 `0`，无法编译退出码 `125` 跳过）：

```bash
git bisect start HEAD v2.0
git bisect run ./scripts/repro_bug.sh
# 去倒杯咖啡，回来 Git 已经自动跑完并精准标出引入 Bug 的唯一提交！
git bisect reset
```

---

## 七、灾难修复：误把密码、私钥或 500 MB 大文件推到了 Git 历史怎么办？

仅仅在最新提交里 `git rm secret.key` 是**完全没用的**，任何人翻一下历史记录依然能直接看到明文密码，仓库体积也不会变小！

1. **首要铁律（若泄露密钥/Token）**：**立刻作废并轮换密钥！** 只要推送到公网仓库，哪怕 10 秒后清理，也必须假设已被自动化爬虫抓走。
2. **使用官方推荐工具 `git filter-repo` 重写历史**（取代过时且极慢的 `git filter-branch`）：

```bash
# 安装：brew install git-filter-repo 或 pip install git-filter-repo

# 1. 从全部历史提交中彻底抹除某个文件或目录
git filter-repo --path config/secrets.env --invert-paths

# 2. 彻底清除历史上所有超过 50 MB 的大文件
git filter-repo --strip-blobs-bigger-than 50M

# 3. 检查历史确认已清除后，重新绑定 remote 并安全强推（见本仓库 REPO_SYNC_GUIDELINES.md）
git push --force-with-lease origin --all
git push --force-with-lease origin --tags
```
> [!warning] 通知全员同步
> 历史重写后所有 Commit Hash 全部变化，**必须通知所有协作者**重新克隆或执行 `git fetch origin && git reset --hard origin/main`，否则有人把旧历史再 `merge` 推上来，刚清掉的大文件/密钥会立刻死灰复燃！

---

## 八、本篇小结

- 本地反悔优先用 `restore` / `reset --soft` / `commit --amend`；公共分支回滚一律用 `revert`（合并提交加 `-m 1`）；
- 养成 `stash push -u -m "..."` 的习惯，遇到失误第一时间看 `git reflog`，不要慌乱继续敲破坏性命令；
- 善用 `git bisect run` 自动化定位回归 Bug，用 `git filter-repo` 治理历史误提交。

最后一篇，我们将视角抬升到团队与工程治理层面：**四大主流团队分支模型对比选型、PR 合并治理、SemVer Tag 与 GPG/SSH 签名、`.gitattributes` 与 Git LFS** → [[05-team-branching-models-and-releases|05-团队协作分支模型与发布治理]]
