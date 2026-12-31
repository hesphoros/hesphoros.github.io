---
title: Vault Refactoring & Migration Plan (Issue #4)
aliases:
  - 知识库重构迁移方案
  - Issue 4 迁移映射表
  - 目录重构计划
domain: meta
topic: meta
order: 2
status: completed
tags:
  - meta/migration
  - meta/standards
  - refactoring
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-moc]]"
  - "[[style-guide]]"
---

# Vault Refactoring & Migration Plan (Issue #4)

> [!abstract] 迁移目标
> 本计划对应 [hesphoros.github.io#4](https://github.com/hesphoros/hesphoros.github.io/issues/4)，详细列出当前 `blog/` 下全部 **55 个顶层目录/文件** 到纯英文 `kebab-case` 领域目录树的映射关系，并规定**不断链、保留 Git 历史、分阶段可回滚**的工程迁移步骤。

所属模块：[[00-moc]] | 规范总则：[[style-guide]]

---

## 一、全量旧路径 → 新路径映射总表（55 项完整覆盖）

### 1. `01-cs-fundamentals/`（计算机基础）
| 现路径（`blog/` 下） | 目标新路径（纯英文 `kebab-case`） | 迁移备注 |
| :--- | :--- | :--- |
| `Algorithm/` | `01-cs-fundamentals/algorithm/` | 规范内部文件名与附件至 `assets/` |
| `About Binary Diff/` | `01-cs-fundamentals/binary-diff/` | 已具完善 Frontmatter，重命名章节为英文 slug + 保留中文 `aliases` |
| `About Character encoding/` | `01-cs-fundamentals/character-encoding/` | 已具完善 Frontmatter，同步重写跨库双链 |
| `About Design Pattern/` | `01-cs-fundamentals/design-patterns/` | 合并各模式笔记为小写连字符并补 `00-moc.md` |
| `408/` | `01-cs-fundamentals/exam-408/` | 整理海量非 md 附件至对应子目录 `assets/` |

### 2. `02-languages/`（编程语言与生态）
| 现路径（`blog/` 下） | 目标新路径（纯英文 `kebab-case`） | 迁移备注 |
| :--- | :--- | :--- |
| `About c-cpp/` | `02-languages/cpp/` | 作为 C/C++ 主基地，内部子目录统一 `kebab-case` |
| `About Allocator/` | `02-languages/cpp/allocator/` | 归并入 C++ 内存管理专题 |
| `About atomic/` | `02-languages/cpp/atomic/` | 归并入 C++ 并发内存模型专题 |
| `About Branch predictive/` | `02-languages/cpp/branch-prediction/` | 修正拼写并归并入 C++ 底层优化 |
| `About Calling Convention/` | `02-languages/cpp/calling-convention.md` | 单篇归并（同步更新 `clap-plugin-abi` 反向链接） |
| `About Lazy Importer/` | `02-languages/cpp/lazy-importer/` | 归并入 C++ 底层编译/链接技巧 |
| `About MD MDd MDL/` | `02-languages/cpp/msvc-crt-linkage.md` | 语义化命名，归并入 C++ 工具链专题 |
| `About RAII/` | `02-languages/cpp/raii.md` | 单篇归并 |
| `About __attribute__/` | `02-languages/cpp/gcc-attributes.md` | 消除双下划线并归并 |
| `About __builtin_.md/` | `02-languages/cpp/compiler-builtins.md` | **修复目录名错带 `.md` 的历史遗留问题** |
| `About encapsulation techniques/` | `02-languages/cpp/encapsulation-techniques.md` | 归并入 C++ 设计与封装 |
| `About OpenCV + dlib/` | `02-languages/cpp-libraries/opencv-dlib/` | 消除 `+` 与空格，附件保留于 `assets/` |
| `About Tabulate Lib/` | `02-languages/cpp-libraries/tabulate/` | 归并入 C++ 第三方库 |
| `About magic enum/` | `02-languages/cpp-libraries/magic-enum/` | 归并入 C++ 第三方库 |
| `About spdlog/` | `02-languages/cpp-libraries/spdlog/` | 归并入 C++ 第三方库 |
| `About Go/` | `02-languages/go/` | 独立语言目录 |
| `About Python/` | `02-languages/python/` | 独立语言目录 |
| `About Rust/` | `02-languages/rust/` | 独立语言目录 |

### 3. `03-systems-and-os/`（操作系统、编译构建与底层）
| 现路径（`blog/` 下） | 目标新路径（纯英文 `kebab-case`） | 迁移备注 |
| :--- | :--- | :--- |
| `About Build System/` | `03-systems-and-os/os-build-system/` | 实为 OS 内核引导/GDT/中断专题，语义更准确 |
| `About CMake/` | `03-systems-and-os/cmake-and-build/cmake/` | 归并入构建专题 |
| `Build-opensource-project/` | `03-systems-and-os/cmake-and-build/opensource-builds/` | 与 CMake 构建体系合并 |
| `About windows/` | `03-systems-and-os/windows-internals/overview/` | Windows 底层合集 |
| `About Windows Driver Development/` | `03-systems-and-os/windows-internals/driver-development/` | 驱动开发专题 |
| `About NFTS/` | `03-systems-and-os/windows-internals/ntfs/` | **修正拼写错误 `NFTS` → `ntfs`** |
| `srv03rtm on win11/` | `03-systems-and-os/windows-internals/srv03rtm-on-win11/` | 消除空格并归并 |
| `About flipperzero dev/` | `03-systems-and-os/hardware-and-embedded/flipperzero-dev/` | 嵌入式/硬件开发专题 |

### 4. `04-networking-and-security/`（网络协议、API 与安全）
| 现路径（`blog/` 下） | 目标新路径（纯英文 `kebab-case`） | 迁移备注 |
| :--- | :--- | :--- |
| `AboutAPIEngine/` | `04-networking-and-security/api-research/` | 去除冗余包装层，内部模块转为 `kebab-case` |
| `About token/` | `04-networking-and-security/token-auth/` | 已具完善体系，平滑切换英文 slug + 保留中文别名 |
| `About SSL TSL/` | `04-networking-and-security/ssl-tls/` | **修正拼写错误 `TSL` → `tls`** |
| `About HMAC/` | `04-networking-and-security/hmac/` | 与 `token-auth`、`ssl-tls` 同级相邻 |
| `About muduo/` | `04-networking-and-security/muduo/` | C++ 网络库精读 |
| `About brpc/` | `04-networking-and-security/brpc/` | RPC 框架专题 |
| `About HeartBeat Mechanism/` | `04-networking-and-security/heartbeat-mechanism/` | 网络保活机制 |
| `About High Performance Upload/` | `04-networking-and-security/high-perf-upload/` | 高性能分片上传架构 |

### 5. `05-architecture-and-plugins/`（系统架构与插件系统）
| 现路径（`blog/` 下） | 目标新路径（纯英文 `kebab-case`） | 迁移备注 |
| :--- | :--- | :--- |
| `About CLAP/` | `05-architecture-and-plugins/clap-plugin-abi/` | 已具完善体系，平滑切换英文 slug |
| `About Engineering structure plan/` | `05-architecture-and-plugins/engineering-structure/` | 工程目录规划沉淀 |
| `About LuspKernelCore/` | `05-architecture-and-plugins/lusp-series/kernel-core/` | 归拢自研 Lusp 系列 |
| `About LuspNet/` | `05-architecture-and-plugins/lusp-series/lusp-net/` | 归拢自研 Lusp 系列 |
| `About LNCF/` | `05-architecture-and-plugins/lusp-series/lncf/` | 归拢自研框架系列 |

### 6. `06-workflow-and-tools/`（工程工具与协作流）
| 现路径（`blog/` 下） | 目标新路径（纯英文 `kebab-case`） | 迁移备注 |
| :--- | :--- | :--- |
| `About Git Usage/` | `06-workflow-and-tools/git/` | 已具完善体系，平滑切换英文 slug |
| `About GitHub Projects/` | `06-workflow-and-tools/github-projects/` | 已具完善体系，平滑切换英文 slug |
| `AboutSkills/` | `06-workflow-and-tools/agent-skills/` | Agent 技能沉淀目录 |
| `About Doxygen/` | `06-workflow-and-tools/doxygen/` | 文档生成工具 |
| `About Typora/` | `06-workflow-and-tools/typora/` | 编辑器配置 |
| `About beautifying windows/` | `06-workflow-and-tools/windows-tweaks/` | 桌面环境美化 |

### 7. `07-study-and-exams/` 与 `99-meta/` 及游离文件清理
| 现路径（`blog/` 下） | 目标新路径（纯英文 `kebab-case`） | 迁移备注 |
| :--- | :--- | :--- |
| `About CET-4/` | `07-study-and-exams/cet-4/` | 英语四级备考专题 |
| `About This Blog/` | `99-meta/about-this-blog.md` | 归入元信息目录 |
| `Hi there.md` | `00-home-moc.md`（合并吸收）或 `99-meta/welcome.md` | 消除根目录游离杂文件 |
| `Pasted image 20260106183858.png` | 核查引用后移入对应模块 `assets/`（无引用则删除） | 消除根目录裸图 |
| `picture/` | 按引用关系拆分移入各所属专题 `assets/` | 消除全局混杂图床目录 |

---

## 二、四阶段安全迁移执行路线（零断链原则）

> [!danger] 严禁直接裸跑 `mv`！
> 迁移必须遵守三条铁律：
> 1. 始终使用 **`git mv`** 保留完整提交历史；
> 2. 每次改名同步重写全库指向旧文件名的 **`[[wikilink]]`**、章节锚点与图片相对路径；
> 3. 每完成一个 Phase 必须跑通校验脚本确认 **0 断链、0 歧义、0 空格路径**后再独立提交 Commit。

### Phase 1：规范定稿与工具先行（✅ 已完成）
- [x] 落地 `blog/99-meta/style-guide.md` 与 `blog/99-meta/migration-plan.md`
- [x] 落地 `blog/99-meta/templates/note-template.md` 与 `moc-template.md`
- [x] 新增校验脚本 `scripts/lint_vault.py`（检查路径 `kebab-case`、Frontmatter、断链与孤立附件）
- [x] 升级仓库根目录 `generate.py`（正确跳过 YAML Frontmatter 提取 `title` 与正文摘要）

### Phase 2：建立顶层骨架并迁移 7 个高质量成熟模块（✅ 已完成）
- [x] 创建 `blog/00-home-moc.md`（集成 Dataview 动态聚合）与 `blog/00-inbox/`
- [x] 迁移并英文 `kebab-case` 化近期重构完成的 7 个规范模块：`token-auth`、`clap-plugin-abi`、`git`、`github-projects`、`binary-diff`、`character-encoding`、`api-research`
- [x] 跑通 `lint_vault.py --only-migrated` 校验新模块双向链接 100% 绿灯（71 篇文档 0 errors）

### Phase 3：按领域分批收编历史目录（✅ 已完成）
- [x] **Batch A（`04-networking-and-security`）**：收编 `ssl-tls`、`hmac`、`muduo`、`brpc`、`heartbeat-mechanism`、`high-perf-upload`（28 篇 MD + 19 个代码/图表文件）
- [x] **Batch B（`02-languages`）**：将 10+ 零散 C++ 顶层目录与库目录收编至 `cpp/` 与 `cpp-libraries/`，同步收编 `go`/`python`/`rust`（82 篇 MD + 23 个附件）
- [x] **Batch C（`03-systems-and-os` & `05-architecture-and-plugins`）**：收编 OS、Windows（修复 `ntfs` 拼写）、CMake、FlipperZero 与 Lusp 系列（52 篇 MD + 12 个附件）
- [x] **Batch D（`01-cs-fundamentals`、`06-workflow-and-tools`、`07-study-and-exams` & 游离资源清理）**：收编剩余目录、拆分 `picture/` 至各所属专题 `assets/`、第三方 CET-4 数据集收拢至 `vendor/`，彻底清空根目录游离文件（36 篇 MD + 504 个附件）

### Phase 4：存量元数据补齐与 CI 长期守门（✅ 已完成）
- [x] 批量为存量旧笔记注入基础 Frontmatter（标记 `status: seed`，已随 Phase 3 同步完成，全库 `lint_vault.py --no-orphans` 达成 **0 errors, 0 warnings**）
- [x] 在 `.github/workflows/lint-vault.yml` 接入 `lint_vault.py` 与 `generate.py --dry-run`，对后续 PR / Push 自动拦截非法命名与死链
- [x] 提交推送并关闭 Issue #4 🎉

---

## 三、关联文档

- **返回总览**：[[00-moc]]
- **核心规范总则**：[[style-guide]]
