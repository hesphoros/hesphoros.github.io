---
title: 03 - 主流二进制差分算法深度剖析：bsdiff、xdelta3、HDiffPatch 与 Zstd
aliases:
  - 03-主流二进制差分算法深度剖析：bsdiff、xdelta3、HDiffPatch 与 Zstd
aliases:
  - 主流二进制差分算法对比
  - bsdiff xdelta3 HDiffPatch 原理
  - VCDIFF 与 Zstd Patch
tags:
  - binary-diff
  - bsdiff
  - xdelta3
  - vcdiff
  - hdiffpatch
  - zstd
  - rsync
  - rfc3284
domain: cs-fundamentals
topic: binary-diff
order: 3
status: completed
rfc:
  - RFC 3284
related:
  - "[[01-cs-fundamentals/binary-diff/00-moc]]"
  - "[[01-core-concepts-and-intuition]]"
  - "[[02-algorithm-foundations-rolling-hash-suffix-array]]"
  - "[[04-executable-diff-courgette-zucchini-and-archives]]"
  - "[[05-minimal-binary-diff-engine-cpp]]"
created: 2026-12-30
updated: 2026-12-31
---

# 03 - 主流二进制差分算法深度剖析：bsdiff、xdelta3、HDiffPatch 与 Zstd

> [!abstract] 核心概要
> 理解了 [[02-algorithm-foundations-rolling-hash-suffix-array|滚动哈希与后缀数组]] 后，我们正式拆解工业界最著名的五大二进制差分方案：**bsdiff/bspatch（经典可执行文件王者）**、**xdelta3 / VCDIFF（RFC 3284 国际标准与大文件流式代表）**、**HDiffPatch（现代 O(1) 内存全能王者）**、**Zstd `--patch-from`（极速字典差分）** 以及 **Rsync / FastCDC（网络交互与内容分块同步）**，并给出清晰的技术选型决策树。

所属模块：[[01-cs-fundamentals/binary-diff/00-moc|二进制差分更新知识体系MOC]] | 上一篇：[[02-algorithm-foundations-rolling-hash-suffix-array|02-底层算法基石]] | 下一篇：[[04-executable-diff-courgette-zucchini-and-archives|04-可执行文件指令级差分与压缩包差分]]

---

## 一、bsdiff / bspatch（Colin Percival, 2003）

`bsdiff` 是二进制差分领域的开山里程碑。作者 Colin Percival 为 FreeBSD 安全更新设计它时，敏锐地抓住了可执行文件的**指针漂移**特征，提出了**近似匹配 + 三流分离 + 二次压缩**架构。

### 1. 核心算法四步走

1. **构建后缀数组**：对 `Old` 构建后缀数组 `I`（原版用 `qsufsort`，现代魔改版多用 `divsufsort`）。
2. **寻找近似匹配锚点（Approximate Matching）**：
   - 在 `New` 上维护当前扫描指针 `scan`，不断在后缀数组上二分搜索当前后缀在 `Old` 中的最长精确匹配。
   - **关键直觉**：如果直接要求全精确匹配，遇到一处 4 字节指针偏移就断开了。因此 `bsdiff` 设定一个**容忍阈值（默认 8 字节）**：只要在局部窗口里 `匹配字节数 - 不匹配字节数 > 8`，就认为当前这段 `New` 依然和 `Old` 处于同一块“漂移后的相似区域”，继续顺着往后走，直到失配超过阈值才停止！
3. **前后双向微调边界（Forward & Backward Extension）**：
   - 确定上一个锚点 `lastscan` 和新锚点 `scan` 后，在两者夹着的间隙中：
     - 从上一个锚点往后尽量多做“近似延伸”（找得分最高点 `lenf`）；
     - 从当前锚点往前尽量多做“近似延伸”（找得分最高点 `lenb`）；
     - 若前后延伸发生重叠，按匹配得分切出最优分界点；
     - 剩下的既不沾前也不沾后的纯新增孤岛，归入 `Extra` 流！
4. **输出三条独立数据流**：
   - **Control 流**：每轮输出 3 个 64 位有符号整数 `(x, y, z)`：
     - `x` (`diff_len`)：从 `Diff` 流读 `x` 字节，与 `Old` 当前位置逐字节相加写到 `New`；
     - `y` (`extra_len`)：从 `Extra` 流原样拷贝 `y` 字节写到 `New`；
     - `z` (`seek_offset`)：把 `Old` 文件读取指针相对移动 `z` 字节（可正可负！）。
   - **Diff 流**：存入 `x` 个残差字节 `(New[i] - Old[j]) & 0xFF`。
   - **Extra 流**：存入 `y` 个纯新增字节。

