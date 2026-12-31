---
title: UTF-16BE、UTF-16LE、UTF-16 与 BOM 字节序深度解析
aliases:
  - utf16BE UTF16LE等
aliases:
  - UTF-16BE与UTF-16LE
  - BOM字节序
  - Endianness与BOM
tags:
  - character-encoding
  - utf-16
  - bom
  - endianness
  - unicode
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[01-encoding-fundamentals]]"
  - "[[11-iconv-cpp-raii-wrapper]]"
  - "[[10-transcoding-and-library-selection]]"
created: 2026-03-02
updated: 2026-12-31
---

# UTF-16BE、UTF-16LE、UTF-16 与 BOM 字节序深度解析

> [!abstract] 核心概要
> 与按单字节序列工作的 UTF-8 不同，**UTF-16**（16-bit 码元）与 **UTF-32**（32-bit 码元）的每个基本编码单元跨越多个字节，因此必须明确**字节序（Endianness：Big-Endian 大端 vs Little-Endian 小端）**。本文依据 **RFC 2781** 系统梳理 `UTF-16BE`、`UTF-16LE`、无后缀 `UTF-16` 及 **BOM（Byte Order Mark）** 的判定规范与工程陷阱。

所属目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | 核心原理：[[06-unicode-and-utf-encodings|Unicode]] | 总纲：[[01-encoding-fundamentals|编码基础知识]]

---

## 一、大端（BE）vs 小端（LE）字节布局对照

