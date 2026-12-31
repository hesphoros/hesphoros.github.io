---
title: 00 - 二进制差分更新知识体系总览 (MOC)
aliases:
  - 00-二进制差分更新知识体系MOC
aliases:
  - 二进制差分更新MOC
  - Binary Diff MOC
  - Delta Update 知识体系
  - 增量更新总览
tags:
  - binary-diff
  - delta-update
  - ota
  - compression
  - algorithms
  - moc
domain: cs-fundamentals
topic: binary-diff
order: 0
status: completed
related:
  - "[[01-core-concepts-and-intuition]]"
  - "[[02-algorithm-foundations-rolling-hash-suffix-array]]"
  - "[[03-algorithms-bsdiff-xdelta3-hdiffpatch-zstd]]"
  - "[[04-executable-diff-courgette-zucchini-and-archives]]"
  - "[[05-minimal-binary-diff-engine-cpp]]"
  - "[[06-production-update-architecture-security-cdn]]"
  - "[[07-hesdelta-cpp23-engine-case-study]]"
  - "[[hmac-overview]]"
  - "[[ssl-tls-overview]]"
  - "[[01-encoding-fundamentals]]"
  - "[[04-http-message-elements]]"
  - "[[05-http-status-codes]]"
created: 2026-12-30
updated: 2026-12-31
---

# 00 - 二进制差分更新知识体系总览 (MOC)

> [!abstract] 模块定位
> `About Binary Diff` 是一套**从零起步、直抵工业级源码与生产架构**的二进制差分更新（Binary Diff / Delta Update）系统化教程。本专题从最朴素的字节搬运直觉出发，逐步深入到**滚动哈希、后缀数组、近似匹配与二次压缩、bsdiff / xdelta3 / HDiffPatch / Zstd 原理剖析、可执行文件指令级差分（Courgette / Zucchini）、APK/ZIP 压缩雪崩破局、手写 C++ 差分引擎实战、高可用生产级 OTA 与客户端增量更新系统设计**，并最终解剖真实跨平台 C++23 工业级差分基础库 **`HesDelta`** 的源码与工程实践。

---

## 知识演进路线图

```mermaid
flowchart TD
    M01["01 从零理解二进制差分更新<br/>业务动机 · 文本diff为何失效 · COPY/ADD/DIFF直觉"] --> M02["02 底层算法基石<br/>滚动哈希 · 后缀数组(SA) · 滑动窗口 · 二次压缩"]
    M02 --> M03["03 主流差分算法深度剖析<br/>bsdiff · xdelta3(VCDIFF) · HDiffPatch · Zstd · CDC"]
    M03 --> M04["04 进阶专题与工程深水区<br/>PE/ELF地址漂移 · Courgette/Zucchini · ZIP/APK雪崩"]
    M02 --> M05["05 从零手写 C++ 差分引擎<br/>索引构建 · 近似扩展 · 三流编码 · 防溢出安全还原"]
    M03 --> M05
    M03 --> M06["06 生产级差分更新系统架构<br/>版本矩阵 · Ed25519防篡改 · 原子落盘/A-B回滚 · CDN"]
    M04 --> M06
    M05 --> M07["07 工程实战解剖：HesDelta<br/>C++23单物理库 · 读写二进制拆分 · TreeHash-v1 · 纵深安全"]
    M06 --> M07

    M06 -.传输与续传.-> H1["04-HTTP报文要素-Headers-Cookies-Query-Body<br/>Range / ETag / Content-Encoding"]
    M06 -.安全信道与验签.-> H2["SSL & HMAC<br/>TLS传输与非对称签名边界"]
```

---

## 系统化章节目录