### 2. `BSDIFF40` 补丁文件二进制格式

```text
+-------------------------------------------------------------------+
| 0..7   (8 bytes) : Magic Header = "BSDIFF40"                      |
| 8..15  (8 bytes) : ctrl_block_len  (压缩后的 Control 块字节数)      |
| 16..23 (8 bytes) : diff_block_len  (压缩后的 Diff 块字节数)         |
| 24..31 (8 bytes) : new_file_size   (还原后的 New 文件总长度)        |
+-------------------------------------------------------------------+
| Compressed Control Block  (bzip2 压缩的三元组 (x, y, z) 序列)       |
+-------------------------------------------------------------------+
| Compressed Diff Block     (bzip2 压缩的逐字节残差流)                 |
+-------------------------------------------------------------------+
| Compressed Extra Block    (bzip2 压缩的纯新增字节流)                 |
+-------------------------------------------------------------------+
```

> [!note] 为什么三条流分别独立压缩，而不是合在一起压缩？
> 因为三者的**统计分布完全不同**：Control 流是规则整数、Diff 流是海量 `0x00` 和固定漂移常数、Extra 流是高熵新增数据。分开压缩可以让压缩器的统计模型各自收敛到最优状态，避免互相干扰上下文！

### 3. `bspatch` 还原逻辑（极其简洁！）

```c
// bspatch 核心主循环伪代码（省略边界防溢出校验，完整安全版见 05 篇）
while (newpos < newsize) {
    // 1. 从 Control 流读出三元组 (x, y, z)
    read_ctrl(&x, &y, &z);

    // 2. 应用 Diff 段：先读 x 字节残差，再加上 Old 对应字节
    read_diff(newbuf + newpos, x);
    for (int64_t i = 0; i < x; i++) {
        if (oldpos + i >= 0 && oldpos + i < oldsize)
            newbuf[newpos + i] += oldbuf[oldpos + i]; // uint8_t 自动 mod 256
    }
    newpos += x;
    oldpos += x;

    // 3. 应用 Extra 段：直接抄 y 字节纯新增数据
    read_extra(newbuf + newpos, y);
    newpos += y;

    // 4. 移动 Old 指针（可往前跳，也可往回跳！）
    oldpos += z;
}
```

### 4. `bsdiff` 的致命软肋（内存杀手）

- **服务端 `bsdiff` 峰值内存**：约 **`17 * old_size`**（`old` + `new` + 64 位后缀数组 `I` + 反向数组 `V` + 缓冲区）。1 GB 的游戏资源包生成差分要吃掉 **17 GB 内存**！
- **客户端 `bspatch` 峰值内存**：原版实现把整个 `Old` 和整个 `New` 一次性 `malloc` 进内存，消耗 **`old_size + new_size`**！在移动端或嵌入式设备上，给 300 MB APK 打补丁直接触发 **OOM Killer**！
- **bzip2 解压慢**：单核解压速度仅约 10–20 MB/s，远逊于 Zstd。

---

## 二、xdelta3 与 VCDIFF（RFC 3284 国际标准）

**VCDIFF（Generic Differencing and Compression Data Format）** 是由 David Korn 与 Kiem-Phong Vo 提出并标准化的 IETF RFC 3284 通用差分格式，`xdelta3` 是其最著名的开源 C 语言实现。

### 1. VCDIFF 三大指令与地址缓存黑科技

VCDIFF 不使用 `bsdiff` 的 `DIFF` 残差流，而是回归经典的 **`COPY / ADD / RUN`** 三指令集：
- **`ADD(size, data)`**：直接输出 `size` 个新字节；
- **`COPY(size, addr)`**：从字典窗口（旧文件窗口 + 当前已生成的目标窗口！）复制 `size` 字节；
  - 注意：`COPY` 不仅可以引用 `Old`，**还可以引用 `New` 刚刚已经还原出来的前文**——也就是说，VCDIFF 天然把**跨文件差分**与 **LZ77 单文件内压缩**合二为一了！
