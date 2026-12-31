---
title: Git 自定义提交时间与补改历史提交时间
aliases:
  - Git - Set commit time
aliases:
  - Git设置提交时间
  - GIT_AUTHOR_DATE 与 GIT_COMMITTER_DATE
tags:
  - git
  - commit
  - tips
domain: workflow-and-tools
topic: git
status: completed
related:
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[04-undo-recovery-reflog-and-bisect]]"
created: 2026-11-12
updated: 2026-12-31
---

# Git 自定义提交时间与补改历史提交时间

> [!abstract] 核心概要
> 演示如何在 PowerShell 与 Bash/Zsh 下通过 `GIT_AUTHOR_DATE` 与 `GIT_COMMITTER_DATE` 环境变量自定义提交时间戳，以及对已推送提交使用 `--amend` + `--force-with-lease` 修正时间。

所属模块：[[06-workflow-and-tools/git/00-moc|Git知识体系MOC]] | 历史修改与安全强推：[[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]

---

```powershell
powershell
Add-Content test.txt "提交于 2026-07-23"
git add test.txt

$env:GIT_AUTHOR_DATE="2026-10-18T12:00:00+08:00"
$env:GIT_COMMITTER_DATE="2026-10-18T12:00:00+08:00"

git commit -m "Update test.txt"

Remove-Item Env:GIT_AUTHOR_DATE
Remove-Item Env:GIT_COMMITTER_DATE

git push origin main

```

```bash
echo "提交于 2026-07-23" >> test.txt
git add test.txt
GIT_AUTHOR_DATE="2026-07-27T12:00:00" 
GIT_COMMITTER_DATE="2026-07-27T12:00:00" 
git commit -m "你的提交信息"
git push origin main
```

## 如果提交已经存在于 GitHub

如果你是想修改已经提交并推送到 GitHub 的那次提交时间，上面的命令不够，需要修改已有提交：

```bash
$env:GIT_AUTHOR_DATE="2026-10-18T12:00:00+08:00"
$env:GIT_COMMITTER_DATE="2026-10-18T12:00:00+08:00"

git commit --amend --no-edit --date="2026-10-18T12:00:00+08:00"

Remove-Item Env:GIT_AUTHOR_DATE
Remove-Item Env:GIT_COMMITTER_DATE

git push --force-with-lease origin main
```

注意： `--amend` 会改变提交哈希，强制推送可能影响其他协作者。如果只是新建一次提交，使用第一种方式即可。GitHub 显示的提交时间也可能受时区影响。
