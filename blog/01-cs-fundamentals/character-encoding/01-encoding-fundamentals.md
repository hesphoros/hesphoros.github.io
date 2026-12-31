---
title: 编码基础知识
aliases:
  - 编码基础知识
aliases:
  - 字符编码基础
  - Character Encoding Basics
tags:
  - character-encoding
  - fundamentals
  - utf-8
  - unicode
  - ascii
  - gbk
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[02-ascii-table]]"
  - "[[03-ascii-and-non-ascii-evolution]]"
  - "[[04-gb2312-gbk-gb18030]]"
  - "[[05-chinese-encodings-gbk-big5]]"
  - "[[07-utf16-endianness-and-bom]]"
  - "[[10-transcoding-and-library-selection]]"
  - "[[09-cpp-string-literals-and-char8t]]"
  - "[[08-execution-character-set]]"
  - "[[11-iconv-cpp-raii-wrapper]]"
  - "[[01-url-structure]]"
  - "[[06-data-formats-json-form-multipart]]"
created: 2026-03-01
updated: 2026-12-31
---

# 编码基础知识

> [!abstract] 核心概要
> **字符编码（Character Encoding）** 是用约定规则将人类可读的字符（汉字、英文、符号、Emoji）映射为计算机可存储和传输的**字节序列**的过程。理解字符集、编码方案与传输编码三层边界，是彻底根治跨平台乱码、数据库截断以及 HTTP/API 编解码问题的底层基石。

所属目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | 推荐下篇：[[06-unicode-and-utf-encodings|Unicode]]

---

## 一、核心概念分层：字符集、字符编码与传输编码

工程中常把“字符集”和“编码”混为一谈，其实从字符到网络报文跨越了 **三个清晰层次**：

```mermaid
flowchart LR
    C["抽象字符<br/>'中'"] -->|"1. 字符集 (CCS)<br/>分配唯一编号"| CP["Unicode 码点<br/>U+4E2D"]
    CP -->|"2. 字符编码方案 (CES)<br/>编码为字节流"| B["UTF-8 字节序列<br/>0xE4 0xB8 0xAD"]
    B -->|"3. 传输编码 (Transfer Encoding)<br/>适配文本/URL 信道"| T["URL 百分号编码: %E4%B8%AD<br/>Base64: 5Lit"]
```

| 层次 | 英文术语 | 解决的问题 | 典型例子 |
| :--- | :--- | :--- | :--- |
| **字符集 / 编码字符集** | Coded Character Set (CCS) | 收录哪些字符，并为每个字符分配唯一整数编号（码点） | Unicode（详见 [[06-unicode-and-utf-encodings|Unicode]]）、ASCII |
| **字符编码方案** | Character Encoding Scheme (CES) | 如何把整数编号序列化为实际存储的字节（1~4 字节、大小端） | UTF-8、UTF-16 LE/BE、UTF-32、GBK |
| **传输编码** | Transfer / Content Encoding | 在只允许 ASCII 或特定安全字符的协议通道中安全传递任意字节 | URL 百分号编码（`%XX`）、Base64、Punycode |

> [!tip] 一句话辨析
> **Unicode 是“字典编号表”，UTF-8 是“把编号写成字节的方法”，`%E4%B8%AD` 和 Base64 是“把字节套壳成纯 ASCII 发到网上的方法”。**

---

## 二、常见编码方式全景对比

延伸阅读：[[10-transcoding-and-library-selection|常见编码简介]]、[[03-ascii-and-non-ascii-evolution|ASCII与非ASCII编码]]、[[02-ascii-table|ASCII Table]]、[[04-gb2312-gbk-gb18030|GB2312/GBK/GB18030]]、[[05-chinese-encodings-gbk-big5|Chinese编码(GBK等)]]

