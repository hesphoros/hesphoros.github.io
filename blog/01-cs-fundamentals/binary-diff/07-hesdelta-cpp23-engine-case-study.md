---
title: 07 - 工程实战解剖：HesDelta 跨平台 C++23 二进制差分引擎深度详解
aliases:
  - 07-工程实战解剖：HesDelta 跨平台 C++23 二进制差分引擎深度详解
aliases:
  - HesDelta详解
  - HesDelta架构与源码剖析
  - HesDelta二进制差分与目录拆分
tags:
  - binary-diff
  - hesdelta
  - hdiffpatch
  - zstd
  - cpp23
  - security
  - tree-hash
  - cmake
domain: cs-fundamentals
topic: binary-diff
order: 7
status: completed
related:
  - "[[01-cs-fundamentals/binary-diff/00-moc]]"
  - "[[03-algorithms-bsdiff-xdelta3-hdiffpatch-zstd]]"
  - "[[04-executable-diff-courgette-zucchini-and-archives]]"
  - "[[05-minimal-binary-diff-engine-cpp]]"
  - "[[06-production-update-architecture-security-cdn]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[01-encoding-fundamentals]]"
created: 2026-12-30
updated: 2026-12-31
---

# 07 - 工程实战解剖：HesDelta 跨平台 C++23 二进制差分引擎深度详解

> [!abstract] 核心概要
> 前六篇从零打通了二进制差分的理论、算法、手写实现与生产架构。本篇直接切入真实工程落地——深度解剖 HesOrg 跨平台 C++23 基础库 **`HesDelta`（`Hes::Delta`）**。从**单物理库 + 读写编译期二进制拆分**、**HDiffPatch 目录级流式差分与零符号泄漏封装**、**`SafeFileStream` / `ZstdPlugin` 源码级适配**，到 **`PatchInspector` 零展开探测、`TreeHash-v1` 确定性目录树摘要、`PathSanitizer` 九重路径守卫** 与 **`hes-delta` CI 发布流水线**，完整展示一个工业级二进制差分引擎是如何炼成的。

所属模块：[[01-cs-fundamentals/binary-diff/00-moc|二进制差分更新知识体系MOC]] | 上一篇：[[06-production-update-architecture-security-cdn|06-生产级差分更新系统架构]]

---

## 一、定位与生态边界：为什么 `HesDelta` 坚持“有所为，有所不为”？

在 HesOrg 的跨平台 C++23 基础库体系中，`Hes::Delta` 与 `Hes::Security`、`Hes::Network` 并列为三大零 Qt、零 Boost 底层基石，依赖关系严格**单向无环**：

```mermaid
flowchart TD
    subgraph Consumers["上层业务消费方"]
        Updater["HesUpdater<br/>(应用增量更新器)"]
        RepoSync["HesRepoSync<br/>(资产/仓库增量同步)"]
        CI["CI/CD 发布流水线<br/>(hes-delta CLI)"]
    end

    subgraph Foundation["HesOrg 跨平台 C++23 基础库（零 Qt / 零 Boost）"]
        Delta["Hes::Delta<br/>目录/文件差分引擎 · PatchInspector · TreeHash-v1 · PathSanitizer"]
        Network["Hes::Network<br/>网络传输与断点续传"]
        Security["Hes::Security<br/>密码学与流式哈希 (Hash / Ed25519)"]
    end

    Updater --> Delta
    Updater --> Network
    Updater --> Security
    RepoSync --> Delta
    RepoSync --> Network
    RepoSync --> Security
    CI --> Delta
    Delta -- "仅复用 Hash 组件" --> Security
    Network --> Security
```

### 清晰的职责边界（严格非目标清单）

工业级基础库最忌讳“大杂烩式耦合”。`HesDelta` 将边界划得极其锋利：

| 职责归属 | `Hes::Delta` 做什么 | `Hes::Delta` **坚决不做什么**（交由谁做） |
| :--- | :--- | :--- |
| **核心变换** | 只读旧目录/旧文件 + `.hdiff` → 安全流式物化到**全新空目录/新文件**；以及发布端生成 `.hdiff` | **严禁原地修改（In-Place Patch）旧目录**，杜绝中途断电/崩溃毁掉现有可用版本 |
| **完整性与安全** | `TreeHash-v1` 确定性目录树摘要、补丁 SHA-256 核验、`PatchInspector` 零展开预检、`PathSanitizer` 与 `ResourceLimits` 炸弹拦截 | 不做 Ed25519 / Authenticode 数字签名验签（由调用方配合 `Hes::Security` 在调用前完成） |
| **网络与编排** | 纯本地 CPU / 磁盘流式引擎，通过 `std::stop_token` 与回调配合外部执行器 | 不做 HTTP 下载/镜像切换（`Hes::Network`）；不感知 Manifest / SemVer / 多跳链规划 / 回退全量决策（`HesUpdater`）；不做通用 `.zip/.tar` 打包 |

