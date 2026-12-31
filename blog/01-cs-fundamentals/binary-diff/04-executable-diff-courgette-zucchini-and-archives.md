---
title: 04 - 进阶专题：可执行文件指令级差分（Courgette与Zucchini）与压缩包差分难题
aliases:
  - 04-进阶专题：可执行文件指令级差分（Courgette与Zucchini）与压缩包差分难题
aliases:
  - 可执行文件指令级差分
  - Courgette 与 Zucchini 原理
  - APK与ZIP压缩包差分难题
tags:
  - binary-diff
  - courgette
  - zucchini
  - executable
  - apk
  - zip
  - deflate
  - puffin
domain: cs-fundamentals
topic: binary-diff
order: 4
status: completed
related:
  - "[[01-cs-fundamentals/binary-diff/00-moc]]"
  - "[[03-algorithms-bsdiff-xdelta3-hdiffpatch-zstd]]"
  - "[[05-minimal-binary-diff-engine-cpp]]"
  - "[[06-production-update-architecture-security-cdn]]"
created: 2026-12-30
updated: 2026-12-31
---

# 04 - 进阶专题：可执行文件指令级差分（Courgette 与 Zucchini）与压缩包差分难题

> [!abstract] 核心概要
> 即使已经用上了最强的通用字节级差分器（`bsdiff` / `HDiffPatch`），当你真正把它投入 **Chrome 浏览器二进制升级** 或 **Android APK / ZIP / Docker 镜像更新** 时，往往会遭遇两堵意想不到的工程高墙：一是编译产物中的**非均匀指针漂移**，二是压缩包内部的 **DEFLATE 压缩雪崩效应**。本文深入剖析 Google 的 **Courgette / Zucchini** 指令级差分引擎，以及 **APK/ZIP 透明重压与 Puffin 比特流差分**的破局之道。

所属模块：[[01-cs-fundamentals/binary-diff/00-moc|二进制差分更新知识体系MOC]] | 上一篇：[[03-algorithms-bsdiff-xdelta3-hdiffpatch-zstd|03-主流二进制差分算法深度剖析]] | 下一篇：[[05-minimal-binary-diff-engine-cpp|05-手写最小二进制差分引擎]]

---

## 一、可执行文件（PE / ELF / Mach-O）的终极难题：为什么 `bsdiff` 还不够小？

### 1. 为什么几行 C++ 改动会导致成千上万处字节变化？

假设你在 `chrome.dll`（200 MB）里的一个底层函数 `foo()` 中只加了一行 `if (ptr == nullptr) return;`，重新编译链接：
- `foo()` 变长了 16 字节，它后面的所有函数（成千上万个）的地址全部顺延；
- 更致命的是，现代编译器（开启 LTO / PGO / ICF 优化）可能会重排部分函数布局或合并常量池；
- 结果，文件中**所有调用这些函数的 `CALL rel32`、条件跳转 `Jcc`、虚函数表（vtable）指针、重定位表（`.reloc`）、全局变量 RIP 相对寻址**中的地址数值全部跟着剧变！

虽然 [[03-algorithms-bsdiff-xdelta3-hdiffpatch-zstd|bsdiff]] 的 `DIFF` 残差流能够把**均匀偏移**（比如大家都 `+0x10`）压缩掉，但一旦遇到以下情况，`bsdiff` 的残差流就会熵值飙升：
1. 不同函数被插入/删除的长度不同，导致各个调用点的偏移增量各不相同（`+0x10`, `+0x48`, `-0x120`, `+0x3F0`...）；
2. x86-64 的 `CALL rel32` 是**相对偏移**（`target_addr - next_ip`）：如果调用者本身移动了 `+0x20`，被调用者移动了 `+0x50`，差值是 `+0x30`；另一个调用者没动，差值是 `+0x50`——**哪怕调用的是同一个函数，每个调用点的残差居然都不一样**！

实测案例（Google Chrome 经典数据）：
- 完整 `chrome.dll` 安装包：**~10 MB**（早期版本基线）
- `bsdiff` 通用字节差分补丁：**~704 KB**
- **Courgette 指令级差分补丁**：**仅 ~78 KB（比 `bsdiff` 再缩小 9 倍！）**

---

### 2. Google Courgette：把二进制反汇编回“抽象符号汇编”再做 Diff

Google 工程师在 Chrome 团队提出了天才构想 **Courgette**：**既然机器码里变化的是“物理地址”，而真正稳定不变的是“语义上的调用目标（Label）”，那我们就在反汇编层面把物理地址全部替换成抽象标签（Label）！**

#### 核心流水线（5 步魔术）