| 编码                       | 字节宽度                     | 字符覆盖范围                             |  兼容 ASCII  | 核心特点与典型场景                                       |
| :----------------------- | :----------------------- | :--------------------------------- | :--------: | :---------------------------------------------- |
| **ASCII**                | 定长 1 字节（实际用 7 bit，0–127） | 英文大小写、数字、基础标点、控制符（共 128 个）         |    ✅ 自身    | 几乎所有现代编码的共同基石；无法表示中文等非拉丁字符                      |
| **ISO-8859-1 (Latin-1)** | 定长 1 字节（0–255）           | 西欧语言与符号（共 256 个）                   |    ✅ 是     | HTTP/1.1 早期默认文本编码，但无法表示中日韩字符                    |
| **GB2312**               | 1 或 2 字节                 | 约 6763 个简体汉字 + 符号                  |    ✅ 是     | 中国大陆早期国家标准，缺生僻字与繁体字                             |
| **GBK**                  | 1 或 2 字节                 | 约 2.1 万汉字（含繁体、部分生僻字）               |    ✅ 是     | 向下兼容 GB2312，历史上 Windows 中文版默认 ANSI 代码页（CP936）   |
| **GB18030**              | 1 / 2 / 4 字节             | 覆盖全部 Unicode 码点（强制国标）              |    ✅ 是     | 向下兼容 GBK / GB2312，金融政务系统常见合规要求                  |
| **BIG5**                 | 1 或 2 字节                 | 繁体中文（约 1.3 万字）                     |    ✅ 是     | 中国台湾、香港地区传统编码                                   |
| **UTF-8**                | 变长 1–4 字节                | 全部 Unicode（英文 1B，常用汉字 3B，Emoji 4B） | ✅ **完全兼容** | **互联网、Linux/macOS、JSON、现代 API 绝对首选**，无字节序问题     |
| **UTF-16**               | 变长 2 或 4 字节              | 全部 Unicode（BMP 2B，辅助平面代理对 4B）      |   ❌ 不兼容    | Windows API、Java、JavaScript、C# 内存内部常用；分 LE / BE |
| **UTF-32**               | 定长 4 字节                  | 全部 Unicode                         |   ❌ 不兼容    | 索引 O(1) 最简单，但内存占用翻倍，多见于 Linux `wchar_t` 内部处理    |

### 同一字符在不同编码下的字节对比

以 `A`（ASCII）、`中`（常用汉字，BMP）、`😀`（Emoji，辅助平面）为例：

|  字符  | Unicode 码点 | ASCII | GBK     | UTF-8         | UTF-16LE      | UTF-16BE      | UTF-32BE      | URL 百分号编码（UTF-8） |
| :--: | :--------: | :---- | :------ | :------------ | :------------ | :------------ | :------------ | :--------------- |
| `A`  |  `U+0041`  | `41`  | `41`    | `41`          | `41 00`       | `00 41`       | `00 00 00 41` | `A`（或 `%41`）     |
| `中`  |  `U+4E2D`  | ❌ 不支持 | `D6 D0` | `E4 B8 AD`    | `2D 4E`       | `4E 2D`       | `00 00 4E 2D` | `%E4%B8%AD`      |
| `😀` | `U+1F600`  | ❌ 不支持 | ❌ 不支持   | `F0 9F 98 80` | `3D D8 00 DE` | `D8 3D DE 00` | `00 01 F6 00` | `%F0%9F%98%80`   |