---

## 二、核心架构拆解：单物理库、内部 5 层强隔离与“读写二进制拆分”

客户端与 CI 发布机对二进制体积和能力的需求极度不对称（见 [[01-core-concepts-and-intuition#二、数学模型与核心流程|资源不对称原则]]）。`HesDelta` 在 CMake 构建层采用**单一物理导出库（`HesDelta` / `Hes::Delta`）+ 内部 `OBJECT` 目标 5 层强分层 + 编译期读写二进制拆分**架构：

```mermaid
flowchart TB
    CLI["hes-delta CLI (独立可执行)<br/>HES_DELTA_BUILD_CLI"] --> L5["Layer 5: Diff Generator (hes_delta_diff_obj)<br/>PatchGenerator · HDiff + dir_diff<br/>HES_DELTA_WITH_DIFF (默认 OFF)"]
    CLI --> L4["Layer 4: Patch Runtime (hes_delta_patch_obj)<br/>PatchInspector · PatchApplier · HPatch + dir_patch<br/>HES_DELTA_WITH_PATCH (默认 ON)"]

    L5 --> L3["Layer 3: Compression (hes_delta_compress_obj)<br/>私有隐藏 zstd (按开关拆分 compress/decompress)"]
    L4 --> L3
    L5 --> L2["Layer 2: Safety & TreeHash (hes_delta_safety_obj)<br/>PathSanitizer · TreeHasher (TreeHash-v1)"]
    L4 --> L2

    L3 --> L1["Layer 1: Core (hes_delta_core_obj)<br/>Error / Result&lt;T&gt; / Progress / ResourceLimits / FeatureSetHash"]
    L2 --> L1
    L2 --> Sec["Hes::Security (仅 Hash)"]
```

### 1. 编译期“读写二进制拆分”（Client Patch-Only vs Release Full）

通过 `cmake/HesDeltaOptions.cmake` 中的裁剪开关，`HesDelta` 在二进制产物层面实现彻底的读/写拆分：

| 构建形态 | 核心 CMake 开关 | 实际编译进二进制的引擎模块 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **客户端极简解码包（Patch-Only）** | `WITH_PATCH=ON`<br/>`WITH_DIFF=OFF`<br/>`BUILD_CLI=OFF` | 仅包含 `HPatch` + `dir_patch` + **`zstd/decompress` 解压端**；彻底裁掉 `HDiff` 后缀数组构建、`dir_diff` 与整个 `zstd/compress` 编码器 | 桌面客户端、`HesUpdater` 运行时（极致瘦身、缩小攻击面） |
| **发布机全功能构建（Full + CLI）** | `WITH_PATCH=ON`<br/>`WITH_DIFF=ON`<br/>`BUILD_CLI=ON` | 完整包含编码端 + 解码端 + 多线程并行压缩 + 独立 `hes-delta` 命令行工具 | CI/CD 发版流水线、离线差分校验 |
| **单文件极简模式** | `WITH_DIR_DIFF=OFF` | 裁掉整个目录树差分层，仅保留单文件 `hdiff / hpatch` | 绿色单 `.exe` 或单大型资产文件更新 |

### 2. 第三方零符号泄漏防火墙（杜绝 ODR 与 Zstd 冲突）

大型 C++ 项目最经典的灾难之一：**`Hes::Network` 内嵌了一份 `zstd` 用于 HTTP 压缩，`Hes::Delta` 也内嵌了一份 `zstd` 用于补丁解压**——一旦同一进程同时链接两者，默认导出符号会直接引发链接器重定义错误或运行期 ODR 崩溃！

`HesDelta` 的根治手段非常干脆：
1. 所有内部 `OBJECT` 目标与 `third_party/` 源码（裁剪版 `HDiffPatch` 与 `zstd`）强制设置 `C_VISIBILITY_PRESET hidden`、`CXX_VISIBILITY_PRESET hidden`、`VISIBILITY_INLINES_HIDDEN ON`；
2. 私有 `zstd` 额外注入编译宏：`ZSTDLIB_VISIBLE=`、`ZSTDLIB_VISIBILITY=`、`ZSTD_DLL_EXPORT=0`、`ZSTD_LEGACY_SUPPORT=0`；
3. 公开头文件 `include/Hes/Delta/` 形成绝对隔离墙：**严禁包含 `<windows.h>`、HDiffPatch 或 `zstd` 任何头文件或宏**，动态库导出表仅暴露带 `HES_DELTA_API` 的公共符号。

### 3. 确定性 64 位 `Feature-Set Hash` ABI 门禁

当一个库支持多组编译期裁剪开关时，极易发生“消费方头文件看到 `HES_DELTA_HAS_DIFF=1`，但链接到的 `.dll/.so` 却是 `DIFF=0`”的隐蔽错位。

`HesDelta` 在配置期把所有影响 ABI 与能力的开关拼成规范字符串并计算 SHA-256 前 64 位，生成 `HES_DELTA_FEATURE_SET_HASH` 写入 `Config.h`：

```cmake
set(_hes_delta_feature_spec
    "ABI=${PROJECT_VERSION_MAJOR};"
    "DIFF=${HES_DELTA_HAS_DIFF};"
    "DIR_DIFF=${HES_DELTA_HAS_DIR_DIFF};"
    "LZMA2=${HES_DELTA_HAS_LZMA2};"
    "PATCH=${HES_DELTA_HAS_PATCH};"
    "ZSTD=${HES_DELTA_HAS_ZSTD};"
)
string(JOIN "" _hes_delta_feature_string ${_hes_delta_feature_spec})
string(SHA256 _hes_delta_feature_sha256 "${_hes_delta_feature_string}")
string(SUBSTRING "${_hes_delta_feature_sha256}" 0 16 HES_DELTA_FEATURE_SET_HASH)
```
调用方在运行期/初始化期即可通过内联校验核对“编译期头文件哈希 == 运行期二进制导出哈希”，在第一时间暴露链接错配。

---

## 三、目录级二进制差分与流式拆分/重组机制

在 [[04-executable-diff-courgette-zucchini-and-archives#二、压缩包（ZIP / APK / IPA）的“压缩雪崩”与破局之道|第 04 篇]] 中，我们分析过直接对两个 `.zip` 做二进制差分会触发 DEFLATE 雪崩，且桌面客户端本地通常只有**已安装展开的版本目录**而没有旧 `.zip`。

因此 `HesDelta` 将 **HDiffPatch 目录级差分（`hdiff-dir-zstd`）** 设为首选形态，同时保留单文件模式：

### 1. 冻结的 6 种 `PatchFormat` 契约

与 `HesUpdater` Manifest v2 的 `deltas[].format` 严格一一对应：

| `PatchFormat` 枚举 | 冻结 ID | 规范字符串 | 作用域 | 压缩插件 | 状态 |
| :--- | :---: | :--- | :--- | :--- | :---: |
| `HDiffDirZstd` | `1` | `hdiff-dir-zstd` | 目录级（默认首选） | Zstandard | v0.1+ 启用 |
| `HDiffDirRaw` | `2` | `hdiff-dir-raw` | 目录级（无压缩） | 无（`raw`） | v0.1+ 启用 |
| `HDiffFileZstd` | `3` | `hdiff-file-zstd` | 单文件级 | Zstandard | v0.1+ 启用 |
| `HDiffFileRaw` | `4` | `hdiff-file-raw` | 单文件级（无压缩） | 无（`raw`） | v0.1+ 启用 |
| `HDiffDirLzma2` | `5` | `hdiff-dir-lzma2` | 目录级（极限压缩） | LZMA2 | v0.3 预留 |
| `HDiffFileLzma2` | `6` | `hdiff-file-lzma2` | 单文件级（极限压缩） | LZMA2 | v0.3 预留 |

### 2. 目录差分内部是如何完成“全局拼接差分 → 逐文件流式拆分还原”的？

`HDiffPatch` 的 `dir_diff / dir_patch` 本质上把整个目录树巧妙地拆分成了**两类文件集合**：

```mermaid
flowchart LR
    subgraph OldDir["只读旧版本目录 Old (v1.0)"]
        O1["未变动文件 (sameFilePair)<br/>如资源图片/未改 DLL"]
        O2["有变动/重命名/被引用文件<br/>(oldRef 逻辑拼接为虚拟连续流)"]
    end

    subgraph PatchEngine["HesDelta dir_patch 流式还原"]
        O1 -- "listenerCopySameFile()<br/>64 KiB 分块只读直拷" --> N1["新目录未变动文件"]
        O2 -- "hpatch 跨文件全局匹配<br/>+ ZstdPlugin 流式解压残差" --> Split["按 newRefFileSize 表<br/>精确切分并流式写入各新文件"]
        Patch[".hdiff 补丁<br/>(目录拓扑头 + 压缩差分流)"] --> Split
    end

    Split --> N2["新目录变化与新增文件<br/>(含空目录拓扑重建)"]
```

这种设计的三大威力：
1. **未改动文件零差分计算**：完全相同的文件（包括**仅改名或移动目录位置**的文件！）被归入 `sameFilePair`，补丁里只记一对路径映射，还原时通过 `listenerCopySameFile` 直接分块拷贝，不占任何补丁数据流空间；
2. **跨文件全局内容复用**：所有需要参与差分的文件逻辑拼接为虚拟 `oldRef` / `newRef` 字节流做全局后缀匹配——哪怕你把一个 20 MB 的大 DLL 拆成了两个 10 MB 的子 DLL，或者把一段通用资源从 `a.pak` 搬进了 `b.pak`，引擎依然能**跨文件精准命中复用**！
3. **恒定有界内存**：无论目标目录展开后是 500 MB 还是 4 GB，`PatchApplier` 通过 `clampCacheBudget(maxCacheMemoryBytes)` 将流式缓存硬锁在 **`[4 MiB, 512 MiB]`（默认 `64 MiB`）** 区间内，并借助 `hpatch_TResHandleLimit` 将同时打开的 OS 文件描述符封顶（如 `64` 个），绝不触发 OOM 或 `EMFILE` 句柄耗尽。

---

## 四、源码级工程亮点剖析

翻开 `HesDelta/src/` 的核心实现，有四处极其值得学习的工业级 C++ 工程实践：

### 1. `PatchInspector`：零展开头部探测与防溢出校验

在 `src/Format/PatchInspector.cpp` 中，`PatchInspector::inspectFile()` 只打开补丁文件读取紧凑头部，**不展开任何压缩流、不在磁盘写任何字节**，就完成了格式识别、资源估算与防整数溢出检查：
- 目录补丁的总旧字节数和总新字节数分别等于 `oldRef + sameFileSize` 与 `newRef + sameFileSize`，求和前严格执行减法防回绕校验：
  ```cpp
  if (oldRef > std::numeric_limits<std::uint64_t>::max() - sameSz ||
      newRef > std::numeric_limits<std::uint64_t>::max() - sameSz)
  {
      return std::unexpected(makeError(ErrorCode::CorruptedPatchFile,
          "Integer overflow in directory patch header totals"));
  }
  ```
- 紧接着执行 `validateLimits()`：一次性拦截超限的 `maxPatchFileBytes`、`maxOutputTotalBytes`、`maxFileCount`、`maxDirCount`，以及针对 ≥ 1 MiB 补丁的 **展开倍率炸弹检测**（`expectedNewTotalBytes / patchFileSizeBytes > maxExpansionRatio`）。

### 2. `SafeFileStream`：完全接管 HDiffPatch 的 C 流式 I/O

`HesDelta` **没有**直接复用 HDiffPatch 自带的裸 `stdio` 文件层，而是在 `src/Internal/Stream/SafeFileStream.cpp` 中实现了 `ReadOnlyFileStream` 与 `GuardedOutputFileStream`，将平台适配与运行时守卫一次性收口：

| 机制 | 实现细节 | 解决的真实线上问题 |
| :--- | :--- | :--- |
| **Windows 长路径与 UTF-8** | 路径 ≥ 240 字符自动规范化并加上 `\\?\`（或 `\\?\UNC\`）宽字符前缀 | 彻底消灭中文路径乱码与 Windows `MAX_PATH (260)` 崩溃 |
| **只读输入独占写锁** | Windows 下以 `GENERIC_READ` + **`FILE_SHARE_READ`**（刻意不传 `FILE_SHARE_WRITE`）打开旧文件 | 防止 Patch 期间外部进程篡改旧文件导致 **TOCTOU 竞态与静默损坏**；若被占用则精准映射为 `ErrorCode::FileLocked` |
| **实时取消步进检查** | 每读写累计 `256 KiB`（`kCancelCheckStrideBytes`）轮询一次 `std::stop_token::stop_requested()` | 既避免逐字节检查的性能损耗，又能让用户在几十毫秒内丝滑取消大补丁更新 |
| **节流进度上报** | 按 `>= 100 ms` 或 `>= 512 KiB`（`kProgressStrideBytes`）双阈值节流触发 `ProgressCallback` | 防止更新包含上万个小文件的目录时把 UI/IPC 回调线程打爆 |
| **写入硬上限守卫** | 每次 `write()` 回调前实时累加 `writtenBytes`，超额立刻返回 `hpatch_FALSE` 中止 | 即使攻击者伪造补丁头骗过了 `PatchInspector`，真实写入流依然被锁死在 `ResourceLimits` 之内 |

### 3. `ZstdPlugin`：状态机流式解压与截断流防护

在 `src/Internal/Compression/ZstdPlugin.cpp` 中，私有 `ZstdDecSession` 封装了 `ZSTD_DStream` + 双 `64 KiB`（或 `ZSTD_DStreamInSize / OutSize`）滚动缓冲，把 HDiffPatch 的拉取式（Pull-based）回调 `zstdDecompressPart(out_begin, out_end)` 无缝桥接到 Zstd 流式接口：
- 当 `outAvail == 0 && zIn.pos >= zIn.size && codePos >= codeEnd` 时，意味着压缩流已耗尽但调用方仍要求更多明文字节——立即判定为**截断/损坏补丁**返回 `hpatch_FALSE`，杜绝死循环卡死！

### 4. `IDirPatchListener`：每一次目录/文件落盘前的安全闸门

在 `src/Patch/PatchApplier.cpp` 中，自定义的 `SafeDirPatchContext` 拦截了 HDiffPatch 目录引擎的全部文件操作回调（`listenerMakeNewDir`、`listenerCopySameFile`、新文件打开输出）：
- 先校验回调路径必须以目标根前缀开头（`sv.starts_with(rootPrefix)`），剥离前缀后交由 `PathSanitizer::resolveSafeChildPath()` 严格净化；
- `listenerCopySameFile` 绝不走“投机取巧的原地硬链接”，始终以 `64 KiB` 分块从只读旧目录流式拷贝至空目标目录，同时更新 `copiedBytes` 上限计数与 `stop_token` 检查，保证**旧槽位 100% 物理不可变**。

---

## 五、纵深安全体系：`TreeHash-v1`、`PathSanitizer` 与错误分级

### 1. `TreeHash-v1` 确定性目录树摘要规范

单文件差分很容易用 `SHA-256(file)` 做前后校验；但**目录级差分**如何确保 Linux CI 机、macOS 开发机与 Windows 用户机对整个文件夹算出的摘要**比特级 100% 一致**？

`HesDelta` 制定并实现了与 `HesUpdater` 共享的 **`TreeHash-v1`** 规范（`src/Safety/TreeHasher.cpp`）：
1. **范围限定**：递归枚举全部**普通文件**；**空目录不参与哈希**；支持按规范化前缀排除（`excludeRelativePrefixes`）；
2. **零容忍特殊对象**：遇到任何 Symlink、NTFS Junction（`FILE_ATTRIBUTE_REPARSE_POINT`）、FIFO 或设备节点，立即中止并返回 `ErrorCode::SymlinkNotAllowed`；
3. **跨平台大小写冲突检测 + 精确字节序排序**：
   - 先做大小写折叠查重：若目录内同时存在 `Bin/App.dll` 与 `bin/app.dll`，直接拒绝返回 `ErrorCode::CaseConflictPath`（防止 Linux 构建的包在 Windows 上静默互相覆盖）；
   - 通过后，严格按**原始精确 UTF-8 相对路径的无符号字节序**升序排列，绝不修改原始大小写；
4. **精确摘要喂入格式**（每条文件记录以 `\n` 结尾，字段间用 `NUL` 分隔，彻底消除文件名包含空格/换行导致的拼接歧义）：
   ```text
   0x46 || 0x00 || exact_utf8_relative_path || 0x00 || ascii_decimal_file_size || 0x00 || lowercase_hex_file_digest || 0x0A
   ```
   - `0x46` = ASCII `'F'`（文件记录类型标签）；
   - `lowercase_hex_file_digest` = 该文件经同一哈希算法（默认 `SHA-256`，可选 `BLAKE3`）流式计算的小写十六进制摘要；
   - 空目录树等价于空输入摘要（SHA-256 为 `e3b0c442...7852b855`）。

### 2. `PathSanitizer` 九重路径安全防线

`src/Safety/PathSanitizer.cpp` 对每一条不受信任的相对路径实施 9 道硬核检查（全部返回 `ErrorCode::UnsafePath` 或 `CaseConflictPath`）：
1. **严格 UTF-8 与禁 NUL 校验**：手写状态机拒绝非法字节序列、过长编码（Overlong Encoding）、UTF-16 代理区码点（`U+D800..U+DFFF`，详见 [[06-unicode-and-utf-encodings|Unicode]]）及 `0x00`；
2. **禁控制字符**：拒绝 `0x01..0x1F` 与 `0x7F`；
3. **禁绝对路径 / UNC / 盘符**：拒绝前导 `/`、`\` 与形如 `C:` 的盘符前缀；
4. **禁路径穿越与空段**：拒绝 `.`、`..` 与连续 `//`；
5. **长度与深度封顶**：总 UTF-8 字节数 ≤ `1024`、目录层级 ≤ `64`；
6. **禁 Windows 保留设备名**：大小写不敏感拦截 `CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9`（含带后缀的 `NUL.txt`）；
7. **禁非法字符与 NTFS ADS**：拦截 `< > : " | ? *`（冒号 `:` 一并阻断 NTFS 备用数据流注入如 `app.exe:evil`）；
8. **禁尾点与尾空格**：拒绝任意路径段以 `.` 或空格结尾（防止 Win32 API 静默裁剪绕过安全校验）；
9. **会话级冲突追踪**：`CaseConflictTracker` 在同一次扫描/应用中追踪全部路径，阻断大小写冲突与“文件/目录同名”冲突。

### 3. `ResourceLimits` 默认硬上限与 `ErrorCategory` 精准决策

| 防线维度 | 默认阈值 | 触发后的错误分类 (`ErrorCategory`) | 上层（如 `HesUpdater`）标准处置策略 |
| :--- | :--- | :--- | :--- |
| `maxPatchFileBytes` / `maxOutputTotalBytes` | `2 GiB` / `4 GiB` | `SecurityViolation` (`ResourceLimitExceeded`) | **高优告警并硬阻断**，立即清理输出目录 |
| `maxSingleFileBytes` / `maxFileCount` / `maxDirCount` | `2 GiB` / `200,000` / `50,000` | `SecurityViolation` (`ResourceLimitExceeded`) | 同上，拦截目录条目炸弹 |
| `maxExpansionRatio`（补丁 ≥ 1 MiB） | `256×` | `SecurityViolation` (`ResourceLimitExceeded`) | 拦截高倍压缩炸弹（Patch Bomb） |
| `maxCacheMemoryBytes` | `64 MiB`（硬区间 `4–512 MiB`） | `ResourceOrIo` (`OutOfMemory`) | 捕获 `bad_alloc` 零异常返回，提示或降级 |
| `BaseTreeHashMismatch` / `CorruptedPatchFile` | — | **`InputMismatch`** | **可安全降级**：记日志并自动回退至已签名的全量包 |
| `TargetTreeHashMismatch` / `UnsafePath` / `SymlinkNotAllowed` | — | **`SecurityViolation`** | **禁止吞错**：疑似产物损坏或恶意构造，清理半成品并上报告警 |

---

## 六、C++23 公共 API 实战与 `hes-delta` CLI 发布流水线

### 1. 现代 C++23 零异常调用示例（`std::expected` + `std::stop_token`）

```cpp
#include <Hes/Delta/Delta.h>

#include <iostream>
#include <stop_token>

using namespace Hes::Delta;

bool applyDirectoryUpdate(const std::filesystem::path& oldSlotDir,
                          const std::filesystem::path& patchFile,
                          const std::filesystem::path& stagingDir,
                          const Hes::Security::Hash::Digest& expectedBaseHash,
                          const Hes::Security::Hash::Digest& expectedTargetHash,
                          std::stop_token stopToken)
{
    // Step 1: 零展开探测补丁头，提前校验格式与磁盘展开空间
    auto info = Format::PatchInspector::inspectFile(patchFile);
    if (!info) {
        std::cerr << "[inspect] " << errorCodeName(info.error().code)
                  << ": " << info.error().message << "\n";
        return false;
    }

    // Step 2: 组装安全应用选项（严格只读旧槽位 -> 输出至空 Staging 目录）
    Patch::ApplyOptions opt{};
    opt.expectedFormat         = Format::PatchFormat::HDiffDirZstd;
    opt.oldPath                = oldSlotDir;
    opt.patchFilePath          = patchFile;
    opt.outputPath             = stagingDir;
    opt.expectedBaseTreeHash   = expectedBaseHash;
    opt.expectedTargetTreeHash = expectedTargetHash;
    opt.cleanupOutputOnFailure = true; // 任一失败或取消自动清理半成品

    // Step 3: 流式应用补丁（全部公共 API noexcept，以 std::expected 返回结果）
    auto stats = Patch::PatchApplier::apply(
        opt,
        [](const Core::Progress& p) {
            std::cout << "Applying: " << p.processedBytes << " / " << p.totalBytes
                      << " (" << p.currentEntry << ")\n";
        },
        stopToken);

    if (!stats) {
        if (stats.error().category == ErrorCategory::InputMismatch) {
            // 可安全回退至全量安装包
            return false;
        }
        // SecurityViolation / ResourceOrIo / Cancelled 走对应处置分支
        return false;
    }

    std::cout << "Patch applied! files=" << stats->filesWritten
              << ", bytes=" << stats->bytesWritten
              << ", elapsed=" << stats->elapsed.count() << "ms\n";
    return true;
}
```

### 2. `hes-delta` CLI 与 CI/CD 端到端发版流水线

开启 `HES_DELTA_BUILD_CLI=ON` 后产出独立的无业务耦合命令行工具 `hes-delta`，支持四大子命令与机器可解析的 `--json` 输出（进度走 `stderr`，纯 JSON 走 `stdout`，退出码 `0/2/3/4/5/130` 精准映射错误大类）：

```bash
# 1. 计算目录 TreeHash-v1 摘要
hes-delta tree-hash --dir releases/v1.0.0 --json

# 2. 生成目录级 Zstd 差分补丁（自动算出 patchSha256 / baseTreeHash / targetTreeHash）
hes-delta diff \
  --old releases/v1.0.0 \
  --new releases/v1.1.0 \
  --out dist/v1.0.0_to_v1.1.0.hdiff \
  --format hdiff-dir-zstd \
  --level 15 --threads 8 --json

# 3. 零展开头探测
hes-delta inspect --patch dist/v1.0.0_to_v1.1.0.hdiff --json

# 4. CI 强制发布前端到端还原自检（确保上传 CDN 前 100% 比特级可还原）
hes-delta patch \
  --old releases/v1.0.0 \
  --patch dist/v1.0.0_to_v1.1.0.hdiff \
  --out /tmp/verify_v1.1.0 \
  --expected-base-hash "<base_hex>" \
  --expected-target-hash "<target_hex>" \
  --max-cache-mb 64 --json
```

配合体积门禁（例如 `patchSizeBytes < fullZip * 60%` 才写入 Manifest v2）与 `Hes::Security` Ed25519 签名，就构成了完整的 **CI 生成 → 门禁过滤 → 真实还原自检 → 签名发布 → 客户端零异常流式物化 → 不可变槽位原子切换** 闭环。

---

## 七、本篇小结

`HesDelta` 为“如何把一个开源差分算法库真正工程化为企业级 C++ 基础组件”提供了教科书级范本：
- **架构克制**：单物理库 + 5 层 `OBJECT` 隔离 + 编译期读写二进制拆分 + 64 位 `Feature-Set Hash` 门禁，兼顾客户端极致体积与发布端全功能；
- **符号与平台零泄漏**：隐藏可见性私有内嵌 HDiffPatch & Zstd、手写 Windows 长路径只读锁流式 I/O；
- **防御深度拉满**：零展开 `PatchInspector`、`PathSanitizer` 九重拦截、`TreeHash-v1` 跨平台确定性树哈希、`ResourceLimits` 炸弹硬上限与不可变目录输出铁律。

返回总览地图：[[01-cs-fundamentals/binary-diff/00-moc|二进制差分更新知识体系MOC]]