以三个典型字符在 UTF-16 中的实际存储字节为例（其中 `😀` 拆分为高代理 `0xD83D` + 低代理 `0xDE00`，详见 [[06-unicode-and-utf-encodings#三、UTF-16、代理对（Surrogate Pairs）与 UCS-2 的本质区别|Unicode]]）：

| 字符 | Unicode 码点 | 16-bit 码元序列 | **UTF-16BE（高位在前）** | **UTF-16LE（低位在前）** |
| :---: | :---: | :--- | :--- | :--- |
| `A` | `U+0041` | `0x0041` | `00 41` | `41 00` |
| `中` | `U+4E2D` | `0x4E2D` | `4E 2D` | `2D 4E` |
| `😀` | `U+1F600` | `0xD83D` `0xDE00` | `D8 3D DE 00` | `3D D8 00 DE` |

> [!tip] 观察代理对的端序翻转
> `😀` 在 UTF-16LE 中是 `3D D8 00 DE`（**每个 16-bit 码元内部高低字节翻转**，而不是把 4 个字节整体倒序！高代理依然排在低代理之前）。

---

## 二、三种 UTF-16 命名与 RFC 2781 规范差异

### 1. UTF-16BE（Big-Endian，大端序）
- **字节顺序**：高位字节在前，低位字节在后（如 `中` `U+4E2D` → `4E 2D`），与网络字节序一致。
- **BOM 规定**：**不应包含 BOM**。按 RFC 2781，若 `UTF-16BE` 数据流开头出现 `FE FF`，解析器不得将其当作 BOM 丢弃，而必须视作真实字符 **零宽不换行空格 `U+FEFF`（ZWNBSP）**。
- **常见场景**：网络协议、Java `DataOutputStream.writeChars`、明确约定大端序的二进制格式。

### 2. UTF-16LE（Little-Endian，小端序）
- **字节顺序**：低位字节在前，高位字节在后（如 `中` `U+4E2D` → `2D 4E`）。
- **BOM 规定**：**不应包含 BOM**（同理，若开头出现 `FF FE` 会被当作正文字符处理）。
- **常见场景**：**Windows 操作系统 API（`wchar_t` / `LPWSTR`）**、x86/ARM 平台小端内存布局、NTFS 文件名、SMB 协议。

### 3. UTF-16（无后缀，动态端序）
- **字节顺序**：通过数据流开头的 **BOM 标记动态决定**：
  - 开头为 `FE FF` → 剥离 BOM，后续按 **UTF-16BE** 解析；
  - 开头为 `FF FE` → 剥离 BOM，后续按 **UTF-16LE** 解析；
  - **若无 BOM** → RFC 2781 规定默认按 **UTF-16BE（大端序）** 解析！
- **常见场景**：跨平台文本文件交换（但现代场景更推荐无 BOM 的 **UTF-8**）。

---

## 三、全编码 BOM 魔数速查与前缀冲突陷阱

BOM 的 Unicode 码点是 **`U+FEFF`**（巧合的是其字节反转值 `U+FFFE` 被 Unicode 永久定义为**非字符 Noncharacter**，因此读取到 `FF FE` 即可唯一反推“端序反了”）：

| 编码 | 文件开头 BOM 字节 | 是否推荐带 BOM | 关键说明 |
| :--- | :--- | :---: | :--- |
| **UTF-8** | `EF BB BF` | ❌ 不推荐 | UTF-8 无字节序问题；加 BOM 会破坏 Linux Shebang、JSON 解析与 HTTP 头部 |
| **UTF-16BE** | `FE FF` | 仅无后缀 `UTF-16` 需要 | 显式声明 `UTF-16BE` 时不应带 BOM |
| **UTF-16LE** | `FF FE` | 仅无后缀 `UTF-16` 需要 | ⚠️ **注意与 UTF-32LE 前 2 字节冲突！** |
| **UTF-32BE** | `00 00 FE FF` | 极少使用 | 4 字节魔数 |
| **UTF-32LE** | `FF FE 00 00` | 极少使用 | 前 2 字节也是 `FF FE`！探测 BOM 时必须**先检查 4 字节 UTF-32LE，再检查 2 字节 UTF-16LE** |

```mermaid
flowchart TD
    Start["读取文件前 4 字节"] --> C1{"前 4 字节 == FF FE 00 00 ?"}
    C1 -- 是 --> U32LE["UTF-32LE (先判 4 字节防误判!)"]
    C1 -- 否 --> C2{"前 4 字节 == 00 00 FE FF ?"}
    C2 -- 是 --> U32BE["UTF-32BE"]
    C2 -- 否 --> C3{"前 3 字节 == EF BB BF ?"}
    C3 -- 是 --> U8["UTF-8 with BOM"]
    C3 -- 否 --> C4{"前 2 字节 == FF FE ?"}
    C4 -- 是 --> U16LE["UTF-16LE"]
    C4 -- 否 --> C5{"前 2 字节 == FE FF ?"}
    C5 -- 是 --> U16BE["UTF-16BE"]
    C5 -- 否 --> NoBOM["无 BOM（默认按 UTF-8 校验）"]
```

---

## 四、工程实战陷阱（`iconv` / 跨平台）

1. **`iconv` 指定 `"UTF-16"` vs `"UTF-16LE"` 的巨大区别**：
   - 调用 `iconv_open("UTF-16", "UTF-8")` 转换字符串时，`iconv` 会**自动在输出开头插入 2 字节 BOM**！如果你把输出直接传给期望纯 UTF-16LE 的 Windows API（如 `CreateFileW`），文件名最前面会多出一个不可见的 `\uFEFF`，导致路径莫名其妙打不开！
   - **正确做法**：在 `iconv` 或 `UniConv` 中，面向内存与 API 转换务必显式指定 **`"UTF-16LE"`** 或 **`"UTF-16BE"`**（不额外注入 BOM）。
2. **UTF-16 含大量 `0x00` 字节**：
   - 纯英文 `A` 编码为 `41 00`，绝不能对 UTF-16 数据调用 `strlen()`、`strcpy()` 等单字节 C 字符串函数，否则第一个字节就会被截断。

---

## 知识关联

- Unicode 码点、代理对与 UTF-8/16/32 全景：[[06-unicode-and-utf-encodings|Unicode]]
- 跨平台转码实践：[[11-iconv-cpp-raii-wrapper|iconv]] | [[10-transcoding-and-library-selection|常见编码简介]]
- 返回目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]]
