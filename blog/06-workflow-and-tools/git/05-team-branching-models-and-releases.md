---
title: 05 - 团队协作分支模型与发布治理：Git Flow、GitHub Flow、Trunk-Based 与 Tag 签名
aliases:
  - 05-团队协作分支模型与发布治理：Git Flow、GitHub Flow、Trunk-Based与Tag签名
aliases:
  - Git团队分支模型对比
  - Git Flow与GitHub Flow与Trunk-Based
  - Git Tag与签名与LFS治理
tags:
  - git
  - git-flow
  - github-flow
  - trunk-based
  - semver
  - git-lfs
  - gpg
domain: workflow-and-tools
topic: git
order: 5
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[02-branch-management-and-worktree]]"
  - "[[03-sync-merge-rebase-and-conflicts]]"
  - "[[large-project-collaborative-workflow]]"
  - "[[large-project-workflow-recommendations]]"
  - "[[conventional-commits-guide]]"
  - "[[commitizen-tutorial]]"
  - "[[git-submodule-guide]]"
created: 2026-12-30
updated: 2026-12-31
---

# 05 - 团队协作分支模型与发布治理：Git Flow、GitHub Flow、Trunk-Based 与 Tag 签名

> [!abstract] 核心概要
> 个人写代码怎么舒服怎么来，但 5 人、50 人乃至 500 人协作时，**分支模型与仓库治理**直接决定了研发交付速度与线上稳定性。本文深度对比工业界四大主流分支模型（**Git Flow / GitHub Flow / GitLab Flow / Trunk-Based Development**），梳理 PR 合并规范、**语义化版本 Tag 与 GPG/SSH 签名防伪**、跨平台 **`.gitattributes` 行尾治理**以及 **Git LFS 大文件管理**。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 上一篇：[[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]

---

## 一、四大主流分支工作流深度对比与选型

### 1. Git Flow（传统大版本发布流）

由 Vincent Driessen 于 2010 年提出，维护两条永久分支（`main` 生产、`develop` 开发集成）与三类临时分支（`feature/*`、`release/*`、`hotfix/*`）：

```mermaid
flowchart LR
    M1["main (v1.0)"] --> M2["main (v1.0.1)<br/>hotfix合入"]
    M2 --> M3["main (v1.1.0)<br/>release合入"]

    M1 --> D1["develop"]
    D1 --> F1["feature/pay"] --> D2["develop"]
    M1 --> H1["hotfix/crash"] --> M2
    H1 --> D2
    D2 --> R1["release/1.1.0"] --> M3
    R1 --> D3["develop"]
```
- **优点**：角色清晰、天然适配**客户端 App / 桌面软件 / 嵌入式固件 / 开源 SDK** 这类需要**同时维护多版本发布周期与长时间封板测试**的项目。
- **缺点**：分支层级重，持续交付（一天发布 10 次的 Web/SaaS）下同步成本极高（原作者已在 2020 年亲自补充说明：Web 持续部署团队不应盲目套用 Git Flow）。

### 2. GitHub Flow（轻量持续交付流）

只有一条永久主干 `main`（始终可部署）：
1. 从 `main` 切出短生命周期特性分支 `feat/xxx`；
2. 尽早提 Draft/正式 PR，跑 CI + Code Review；
3. 评审通过并合入 `main` 后立即自动部署上线并删除特性分支。
- **优点**：极其简洁、学习成本近乎为零，最适合 **Web 服务、微服务、个人与中小团队敏捷项目**。
- **缺点**：如果存在多个环境（Staging / Pre-prod / Production）或多个历史客户端版本需要同时维护，单纯一条 `main` 会显得捉襟见肘。

### 3. GitLab Flow（带环境/发布分支的折中流）

在 GitHub Flow 基础上，按需引入**上游优先（Upstream First）**的环境分支或发布分支：
- **环境分支模式**：`main` → `pre-production` → `production`（单向推进，修 Bug 必须先合入 `main` 再向下游合并/拣选）；
- **发布分支模式**：每次发版从 `main` 切出 `2-4-stable`、`2-5-stable`，线上修复先合 `main` 再 `git cherry-pick -x` 到对应稳定分支。

### 4. Trunk-Based Development（主干开发，Google / Meta / 现代高频 CI 标配）

所有开发者都围绕唯一主干 `main`（Trunk）高频小步集成：
- 特性分支存活时间**严格不超过 1–2 天**（甚至直接小 PR 合并进 `main`），彻底消灭持续两周后合代码时的“地狱级合并冲突（Merge Hell）”；
- 未完成的大功能通过 **Feature Flag（特性开关）** 在运行期隐藏，代码依然每日合入主干接受全量 CI 回归测试！

### 四大分支模型选型矩阵

| 维度 | Git Flow | GitHub Flow | GitLab Flow | Trunk-Based (TBD) |
| :--- | :---: | :---: | :---: | :---: |
| **分支复杂度** | 高（5 类分支） | 极低（仅 `main` + 特性） | 中 | 极低（短分支 + Feature Flag） |
| **多版本并行维护** | ✅ 极强 | ❌ 弱 | ✅ 强（`*-stable`） | ⚠️ 需按需从主干切 `release/*` |
| **持续部署（每日多发）** | ❌ 笨重 | ✅ 极佳 | ✅ 良好 | ✅ **天花板级** |
| **对自动化 CI 的依赖** | 中 | 高 | 高 | **极高**（必须有完备单测与特性开关） |
| **典型适配业务** | 桌面软件、手游、SDK、硬件固件 | SaaS、中小型 Web、开源库 | 多环境企业后台、中大型版本软件 | 成熟互联网高频迭代团队、Monorepo |

---

## 二、PR / MR 合并策略该怎么选？

GitHub / GitLab 在合入 PR 时提供三个按钮，团队务必统一规范（不要混用导致历史混乱）：

| PR 合并按钮 | 底层等价操作 | 历史效果 | 适用团队风格 |
| :--- | :--- | :--- | :--- |
| **Create a merge commit** | `git merge --no-ff` | 保留特性分支内每一条 commit 与外层 Merge 节点 | 要求内部每个 commit 都精心整理过且需保留完整研发脉络 |
| **Squash and merge** | `git merge --squash` | 每个 PR 严格对应 `main` 上**唯一一条规范提交**（如 `feat(delta): xxx (#42)`） | **绝大多数业务团队首选！** 允许开发过程随手提交 `wip`，合入主干自动干净且极易一键回滚 |
| **Rebase and merge** | `git rebase` + FF | 无合并节点，原样线性铺开 PR 内全部 commit | 强工程洁癖团队（要求 PR 内每条 commit 均可独立编译通过测试） |

---

## 三、版本发布基石：Tag 标签管理与 SemVer

分支是**会移动的指针**，而 **Tag（标签）是焊死在某个历史 Commit 上的发布里程碑**。

### 1. 附注标签（Annotated Tag）vs 轻量标签（Lightweight Tag）

> [!important] 正式发布版本务必使用附注标签（`-a`）！
> - **轻量标签**（`git tag v1.0.0`）：只是个指针别名，无作者、无时间、无说明；
> - **附注标签**（`git tag -a v1.0.0 -m "..."`）：是独立的 Git Tag 对象，包含打标人、时间戳、Release Notes，支持 GPG/SSH 签名，且能被 `git describe` 正确识别。

```bash
# 1. 创建符合语义化版本 (SemVer: MAJOR.MINOR.PATCH) 的附注标签
git tag -a v1.2.0 -m "Release v1.2.0: add zstd streaming directory patch"

# 2. 给历史某个特定提交补打标签
git tag -a v1.1.9 <commit-hash> -m "Backfill tag for v1.1.9"

# 3. 推送标签到远端（注意：默认 git push 不会推送标签！）
git push origin v1.2.0           # 推荐：精准推送指定标签
git push origin --follow-tags    # 推送分支时顺带推送指向本次历史上的附注标签

# 4. 查看、检索与删除标签
git tag -l "v1.2.*"
git show v1.2.0
git tag -d v1.2.0                # 删除本地标签
git push origin --delete v1.2.0  # 删除远端标签（已对外发布的正式版本切勿删改！）
```

---

## 四、供应链安全：给 Commit 和 Tag 加上 SSH / GPG 数字签名

Git 的 `user.name` 和 `user.email` 只是纯文本配置，任何人都可以冒充项目维护者提交代码！开启数字签名后，GitHub/GitLab 会在每条提交旁显示绿色的 **`Verified`** 徽章。

相比配置繁琐的传统 GPG，**Git 2.34+ 原生支持使用现成的 SSH 密钥（Ed25519）签名**，3 行命令即可搞定：

```bash
# 1. 告诉 Git 使用 SSH 方式签名
git config --global gpg.format ssh

# 2. 指定你的 Ed25519 公钥路径（同时在 GitHub Settings -> SSH keys 中作为 "Signing Key" 添加！）
git config --global user.signingkey ~/.ssh/id_ed25519.pub

# 3. 开启默认自动签名所有提交与标签
git config --global commit.gpgsign true
git config --global tag.gpgsign true

# 4. 验证历史签名状态
git log --show-signature -n 3
```

---

## 五、跨平台协作与大文件治理：`.gitattributes` 与 Git LFS

### 1. 终结 Windows (CRLF) vs macOS/Linux (LF) 换行符战争

仅靠每个人的全局 `core.autocrlf` 极容易出现团队配置不一致，导致改一行代码结果 `git diff` 报全文件变更！**正确做法是在仓库根目录提交受版本控制的 `.gitattributes`**：

```gitattributes
# 默认所有文本文件自动检测，并在仓库内部统一以 LF 存储
* text=auto eol=lf

# Windows 专属脚本强制检出为 CRLF
*.bat text eol=crlf
*.cmd text eol=crlf
*.ps1 text eol=crlf

# Shell 脚本强制 LF（防止 Linux/Docker 下报 \r 语法错误！）
*.sh  text eol=lf

# 明确声明二进制文件，禁止 Git 尝试做行尾转换或文本 diff
*.png  binary
*.jpg  binary
*.pdf  binary
*.zip  binary
*.hdiff binary
*.dll  binary
*.so   binary
```

### 2. Git LFS（Large File Storage）大文件治理

Git 对纯文本代码极其高效，但一旦把几百 MB 的 `.psd`、`.mp4`、模型权重、`.dll` 频繁修改并直接提交进 `.git/objects/`，仓库克隆体积会迅速膨胀到数十 GB 且无法瘦身。

**Git LFS 原理**：在 Git 仓库里只存一个不到 150 字节的文本指针文件（记录对象 SHA-256 与大小），真正的二进制大文件存放在独立的 LFS 对象存储中，按需拉取！

```bash
# 1. 初始化 LFS（每台机器一次）
git lfs install

# 2. 声明由 LFS 托管的文件后缀（会自动写入 .gitattributes，务必随代码提交！）
git lfs track "*.psd"
git lfs track "*.bin"
git lfs track "assets/models/**"

# 3. 像普通文件一样正常 add / commit / push，LFS 钩子自动透明接管
git add .gitattributes assets/models/weights.bin
git commit -m "chore(lfs): track model weights via Git LFS"
git push

# 4. 查看当前仓库受 LFS 跟踪的文件列表
git lfs ls-files
```

---

## 六、一套开箱即用的现代工程师 `~/.gitconfig` 推荐配置

把前五篇提到的所有最佳实践浓缩成一份高生产力配置，直接复制执行即可受益终身：

```bash
# 1. 分支与同步安全默认
git config --global init.defaultBranch main
git config --global fetch.prune true                 # fetch 自动清理远端已删分支
git config --global push.autoSetupRemote true        # 首次 push 自动绑定 upstream
git config --global pull.rebase true                 # pull 默认线性变基（或改 pull.ff only）
git config --global rebase.autoStash true            # rebase 时自动暂存并恢复工作区未提交修改！
git config --global rebase.autoSquash true           # 自动识别 fixup!/squash! 提交

# 2. 冲突与可读性增强
git config --global merge.conflictStyle zdiff3       # 冲突时显示共同祖先 base
git config --global rerere.enabled true              # 自动记忆冲突解法
git config --global diff.algorithm histogram         # 比默认 myers 更精准易读的代码 diff 算法
git config --global core.quotepath false             # 正常显示中文文件名，不转义成 \344\270\255

# 3. 高频实用别名（Alias）
git config --global alias.st "status -sb"
git config --global alias.lg "log --oneline --graph --decorate --all -n 25"
git config --global alias.branches "branch -vv --sort=-committerdate"
```

---

## 七、本篇小结

好的 Git 工作流不是为了制造繁琐流程，而是为了**让代码集成可预测、让历史可审计、让事故可秒级回滚**：
- 按发布节奏选择合适的分支模型（持续交付选 GitHub Flow / TBD，多版本客户端选 Git Flow / GitLab Flow）；
- 用受保护主干 + 统一 PR 合并策略 + [[conventional-commits-guide|Conventional Commits]] + SemVer 附注标签 + SSH 签名守住交付质量底线；
- 用 `.gitattributes`、Git LFS 与统一 `.gitconfig` 从源头消灭换行符污染和大文件膨胀。

返回总览地图：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]]