> [!info] 注意观察
> 1. 英文 `A` 在 ASCII、GBK、UTF-8 中完全一致（`0x41`），但在 UTF-16 中包含 `0x00` 字节，因此 UTF-16 **不能**直接当作 C 字符串 `char*` 处理。
> 2. 汉字 `中` 在 GBK 占 **2 字节**（`D6 D0`），在 UTF-8 占 **3 字节**（`E4 B8 AD`）。
> 3. Emoji `😀` 在 UTF-8 占 **4 字节**，在 UTF-16 需拆成**代理对**（`D8 3D` + `DE 00`），详见 [[06-unicode-and-utf-encodings#三、UTF-16、代理对（Surrogate Pairs）与 UCS-2 的本质区别|Unicode]]。

---

## 三、字节序（Endianness）与 BOM

对于多字节编码单元（UTF-16、UTF-32），不同 CPU 架构存储高位/低位字节的顺序不同（详见 [[07-utf16-endianness-and-bom|UTF-16BE/LE与BOM]]）：
- **大端序（BE, Big-Endian）**：高位字节在前，符合人类阅读与网络字节序习惯（如 `U+4E2D` → `4E 2D`）。
- **小端序（LE, Little-Endian）**：低位字节在前，x86/ARM 常见内存布局（如 `U+4E2D` → `2D 4E`）。

为了标识文件字节序，Unicode 定义了 **BOM（Byte Order Mark，`U+FEFF`）** 置于文件最开头：

| 编码 | 文件开头 BOM 字节 | 是否推荐带 BOM |
| :--- | :--- | :---: |
| UTF-16 BE | `FE FF` | 视文件格式需要 |
| UTF-16 LE | `FF FE` | Windows 文本文件常见 |
| UTF-32 BE / LE | `00 00 FE FF` / `FF FE 00 00` | 少见 |
| **UTF-8** | `EF BB BF` | ❌ **强烈不推荐（仅 Excel 打开 CSV 时例外）** |

> [!warning] UTF-8 BOM 的常见破坏场景
> UTF-8 按单字节序列工作，**根本不存在字节序问题**。给 UTF-8 文件加上 BOM（Windows 记事本历史行为）会导致：
> - Linux Shell 脚本开头 `#!/bin/bash` 失效（内核看到的是 `\xEF\xBB\xBF#!`）。
> - 严格遵循 RFC 8259 的 JSON 解析器报错（首字符不是 `{` 或 `[`）。
> - PHP / HTTP 响应输出意外前导字节，导致 `Set-Cookie` / Header 发送失败。

---

## 四、什么时候需要“转码”？与乱码诊断指南

### 1. 需要转码 vs 不需要转码

- **需要转码的典型场景**：
  - **跨系统/软件数据交互**：例如旧版 Windows 导出的 GBK 文本传到默认 UTF-8 的 Linux 服务器。
  - **网络传输与 API 交互**：老旧银行/政务接口采用 GBK，而现代上游系统全链路使用 UTF-8。
  - **数据库与日志写入**：客户端连接字符集与表结构字符集不一致。
  - **系统底层 API 调用**：例如在 Windows C++ 程序中，业务层使用 UTF-8，调用 Win32 `W` 系列宽字符 API 前需转为 UTF-16（详见 [[06-unicode-and-utf-encodings#五、C/C++ 与系统级编码转换实战|Unicode]] 与 [[11-iconv-cpp-raii-wrapper|iconv]]）。
- **不需要转码的场景**：
  - **全链路编码统一**：源文件、内存、数据库、网络传输、终端显示全程统一 UTF-8。
  - **纯 ASCII 文本**：绝大多数常用单/变长编码均完全兼容 ASCII。

### 2. 经典乱码（Mojibake）指纹速查表

乱码的本质永远只有一句话：**“用编码 A 写入字节，却用编码 B 解读字节”**。遇到乱码时，观察乱码特征即可秒判根因：

| 看到的乱码样式（以原文 `中文` 为例） | 真实根因 | 是否可无损恢复 |
| :--- | :--- | :---: |
| **`涓枃`**（一堆生僻古汉字） | **UTF-8 字节被误按 GBK 解码**（`E4 B8 AD E6 96 87` 按 2 字节切分） | ✅ 可逆（还原字节后按 UTF-8 重解） |
| **`ä¸­æ–‡`**（拉丁变音符号） | **UTF-8 字节被误按 ISO-8859-1 (Latin-1) 解码** | ✅ 可逆 |
| **``**（菱形问号 `U+FFFD`） | **GBK（或非法字节）被按 UTF-8 解码**，解码器用替换字符 `U+FFFD` 替代非法序列 | ❌ 替换落盘后不可逆 |
| **`????`**（普通 ASCII 问号 `0x3F`） | 源字符在目标字符集中**不存在**（如汉字写入 Latin-1 数据库列），被强行替换为 `?` | ❌ 数据已永久丢失 |
| **`\u4e2d\u6587`** 或 **`%E4%B8%AD`** | **不是乱码！** 分别是 JSON Unicode 转义序列与 URL 百分号编码，尚未反序列化/解码 | ✅ 正常解码即可 |

---

## 五、系统默认编码与代码文件字符串编码

### 1. 常见平台默认编码
- **Linux / macOS**：默认全面 **UTF-8**。
- **Windows**：历史控制台与记事本默认本地代码页（中文版为 GBK / CP936）；Windows 10 1903+ 已支持应用清单启用 UTF-8 代码页，PowerShell 7 / Windows Terminal 趋向 UTF-8。
- **HTML / Web**：现代标准要求 `<meta charset="utf-8">`。
- **Python 3 / Go / Rust / Java (18+) / Node.js**：源文件与字符串默认或原生优先 UTF-8。
- **C / C++**：标准库不强制限定单一编码，强依赖源文件编码、编译器选项与操作系统。

### 2. 代码中字符串字面量编码由什么决定？

详见专项笔记：[[09-cpp-string-literals-and-char8t|字符串字面量]]、[[08-execution-character-set|执行字符集]]。

1. **源文件保存编码（Source Character Set）**：编辑器（VS Code / CLion）保存 `.cpp` / `.py` 文件时使用的编码（强烈建议 UTF-8 without BOM）。
2. **编译器选项（Execution Character Set）**：
   - GCC / Clang：`-finput-charset=UTF-8`（源文件编码）、`-fexec-charset=UTF-8`（编译后可执行文件内字符串字节编码）。
   - MSVC：加上 **`/utf-8`** 编译选项（等价于同时指定源码与执行字符集为 UTF-8），避免中文字符串在 Windows 下默默变成 GBK！
3. **字符串字面量类型**：
   - 普通窄字符串（`std::string` / `const char*`）：本质只是无编码标记的字节数组，取决于运行期如何解释。
   - 宽字符串（`std::wstring` / `wchar_t`）：**跨平台字节数不一致**（Windows 为 2 字节 UTF-16，Linux/macOS 为 4 字节 UTF-32）。
   - C++11+ 显式前缀：`u8"..."`（UTF-8，C++20 起类型为 `const char8_t*`）、`u"..."`（UTF-16 `char16_t`）、`U"..."`（UTF-32 `char32_t`）。

---

## 六、Web / HTTP 与 API 工程中的编码铁律

结合 `HesAPIResearch` 模块中的 HTTP 实战（详见 [[01-url-structure|01-URL结构与组成]] 与 [[06-data-formats-json-form-multipart|06-数据格式与编码]]），接口开发必须守住四条底线：

1. **URL 只允许 ASCII**：路径和 Query 中的中文及保留字符（`&`、`=`、`#`、`?` 等）必须先按 **UTF-8** 转为字节，再做 **百分号编码**（`中` → `%E4%B8%AD`）。特别注意 `application/x-www-form-urlencoded` 将空格编为 `+`，而 RFC 3986 URL 路径使用 `%20`。
2. **JSON 强制 UTF-8（RFC 8259）**：在开放网络中交换的 `application/json` 必须使用 UTF-8 且不带 BOM；其他文本响应应显式声明 `Content-Type: text/plain; charset=utf-8`。
3. **HTTP 首部与中文文件名**：HTTP Header 传统上限 ASCII，文件上传/下载涉及中文文件名时，在 `Content-Disposition` 中使用 RFC 5987 扩展参数：`filename*=UTF-8''%E5%A4%B4%E5%83%8F.png`。
4. **MySQL 必须使用 `utf8mb4`**：MySQL 历史上的 `utf8`（实为 `utf8mb3`）最多只支持 3 字节 UTF-8，**存不了 4 字节的 Emoji 和生僻汉字**！建库建表与连接串必须统一 `utf8mb4`。

---

## 七、工程最佳实践与知识关联

> [!tip] 编码避坑四原则
> 1. **UTF-8 Everywhere**：源码、配置文件、数据库（`utf8mb4`）、HTTP 报文、日志、终端全链路统一 UTF-8（无 BOM）。
> 2. **边界转码原则**：程序内部只流转一种编码（UTF-8），仅在调用外部异构系统（如 Win32 UTF-16 API、老旧 GBK 网关）的 I/O 边界做显式转换。
> 3. **永远显式声明编码**：打开文件（`open(..., encoding="utf-8")`）、发 HTTP 响应、连数据库时绝不依赖操作系统“默认编码”。
> 4. **排错先看原始十六进制字节**：遇到乱码别靠肉眼猜，直接 `hexdump` / `xxd` / Python `.encode().hex()` 看真实字节序列，对照第二章字节表立判真凶。

### 知识关联网络
- **核心深入**：[[06-unicode-and-utf-encodings|Unicode]]（码点平面、UTF-8 位级算法、UTF-16 代理对、NFC/NFD 规范化、Win32/iconv 转换 API）
- **专项细节**：[[02-ascii-table|ASCII Table]]、[[04-gb2312-gbk-gb18030|GB2312/GBK/GB18030]]、[[07-utf16-endianness-and-bom|UTF-16BE/LE与BOM]]、[[09-cpp-string-literals-and-char8t|字符串字面量]]、[[08-execution-character-set|执行字符集]]、[[11-iconv-cpp-raii-wrapper|iconv]]
- **HTTP 与 API 实战应用**：[[01-url-structure|01-URL结构与组成]]、[[06-data-formats-json-form-multipart|06-数据格式与编码]]