- **`RUN(size, byte)`**：重复输出同一个字节 `byte` 共 `size` 次（类似 RLE）。

**地址缓存（Address Cache）**：为了把 `COPY` 指令里的 `addr` 压缩到极致，RFC 3284 规定了两种缓存模式：
- **Near Cache（默认 4 槽）**：缓存最近用到的地址，只需编码相对小差值；
- **Same Cache（默认 3 × 256 槽）**：把高频跳转地址按取模映射成单字节索引，1 字节即可编码 32 位地址！

### 2. 滑动窗口架构：轻松处理几十 GB 大文件

`xdelta3` 将 `New` 切分成固定大小的 **Target Window**（默认 8 MB），每个 Target Window 对应 `Old` 中对齐的一段 **Source Window**（默认 64 MB），并用双层哈希表（Small Match + Large Match 滚动哈希）做匹配：

```text
Old File: [ .... |====== Source Window (64 MB) ======| .... ]
                         |  仅在窗口内建滚动哈希索引
                         v
New File: [ .... |== Target Window (8 MB) ==| .... ]
```

- ✅ **内存常数级可控**：无论文件是 100 MB 还是 **50 GB 的虚拟机镜像 / 数据库快照**，`xdelta3` 编码和解码都只需固定几十 MB 内存！
- ✅ **极速**：比原版 `bsdiff` 快一个数量级，支持原生管道流式处理（`stdin → stdout`）。
- ⚠️ **短板**：
  1. 无 `DIFF` 残差流，对存在大量指针漂移的可执行文件（`.exe` / `.so`），补丁体积通常比 `bsdiff` 大 **20%–50%**；
  2. 如果某段数据在 `Old` 和 `New` 中跨度超过了 Source Window 大小（如移动了 200 MB），窗口匹配就会“失明”。

---

## 三、HDiffPatch（housisong）：现代工业级全能王者