```mermaid
flowchart LR
    Old["Old.exe"] --> Dis1["Disassemble<br/>反汇编提取地址表"] --> OldAsm["old_asm<br/>(符号化汇编)"]
    New["New.exe"] --> Dis2["Disassemble<br/>反汇编提取地址表"] --> NewAsm["new_asm<br/>(符号化汇编)"]

    OldAsm --> Adj["Adjust 映射对齐<br/>将 old_asm 的 Label 编号<br/>重映射成与 new_asm 对齐"]
    NewAsm --> Adj
    Adj --> AdjOld["adjusted_old_asm"]

    AdjOld --> BS["常规 bsdiff"]
    NewAsm --> BS
    BS --> Patch["超迷你 Patch"]
```

客户端还原时只需执行对称操作：
1. 对本地 `Old.exe` 执行 `Disassemble(Old.exe) → old_asm`；
2. 利用补丁里极小的标签映射表调整标签得到 `adjusted_old_asm`；
3. 用常规 `bspatch(adjusted_old_asm, patch) → new_asm`；
4. 执行 **`Assemble(new_asm) → New.exe`**，精准拼回每一位原始字节！

#### 举例直观感受 `Label` 符号化

```text
【原始机器码（物理地址全部漂移）】
Old:  0x1000: CALL 0x4020   (调用 LogError)   -> 字节 E8 1B 30 00 00
      0x1020: CALL 0x4020   (调用 LogError)   -> 字节 E8 FB 2F 00 00

New:  0x1000: CALL 0x4580   (调用 LogError)   -> 字节 E8 7B 35 00 00
      0x1030: CALL 0x4580   (调用 LogError)   -> 字节 E8 4B 35 00 00

【Courgette 符号化 + Adjust 对齐之后】
adjusted_old_asm:  CALL Label_12 ;  CALL Label_12
new_asm:           CALL Label_12 ;  CALL Label_12    <-- 字节流 100% 零差异！！
```
整个文件只需在 Label 表里更新一次 `Label_12: 0x4020 → 0x4580`，所有成千上万处调用点在差分流里瞬间全部归零！

> [!warning] Courgette 的工程痛点
> 1. **反汇编与重汇编必须 100% 位级可逆**：一旦遇到非标准指令、数据与代码混排、新 CPU 指令集（AVX-512 / ARM64 SVE），重汇编哪怕差 1 bit 就会导致 SHA-256 校验失败！
> 2. **内存占用极高**：`Adjust` 阶段需要在内存中维护庞大的反汇编 IR 结构，随着 Chrome 体积膨胀到数百 MB，Courgette 在低配 Windows 上开始频繁 OOM。

---

### 3. Google Zucchini（Courgette 的现代继任者）

为了彻底克服 Courgette 内存大、脆弱、难扩展新架构的毛病，Google 在 Chromium 中推出了全新一代引擎 **Zucchini**，目前已全面取代 Courgette 驱动全球数十亿台 Chrome 的静默更新。

#### Zucchini 的三大架构革新

1. **放弃完整反汇编，改用“引用感知（Reference-Aware）”的轻量解析**：
   - Zucchini **不试图理解整条指令的汇编语法**，它只解析每种可执行格式（PE / ELF / Mach-O / Android DEX / Win32 x86 / x64 / ARM32 / ARM64）中**会受地址漂移影响的引用位置（Reference）**，例如：
     - `rel32` 相对调用/跳转目标；
     - `abs32` / `abs64` 重定位绝对指针；
     - ARM64 `BL` / `ADRP` 偏移；
     - Android DEX 字符串/方法/类型索引。
   - 其余所有字节原样视为原始字节流，实现更简单、健壮性飙升、内存消耗暴降 **5× 以上**！

2. **等价块映射（Equivalence Map）**：
   - 通过后缀数组在“抹去引用偏移后的归一化镜像（Normalized Image）”上查找 `Old` 与 `New` 的**等价块对应关系** `(src_offset, dst_offset, length)`；
   - 利用等价映射，可以直接**预测** `Old` 中每个引用指向的目标在 `New` 中应该搬到了哪里！
   - 预测命中的引用根本不需要写进补丁；只有少量预测偏差（Target 变动）才记录极紧凑的 **Extra Target + Correction 残差**！

3. **Ensemble Patching（聚合容器级差分）**：
   - 一个 Chrome 安装包（或 APK）内部往往同时打包了 `chrome.dll`、`chrome_elf.dll`、`icudtl.dat`、`resources.pak` 等多种文件；
   - Zucchini 能够自动扫描大包内部，识别出里面嵌套的每一个子可执行文件，分别调用对应架构的 Disassembler 做指令级差分，对普通资源文件做通用字节差分，最后统一打包成一个整体补丁！

---

## 二、压缩包（ZIP / APK / IPA）的“压缩雪崩”与破局之道

