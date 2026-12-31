---
title: 00 - Hesphoros 知识库总导航 (Home MOC)
aliases:
  - Home MOC
  - 知识库首页
  - 知识库总导航
domain: meta
topic: home
order: 0
status: completed
tags:
  - meta/moc
  - meta/home
  - obsidian
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[99-meta/00-moc]]"
  - "[[roadmap-todo]]"
  - "[[style-guide]]"
  - "[[migration-plan]]"
  - "[[01-cs-fundamentals/binary-diff/00-moc]]"
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[01-cs-fundamentals/design-patterns/00-moc]]"
  - "[[01-cs-fundamentals/exam-408/00-moc]]"
  - "[[02-languages/cpp/00-moc]]"
  - "[[03-systems-and-os/os-build-system/00-moc]]"
  - "[[03-systems-and-os/windows-internals/00-moc]]"
  - "[[04-networking-and-security/api-research/00-moc]]"
  - "[[04-networking-and-security/brpc/00-moc]]"
  - "[[04-networking-and-security/muduo/00-moc]]"
  - "[[04-networking-and-security/token-auth/00-moc]]"
  - "[[05-architecture-and-plugins/clap-plugin-abi/00-moc]]"
  - "[[06-workflow-and-tools/git/00-moc]]"
  - "[[06-workflow-and-tools/github-projects/00-moc]]"
---

# 00 - Hesphoros 知识库总导航 (Home MOC)

> [!abstract] 知识库总览
> 本页是 `hesphoros.github.io/blog` Obsidian 知识库的顶层地图（Home Map of Content）。全库遵循 [[style-guide|纯英文 kebab-case 规范]] 按领域分层组织，通过标准 YAML Frontmatter 与 Dataview 动态查询持续沉淀计算机基础、编程语言、操作系统、网络与安全、架构与插件、工程效率六大核心技术栈。

元规范入口：[[99-meta/00-moc|Meta MOC]] | 演进 TODO：[[roadmap-todo|Roadmap & TODO]] | 架构规范：[[style-guide|Style Guide]] | 重构进度：[[migration-plan|Migration Plan]]

---

## 一、知识领域总览图谱

```mermaid
flowchart TD
    HOME["00-home-moc<br/>Hesphoros 知识库总控台"]

    D01["01-cs-fundamentals<br/>计算机核心基础"]
    D02["02-languages<br/>编程语言与库生态"]
    D03["03-systems-and-os<br/>操作系统与底层构建"]
    D04["04-networking-and-security<br/>网络协议、API 与安全"]
    D05["05-architecture-and-plugins<br/>系统架构与插件 ABI"]
    D06["06-workflow-and-tools<br/>研发工作流与工具链"]
    D07["07-study-and-exams<br/>非技术学习与考试专项"]
    D99["99-meta<br/>规范、迁移计划与模板"]

    HOME --> D01 & D02 & D03 & D04 & D05 & D06 & D07 & D99
```

---

## 二、核心领域与专题导航（全库已按纯英文 `kebab-case` 归位）