[HDiffPatch](https://github.com/sisong/HDiffPatch) 是目前国内和国际工程界（广泛用于手游热更、桌面客户端、Android/iOS、IoT 固件）综合实力最强的现代 C/C++ 差分库。

### 1. 为什么它能同时做到“补丁比 bsdiff 更小”且“还原内存 O(1)”？

`HDiffPatch` 博采众长，彻底修复了 `bsdiff` 的全部历史遗留痛点：

| 优化维度 | 原版 `bsdiff` | `HDiffPatch` 的革命性改进 |
| :--- | :--- | :--- |
| **匹配模型** | `diff` + `extra` + `ctrl` | 同样采用 `cover(oldPos, newPos, length)` + **残差流 `sub_diff`** + 新增流 `new_data`，但对 `cover` 进行了**合并优化**与**紧凑变长整数编码（VLQ）**，补丁体积常比 `bsdiff` 还小 5%–15% |
| **客户端还原内存** | **$O(n + m)$**（全量读入 RAM） | **严格 $O(1)$ 流式内存**！`hpatchz` 只需外部传入一块极小的缓存区（嵌入式 MCU 上甚至低至 **几十 KB**，PC/手机端一般 256 KB–4 MB），通过随机读回调按需读 `Old`、顺序写 `New` |
| **服务端建索引内存** | `17n`（动辄数十 GB） | 结合 `libdivsufsort` 与**流式分块后缀/哈希模式（`-s` 参数）**，几十 GB 文件也能在有限内存下高速生成补丁，并支持**多线程并行** |
| **二次压缩插件化** | 写死 bzip2（慢） | 压缩器完全解耦：支持 **zlib / zstd / lzma2 / bzip2 / brotli** 或自定义回调，推荐 `hdiffz -c-zstd-21-24` |
| **生态扩展能力** | 仅支持单文件 | 原生支持**目录级差分（DirDiff）**、**APK / ZIP 透明重压差分（ApkDiffPatch）**、**单文件流式合并** |

> [!tip] 为什么 `hpatchz` 能做到 $O(1)$ 内存，而原版 `bspatch` 不行？
> 注意 `bspatch` 在逻辑上其实也不需要把 `New` 全放进内存（因为 `New` 是严格顺序写入的），而 `Old` 虽然有 `oldpos += z` 的随机跳转，但只要给 `Old` 套一层带 LRU/预读缓冲的 `pread()` 随机读流接口，就根本不需要 `malloc(oldsize)`！`HDiffPatch` 从二进制格式设计之初就把所有流封装为可交错流式读取的块结构，连 `patch` 文件本身都无需全量加载到内存。

---

## 四、Zstd `--patch-from`：把旧文件当作外部字典

Meta 开源的 **Zstandard (Zstd)** 是现代压缩算法的标杆。它内置了一个极其实用却常被忽略的功能——**字典差分模式**：

```bash
# 生成补丁（把 old.bin 作为外部字典压缩 new.bin）
zstd --patch-from=old.bin --long=31 -19 new.bin -o update.zst.patch

# 还原新文件
zstd -d --patch-from=old.bin update.zst.patch -o new_restored.bin
```

### 工作原理与优缺点
- **原理**：把整个 `Old` 文件作为 Zstd 的 **Raw Content Dictionary（前缀字典）**，开启 `--long`（长距离匹配，最大窗口可达 2 GB）后，Zstd 内部用高速滚动哈希把 `New` 与 `Old` 做 LZ77 匹配，再直接通过 **FSE（Finite State Entropy，tANS 变体）** 熵编码输出。
- **优点**：
  - **无需引入额外差分库**：如果项目里已经集成了 `libzstd`，零额外依赖即可获得差分能力！
  - **解压速度快到离谱**：客户端还原吞吐轻松 **500 MB/s ~ 1 GB/s**。
- **局限**：
  - 没有 `bsdiff / HDiffPatch` 的模 256 残差流，因此对**编译产物（ELF/PE）**的补丁率弱于 `HDiffPatch` / `bsdiff`；
  - 还原端需要把字典窗口（通常受限于 `--long` 大小，或完整 `Old`）加载进内存，不适合内存只有几 MB 的嵌入式设备。

---

## 五、Rsync 与 FastCDC（Content-Defined Chunking）

上面四种算法都属于**“离线生成静态补丁”**（服务端同时持有 `Old` 和 `New`）。但如果服务端**根本不知道客户端本地文件是什么版本**，或者文件分布在不同机器上同步呢？这就需要**网络交互式差分**与**内容定义分块（CDC）**。

### 1. Rsync 算法（两级校验和）
1. 接收端把本地旧文件切成固定大小 $B$ 字节的块，为每块计算：
   - **弱滚动校验和**（Adler-32 变体，计算极快）；
   - **强校验和**（MD4/MD5/XXH128，防碰撞）；
   然后把这份极小的“块指纹表”发给发送端。
2. 发送端用滚动哈希逐字节扫描新文件：
   - 如果当前窗口命中弱校验表，再算强校验二次确认；
   - 确认命中 → 只需发送“复用第 `k` 块”的编号；
   - 未命中 → 发送字面字节，窗口右移 1 字节。

### 2. FastCDC（内容定义分块）—— 解决“固定分块移位失效”
固定大小分块（每 64 KB 切一刀）有一个致命缺陷：在文件开头插入 **1 个字节**，后面所有块的切分边界全部错位 1 字节，导致 **100% 的块哈希全部失效**！

**CDC（Content-Defined Chunking）** 的天才思想是：**不按固定字节数切块，而是由文件内容本身决定切分点！**
- 用 **Gear / Rabin 滚动哈希** 滑过文件流，每当 `hash(window) & MASK == 0` 时就落刀切块（通过控制 `MASK` 中 `1` 的位数控制平均块大小，如 16 KB 或 64 KB）；
- 这样，哪怕文件开头插入 100 字节，**最多只影响第一个块**，后续一旦滑到原来的特征字节序列，就会在**完全相同的相对位置重新对齐切刀**！

```text
固定分块（开头插入 1 字节后，全部块错位失效）：
Old: |  Block 1  |  Block 2  |  Block 3  |  Block 4  |
New: |+  Block 1'|  Block 2' |  Block 3' |  Block 4' |  <-- 全部不匹配！

内容定义分块 CDC（特征指纹自动重对齐）：
Old: |  Chunk A (★) |   Chunk B (★)   | Chunk C (★) |
New: |+ Chunk A'(★) |   Chunk B (★)   | Chunk C (★) |  <-- Chunk B / C 完美命中！
```

- **典型工业应用**：**Steam 游戏增量更新**（客户端只需按清单下载缺失的 Chunk，彻底消灭 $N \times M$ 版本矩阵爆炸！）、**casync / desync**、**BorgBackup / Restic**、**网盘秒传与对象存储去重**。

---

## 六、五大算法横向对比与工程选型决策树

### 1. 多维能力对比矩阵

| 维度 | `bsdiff` (原版) | `xdelta3` (VCDIFF) | `HDiffPatch` | `Zstd --patch-from` | `FastCDC / Chunking` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **核心索引** | 后缀数组 (`qsufsort`) | 滑动窗口滚动哈希 | `divsufsort` / 流式索引 | 外部字典 + LZ77 哈希 | Gear/Rabin 滚动指纹 |
| **是否支持残差 (`DIFF`)** | ✅ 是 | ❌ 否（仅 COPY/ADD/RUN） | ✅ 是 | ❌ 否 | ❌ 否（块级复用） |
| **可执行文件补丁率** | ⭐⭐⭐⭐ 极小 | ⭐⭐⭐ 良好 | ⭐⭐⭐⭐⭐ **极小（最优之一）** | ⭐⭐⭐ 良好 | ⭐⭐ 一般（受限于块粒度） |
| **客户端还原内存** | ❌ $O(n+m)$（高） | ✅ 常数级（窗口大小） | ✅ **$O(1)$（低至 KB 级）** | ⚠️ 窗口/字典大小 | ✅ 常数级（单块大小） |
| **客户端还原速度** | 慢（bzip2 拖累） | 快 | **很快**（配 Zstd） | **极快** | 极快（并发 HTTP 拉块） |
| **大文件支持（>4 GB）** | ❌ 差（内存爆炸） | ✅ 优秀 | ✅ 优秀（支持流式模式） | ⚠️ 受字典窗口限制 | ✅ **极其优秀** |
| **跨任意旧版本升级** | 需为每对 `(Old, New)` 建补丁 | 需为每对 `(Old, New)` 建补丁 | 需为每对 `(Old, New)` 建补丁 | 需为每对 `(Old, New)` 建补丁 | ✅ **天然免版本矩阵** |

### 2. 工程选型决策树

```mermaid
flowchart TD
    Start["需要做二进制增量更新"] --> Q1{"客户端版本极度碎片化<br/>或单包超过数 GB（如 3A 游戏/镜像）?"}
    Q1 -- "是" --> A1["首选 FastCDC / 块级分发<br/>(参考 Steam / casync / desync)<br/>彻底避免 N² 补丁矩阵"]
    Q1 -- "否" --> Q2{"更新目标是大型原生可执行程序<br/>且对极致压缩率有强诉求（如浏览器）?"}
    Q2 -- "是" --> A2["进阶选用指令级差分<br/>Zucchini / Courgette<br/>(详见 04 篇)"]
    Q2 -- "否" --> Q3{"常规客户端 / App / 手游 / 嵌入式 OTA<br/>兼顾小补丁 + 低内存 + 高速还原?"}
    Q3 -- "是" --> A3["强烈首选 HDiffPatch (+ Zstd/LZMA2)<br/>O(1) 内存 · 支持目录与 APK 差分"]
    Q3 -- "否" --> Q4{"已有 libzstd 且追求零依赖/极速<br/>或需符合 RFC 3284 流式标准?"}
    Q4 -- "零依赖极速" --> A4["选用 zstd --patch-from"]
    Q4 -- "RFC标准/流式管道" --> A5["选用 xdelta3 (VCDIFF)"]
```

---

## 七、本篇小结

- **`bsdiff`** 奠定了“后缀数组 + 近似匹配 + 三流残差”的理论经典，但受困于原版内存开销和 bzip2 速度。
- **`xdelta3 (VCDIFF)`** 以 RFC 3284 标准和滑动窗口设计在大文件流式场景经久不衰。
- **`HDiffPatch`** 是现代工程落地的万金油，把极小补丁、$O(1)$ 还原内存、可插拔 Zstd/LZMA2、多线程与目录/APK 支持集于一身。
- **`FastCDC`** 则跳出了“单补丁文件”框架，用内容定义分块直接化解了超大资源与海量历史版本的组合爆炸。

但是，当你真正把这些算法扔到 **Chrome 二进制程序** 或 **Android APK / ZIP 压缩包** 上时，会立刻撞上两堵意想不到的硬墙！下一篇带你直击深水区 → [[04-executable-diff-courgette-zucchini-and-archives|04-可执行文件指令级差分与压缩包差分]]