| 序号 | 笔记文档 | 难度 | 核心关键词 | 你将掌握什么 |
| :---: | :--- | :---: | :--- | :--- |
| 01 | [[01-core-concepts-and-intuition|01-从零理解二进制差分更新]] | ★☆☆☆☆ | 增量更新、数学模型、COPY/ADD/DIFF、残差、不可能三角 | 建立字节级直觉，彻底理解为什么 `git diff` 不适用于二进制，以及“按字节做差”的惊人威力 |
| 02 | [[02-algorithm-foundations-rolling-hash-suffix-array|02-底层算法基石]] | ★★★☆☆ | Rabin-Karp、Adler-32、Suffix Array、SA-IS、LCP、熵编码 | 掌握从几百 MB 旧文件中毫秒级定位最长公共子串的两大核心数据结构，以及二次压缩的底层逻辑 |
| 03 | [[03-algorithms-bsdiff-xdelta3-hdiffpatch-zstd|03-主流二进制差分算法深度剖析]] | ★★★★☆ | `BSDIFF40`、三流模型、RFC 3284 VCDIFF、HDiffPatch、Zstd 字典、FastCDC | 吃透 5 大主流工业算法的内部格式、内存占用、补丁率差异，并能根据业务场景精准选型 |
| 04 | [[04-executable-diff-courgette-zucchini-and-archives|04-可执行文件指令级差分与压缩包差分]] | ★★★★★ | 指针漂移、重定位、Courgette、Zucchini、ZIP/DEFLATE 雪崩、Puffin | 攻克工业界最棘手的两大难题：编译产物指针连锁变化，以及 APK/ZIP/IPA 压缩包重排失效 |
| 05 | [[05-minimal-binary-diff-engine-cpp|05-手写最小二进制差分引擎]] | ★★★★☆ | C++17、哈希链索引、近似匹配、三流打包、整数溢出防护、CRC/SHA 校验 | 亲手用零依赖现代 C++17 实现可编译运行的 `minidiff / minipatch`，踩平真实 CVE 级安全坑位 |
| 06 | [[06-production-update-architecture-security-cdn|06-生产级差分更新系统架构]] | ★★★★☆ | 版本矩阵、TUF/Ed25519、fsync+rename、Windows 占用替换、A/B 分区、HTTP Range | 从“跑通一个算法”跃升到“上线千万级客户端零变砖的工业更新系统” |
| 07 | [[07-hesdelta-cpp23-engine-case-study|07-HesDelta工程实战解剖]] | ★★★★★ | HesDelta、C++23、单物理库、读写二进制拆分、dir_diff、TreeHash-v1、PathSanitizer、Feature-Set Hash | 深度剖析 HesOrg 真实工业级差分基础库，掌握零符号泄漏封装、目录级流式物化与防补丁炸弹实战 |

---

## 问题速查：遇到场景看哪篇？

- **刚接触概念**，想搞懂二进制差分和 `git diff`、文件压缩有什么本质区别 → [[01-core-concepts-and-intuition|01-从零理解二进制差分更新]]
- **面试或算法深挖**，想弄清后缀数组（Suffix Array）为什么能替代后缀树，以及滚动哈希如何做到 $O(1)$ 滑动 → [[02-algorithm-foundations-rolling-hash-suffix-array|02-底层算法基石]]
- **技术选型**，纠结项目里到底用 `bsdiff`、`xdelta3`、`HDiffPatch` 还是 `zstd --patch-from` → [[03-algorithms-bsdiff-xdelta3-hdiffpatch-zstd#六、五大算法横向对比与工程选型决策树|03-主流二进制差分算法深度剖析]]
- **踩坑排查**：为什么我只改了一行代码，对两个 APK 或 ZIP 做 `bsdiff` 生成的补丁却和全量包一样大？ → [[04-executable-diff-courgette-zucchini-and-archives#二、压缩包（ZIP / APK / IPA）的“压缩雪崩”与破局之道|04-可执行文件指令级差分与压缩包差分]]
- **想看懂真实代码**，自己写出支持近似匹配和防越界校验的 C++ 差分/还原程序 → [[05-minimal-binary-diff-engine-cpp|05-手写最小二进制差分引擎]]
- **做客户端 / App / 嵌入式 OTA 架构设计**，需要防篡改、防回滚、断电不丢数据、Windows 替换正在运行的 `.exe` → [[06-production-update-architecture-security-cdn|06-生产级差分更新系统架构]]
- **落地现代 C++23 差分基础库（`HesDelta`）**，想看客户端 Patch-Only 读写二进制拆分、零符号泄漏封装 HDiffPatch/Zstd、`TreeHash-v1` 目录树摘要与 `PathSanitizer` 安全实操 → [[07-hesdelta-cpp23-engine-case-study|07-HesDelta工程实战解剖]]

---

## 推荐学习节奏

> [!tip] 三阶段进阶路线
> 1. **第一阶段（建立直觉与底层原理）**：按顺序精读 `01` → `02` → `03`，重点对照手算案例理解 **COPY / DIFF / EXTRA** 三流是如何把 99% 的冗余消掉的。
> 2. **第二阶段（动手实践验证）**：编译运行 `05` 中的 C++ 引擎，找两个不同版本的真实二进制文件实测补丁体积与还原校验；再用开源 `bsdiff` / `hdiffz` / `xdelta3` / `zstd` 跑一次横向基准测试。
> 3. **第三阶段（攻克深水区与系统设计）**：研读 `04`（可执行文件 & 压缩包）与 `06`（生产更新架构），将算法能力转化为完整的端到端工程方案。

---

## 跨模块关联（Vault 已有笔记）

- 密码学校验与传输安全：[[ssl-tls-overview|SSL/TLS协议详解]]（HTTPS/TLS 传输加密）、[[hmac-overview|HMAC详解]]（消息认证码与非对称签名对比）
- HTTP 断点续传与缓存协商：[[04-http-message-elements|04-HTTP报文要素]]（`Range`、`ETag`、`Accept-Encoding`）、[[05-http-status-codes|05-HTTP状态码体系]]（`206 Partial Content`、`304 Not Modified`）
- 字节序与底层数据表示：[[01-encoding-fundamentals|编码基础知识]]（字节流思维与大小端基础）