这是实际业务中最常踩的**第一大坑**：
> “我用 `bsdiff` 或 `HDiffPatch` 对 `app_v1.apk`（80 MB）和 `app_v2.apk`（80.1 MB）做差分，两个版本明明只改了 10 行 Java 代码，为什么算出来的补丁居然高达 **45 MB**？！”

### 1. 罪魁祸首：DEFLATE 熵编码的“雪崩效应”

`.apk`、`.ipa`、`.jar`、`.docx`、`.whl` 本质上全都是 **ZIP 压缩归档**，内部各个条目大多经过 **DEFLATE（LZ77 + 哈夫曼编码）** 压缩。

假设你在 `classes.dex` 的开头插入了仅仅 **1 个字节**：
1. 原始未压缩文件几乎完全相同（99.99% 重合）；
2. 但当 ZIP 重新压缩 `classes.dex` 时：
   - **LZ77 滑动窗口**中的距离（Distance）和匹配长度发生微小变化；
   - **动态哈夫曼树（Dynamic Huffman Tree）**根据字符频率重新构建，每个符号对应的变长比特码全部重分配；
   - 由于哈夫曼编码是**比特级紧密拼接**的，哪怕前面多出 **1 bit**，后面几千万字节的字节边界全部错位！
3. 结果：未压缩前差异只有 **0.01%**，经过 ZIP 压缩后，两个 `.apk` 在二进制层面的差异飙升到 **90% 以上**！任何字节级差分器面对两团高熵乱码都无能为力！

```text
未压缩明文对比：
Old classes.dex: [AAAA... (10 MB 完全一致) ...ZZZZ]
New classes.dex: [X | AAAA... (10 MB 完全一致) ...ZZZZ]  --> 差异 1 字节

经过 ZIP (DEFLATE) 压缩后：
Old compressed : 8F 3A 91 C4 0B 72 E5 ...
New compressed : 2D 7C E8 19 F0 41 6B ...                --> 几乎 100% 字节面目全非！
```

---

### 2. 四大破局方案（工业界真实落地方案）

#### 方案 A：解压 → 明文差分 → 客户端确定性重压（Google Play File-by-File / Archive-Patcher / HDiffPatch APK 模式）

```mermaid
flowchart LR
    subgraph Server["服务端"]
        A1["Old.apk"] --> U1["解析 ZIP 结构<br/>逐条目解压为明文"]
        A2["New.apk"] --> U2["解析 ZIP 结构<br/>逐条目解压为明文"]
        U1 --> D["对明文流做 bsdiff / HDiffPatch"]
        U2 --> D
        D --> P["Patch<br/>(附带每个条目的压缩参数元数据)"]
    end

    subgraph Client["客户端"]
        C1["本地 Old.apk"] --> CU["解压为明文"]
        CU --> AP["应用补丁 → 得到 New 明文"]
        P --> AP
        AP --> RC["严格按元数据重压为 New.apk"]
        RC --> V["SHA-256 校验（必须与原签名 APK 100% 位一致！）"]
    end
```

> [!danger] 方案 A 的头号陷阱：重压的“位级确定性（Deterministic Recompression）”！
> Android APK 有 **APK Signature Scheme v2 / v3 / v4 整包数字签名**！
> 如果客户端重压出来的 `New.apk` 与服务端发版的 `New.apk` **差了哪怕 1 个 bit**，Android 系统安装器会直接报 `INSTALL_PARSE_FAILED_NO_CERTIFICATES` 拒绝安装！
>
> 为什么不同机器上的 `zlib` 重压容易差几个 bit？
> - 服务端可能用 JDK `java.util.zip` 或 Google `zopfli` 压缩，客户端用的是系统自带 `zlib` 1.2.11 vs 1.3.1，甚至 ARM 硬件加速版 `zlib-cloudflare` / `zlib-ng` 的匹配启发式策略略有不同！
> - **工业解决方案**：
>   1. 服务端和客户端**静态链接完全一致版本的压缩库**，或者在服务端发版前先用与客户端同源的 `zlib` 做一次**规范化重压**（Google Play 自己掌控签名与打包，因此天然可控）；
>   2. 记录每个 ZIP Entry 的精确 `deflate` 参数（`level`、`windowBits`、`strategy`、`nowrap`），并保留原 ZIP 的时间戳、Extra Field 与目录顺序；
>   3. **HDiffPatch 的 `ApkDiffPatch` 方案**非常巧妙：它直接对已签名的 APK 在解压层做差，针对极少数因压缩器版本差异导致无法 100% 复现的压缩段，自动降级为直接存储原文差异，确保**任意来源的 APK 都能 100% 位级无损还原且保留 V2 签名**！

#### 方案 B：Puffin（Android A/B OTA 的黑科技）—— 比特流级 Deflate 确定性还原