| 领域 (`domain`) | 专题 (`topic`) | 入口 / 代表笔记 | 核心主题 |
| :--- | :--- | :--- | :--- |
| `01-cs-fundamentals` | `binary-diff` | [[01-cs-fundamentals/binary-diff/00-moc\|二进制差分更新知识体系MOC]] | 滚动哈希、后缀数组、bsdiff/xdelta3/HDiffPatch/Zstd、Courgette/Zucchini 与 HesDelta C++23 实战 |
| `01-cs-fundamentals` | `character-encoding` | [[01-cs-fundamentals/character-encoding/00-moc\|字符编码知识体系MOC]] | ASCII / GBK / GB18030 / Unicode / UTF-8/16、C++ 执行字符集与 `iconv` RAII 封装 |
| `01-cs-fundamentals` | `algorithm` / `design-patterns` / `exam-408` | [[00-input-and-output\|算法]] · [[01-cs-fundamentals/design-patterns/00-moc\|设计模式MOC]] · [[01-cs-fundamentals/exam-408/00-moc\|408考研MOC]] | 前缀和差分、GoF 设计模式与 408 四科三阶段系统笔记 |
| `02-languages` | `cpp` / `cpp-libraries` / `go` / `python` / `rust` | [[02-languages/cpp/00-moc\|C++知识体系MOC]] · [[02-languages/rust/guide\|Rust]] · [[02-languages/go/guide\|Go]] · [[02-languages/python/guide\|Python]] | C++ 核心语法、内存分配器、原子序、反射（PFR/RTTR/C++26）、三方库与多语言指南 |
| `03-systems-and-os` | `os-build-system` / `windows-internals` / `cmake-and-build` | [[03-systems-and-os/os-build-system/00-moc\|自制OS知识体系MOC]] · [[03-systems-and-os/windows-internals/00-moc\|Windows底层MOC]] · [[fetch-content\|CMake]] | 自制 x86 OS 引导与驱动、NTFS/MFT、Windows 驱动签名、srv03rtm 编译与 CMake/开源构建 |
| `04-networking-and-security` | `api-research` | [[04-networking-and-security/api-research/00-moc\|HesAPIResearch总览MOC]] | API 协议研究总览与 [[04-networking-and-security/api-research/01-http-fundamentals/00-moc\|HTTP 基础学习路线（RFC 9110）]] |
| `04-networking-and-security` | `token-auth` / `ssl-tls` / `hmac` | [[04-networking-and-security/token-auth/00-moc\|Token知识体系MOC]] · [[ssl-tls-overview\|SSL/TLS]] · [[hmac-overview\|HMAC]] | JWT/JOSE/PASETO、Refresh Rotation、OAuth 2.0/OIDC/SSO、TLS 1.3、HMAC 与安全攻防 |
| `04-networking-and-security` | `muduo` / `brpc` / `heartbeat-mechanism` / `high-perf-upload` | [[04-networking-and-security/muduo/00-moc\|Muduo学习笔记MOC]] · [[04-networking-and-security/brpc/00-moc\|bRPC与Socket MOC]] · [[04-networking-and-security/high-perf-upload/00-moc\|高性能上传]] | 高并发 C++ 网络库、多线程对象生命周期、RPC、零开销心跳与分片上传 |
| `05-architecture-and-plugins` | `clap-plugin-abi` / `engineering-structure` / `lusp-series` | [[05-architecture-and-plugins/clap-plugin-abi/00-moc\|CLAP知识体系MOC]] · [[reducing-cpp-compile-time\|编译加速]] · [[lusp-kernel-core\|Lusp系列]] | 纯 C99 稳定插件 ABI、微内核扩展、复音调制、通用插件法则与自研框架 |
| `06-workflow-and-tools` | `git` / `github-projects` / `doxygen` / `typora` / `windows-tweaks` | [[06-workflow-and-tools/git/00-moc\|Git知识体系MOC]] · [[06-workflow-and-tools/github-projects/00-moc\|GitHub Projects知识体系MOC]] · [[doxygen-guide\|Doxygen]] | Git 四区 DAG、分支/冲突/救援、GitHub Projects V2 自动化与研发工具链 |
| `07-study-and-exams` | `cet-4` | [[cet4-plan\|CET-4备考总计划]] · [[vocabulary-list\|核心词汇]] | 英语四六级备考计划、真题词库与写作翻译训练 |
| `99-meta` | `meta` | [[99-meta/00-moc\|Meta MOC]] | 纯英文 `kebab-case` 规范总则、55 项迁移映射表与 Obsidian 模板 |

---

## 三、Dataview 动态看板（在 Obsidian 内自动渲染）

### 1. 各领域专题 MOC 汇总
```dataview
TABLE WITHOUT ID
  domain AS "领域",
  topic AS "专题",
  link(file.link, title) AS "专题入口",
  status AS "状态",
  updated AS "更新日期"
FROM ""
WHERE file.name = "00-moc"
SORT domain ASC, topic ASC
```

### 2. 最近更新的 15 篇文档
```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  domain AS "领域",
  topic AS "专题",
  status AS "状态",
  updated AS "更新日期"
FROM ""
WHERE status != null AND !contains(file.path, "99-meta/templates")
SORT updated DESC, file.mtime DESC
LIMIT 15
```

### 3. 待完善草稿与种子笔记（`draft` / `seed`）
```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  domain AS "领域",
  status AS "状态",
  updated AS "最后编辑"
FROM ""
WHERE status = "draft" OR status = "seed"
SORT updated DESC
```