Google 在 Android OTA 系统更新中开发了开源库 **Puffin**：
- 即使 `Old` 和 `New` 是两个完全由未知 zlib/gzip/png 工具压缩出来的黑盒流，Puffin 也能把压缩流逆向解析为 **Puff 流**（明文 + 精确的原始哈夫曼树/块边界记录）；
- 对解出来的明文做 `bsdiff` / `Zucchini`；
- 客户端再用 Puffin 的 **Huff** 引擎按原比特流结构精确重建回**与源压缩文件 1 bit 不差**的 DEFLATE 字节流！
- 彻底解决了“客户端 zlib 版本和服务端不一样导致签名校验失败”的千古难题！

#### 方案 C：从打包源头消灭压缩雪崩（Store 模式 + 4 KB 对齐）

现代 Android（AGP 3.6+ / Android 6.0+）和游戏引擎（Unity AssetBundle / Unreal Pak）普遍采用了一个返璞归真的架构优化：
- **对 `.so` 动态库、`resources.arsc` 或大资源文件，在 APK/Pak 内部采用 `STORED`（不压缩，直接存储）+ 4 KB 页对齐（`zipalign`）**！
- **一举三得**：
  1. 系统可直接 `mmap()` 映射运行 `.so`，启动更快、省去解压后的双份磁盘占用；
  2. 没有了 DEFLATE 屏障，常规 `bsdiff` / `HDiffPatch` / `Zucchini` 可以**直接穿透**获得极致的差分压缩率；
  3. 仅在网络传输环节对生成的 Patch 文件整体做一次 **Zstd / Brotli** 压缩即可，传输体积丝毫不吃亏！

#### 方案 D：非整包差分，改为“包内资源文件级 / 块级差分”

对于 **手游热更新（Unity / Unreal）、Electron 应用、Docker 镜像**，通常不需要强求还原出带整包签名的单个大压缩包：
- 直接维护一份 `manifest.json`（记录每个子文件的路径、大小、SHA-256）；
- 客户端对比本地与远端清单：
  - 未变文件 → 直接跳过；
  - 新增小文件 → 直接下载；
  - 修改的大资源文件（如 200 MB `.pak` / `.bundle`）→ 单独拉取该文件的 `HDiffPatch` 补丁或 FastCDC 缺失块！
- 这是游戏行业与桌面客户端最稳健、维护成本最低的工程架构。

---

## 三、常见二进制格式差分策略速查表

| 目标文件类型 | 原始字节差分效果 | 推荐工程方案 |
| :--- | :---: | :--- |
| **原生可执行文件**（`.exe` / `.dll` / `.so` / Mach-O） | 良好（`HDiffPatch` / `bsdiff` 可达 5%–15%） | 常规用 **`HDiffPatch + Zstd`**；超大规模客户端追求极致用 **`Zucchini`** |
| **Android APK / AAB** | ❌ 极差（DEFLATE 雪崩） | **`ApkDiffPatch`（HDiffPatch）** / **Google Play File-by-File（Archive-Patcher）**；`.so` 开启 `STORED` |
| **游戏资源包**（`.pak` / AssetBundle） | 取决于内部是否整块压缩 | 内部按独立 Chunk 压缩（如每 64 KB 单独 LZ4/Zstd 压缩，避免跨块雪崩）+ **`HDiffPatch` / FastCDC** |
| **虚拟机 / 系统固件镜像**（`.img` / ext4 / SquashFS） | 良好（但文件极大） | **`xdelta3`** / **`HDiffPatch -s` 流式模式** / Android **`update_engine`（块级 + Puffin）** |
| **SQLite 数据库 / 词典 / 模型权重** | 良好（若页排布稳定） | **`HDiffPatch`** 或 **`xdelta3`**；若量化/权重整体重排则考虑按 Tensor/表粒度切分 |

---

## 四、本篇小结

1. **可执行文件的指针漂移**让字节级差分遇到瓶颈；**Courgette** 通过完整反汇编 + Label 符号化把补丁再砍 5–10 倍，而新一代 **Zucchini** 通过轻量“引用感知 + 等价块预测”以极低内存实现了跨架构工业级落地。
2. **压缩包的 DEFLATE 雪崩**会让 1 字节修改演变成 90%+ 密文变动；破局关键是**解压明文差分 + 确定性重压（Puffin / ApkDiffPatch）**，或从源头采用 **内部非压缩/分块独立压缩 + 传输层统一压缩**。

理论已经全部打通！下一篇，我们卷起袖子，**用零依赖的现代 C++17 从零手写一个真正能跑、带近似匹配与防越界安全防护的二进制差分引擎**！ → [[05-minimal-binary-diff-engine-cpp|05-手写最小二进制差分引擎]]
