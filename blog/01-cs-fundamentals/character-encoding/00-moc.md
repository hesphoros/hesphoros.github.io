---
title: 00 - 字符编码知识体系总览 (MOC)
aliases:
  - 00-字符编码知识体系MOC
aliases:
  - 字符编码MOC
  - Character Encoding MOC
  - 编码知识体系
tags:
  - character-encoding
  - moc
  - unicode
  - utf-8
  - cpp
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-encoding-fundamentals]]"
  - "[[02-ascii-table]]"
  - "[[03-ascii-and-non-ascii-evolution]]"
  - "[[04-gb2312-gbk-gb18030]]"
  - "[[05-chinese-encodings-gbk-big5]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[07-utf16-endianness-and-bom]]"
  - "[[10-transcoding-and-library-selection]]"
  - "[[09-cpp-string-literals-and-char8t]]"
  - "[[08-execution-character-set]]"
  - "[[11-iconv-cpp-raii-wrapper]]"
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[01-url-structure]]"
  - "[[06-data-formats-json-form-multipart]]"
created: 2026-12-16
updated: 2026-12-31
---

# 00 - 字符编码知识体系总览 (MOC)

> [!abstract] 模块定位
> `About Character encoding` 聚焦**字符集标准、字节编码算法、中文编码实战、C/C++ 编译期与运行期编码机制（服务于 `UniConv` 等底层库开发）以及 Web/HTTP 传输编码**。本页作为该主题的 Obsidian 知识地图（Map of Content），串联全部 11 篇专题笔记与跨库关联。

---

## 知识演进与关联图谱

```mermaid
flowchart TD
    B["编码基础知识<br/>三层模型 · 字节对照 · 乱码指纹"] --> A1["ASCII 与 非 ASCII编码<br/>7-bit 到多字节演进史"]
    A1 --> A2["ASCII Table<br/>0-127 速查与控制字符"]
    A1 --> G1["GB2312、GBK 和 GB18030 ASCII<br/>中国国标演进与字节区间"]
    G1 --> G2["Chinese编码(GBK等)<br/>CP936 / BIG5 / 宽字节踩坑"]

    B --> U1["Unicode<br/>码点平面 · UTF-8/16 · 规范化 · Win32/iconv"]
    U1 --> U2["utf16BE UTF16LE等<br/>大小端字节序与 BOM 规范"]

    B --> C1["执行字符集 execution character set<br/>源文件编码 vs 执行字符集 vs 运行期"]
    C1 --> C2["字符串字面量<br/>C/C++ 五种字面量与 C++20 char8_t"]

    U1 --> T1["常见编码简介<br/>转码原理 · 编码探测 · 跨平台库选型"]
    T1 --> T2["iconv<br/>C++ RAII 工业级封装与 UniConv 审阅"]

    B -.Web/API 落地.-> H1["01-URL结构与组成<br/>UTF-8 百分号编码"]
    U1 -.Web/API 落地.-> H2["06-数据格式与编码-JSON-Form-Multipart<br/>JSON UTF-8 & RFC 5987"]
```

---

## 系统化笔记索引

### 一、基础框架与标准演进
| 笔记文档 | 核心主题 | 关键概念 |
| :--- | :--- | :--- |
| [[01-encoding-fundamentals|编码基础知识]] | **总纲入门** | 字符集/编码/传输编码三层模型、同字符多编码字节对照、BOM、经典乱码指纹、HTTP 编码铁律 |
| [[02-ascii-table|ASCII Table]] | **ASCII 速查手册** | 0–127 完整码表、大小写位运算、`CR/LF`/`NUL`/`ESC` 协议与终端控制符 |
| [[03-ascii-and-non-ascii-evolution|ASCII与非ASCII编码]] | **编码演进史** | 7-bit ASCII → 8-bit 扩展（Latin-1 / CP1252）→ 东亚多字节（DBCS/MBCS）→ 走向 Unicode |

### 二、中文字符集与区域编码
| 笔记文档 | 核心主题 | 关键概念 |
| :--- | :--- | :--- |
| [[04-gb2312-gbk-gb18030|GB2312/GBK/GB18030]] | **中国国标规范** | GB2312 → GBK → GB18030-2000/2005/2022 演进、包含关系、字节区间与区位码原理 |
| [[05-chinese-encodings-gbk-big5|Chinese编码(GBK等)]] | **中文编码实战** | 大陆 GB 系 vs 港澳台 BIG5、Windows CP936/CP950、`0x5C` 宽字节注入、ZIP 与控制台乱码 |

### 三、Unicode 与 UTF 编码体系
| 笔记文档 | 核心主题 | 关键概念 |
| :--- | :--- | :--- |
| [[06-unicode-and-utf-encodings|Unicode]] | **Unicode 深度核心** | 17 平面、UTF-8 位级算法与过长编码、UTF-16 代理对 vs UCS-2、NFC/NFD 规范化、Win32 API & iconv |
| [[07-utf16-endianness-and-bom|UTF-16BE/LE与BOM]] | **字节序与 BOM** | UTF-16BE / UTF-16LE / 无后缀 UTF-16、RFC 2781 判定规则、全系列 BOM 魔数与冲突坑 |

### 四、C/C++ 编译期与运行期转码工程（UniConv 实战）
| 笔记文档 | 核心主题 | 关键概念 |
| :--- | :--- | :--- |
| [[08-execution-character-set|执行字符集]] | **编译器编码流水线** | 源字符集 vs 执行字符集 vs 运行期编码、MSVC `/utf-8` vs `#pragma`、GCC/Clang 与 CMake 配置 |
| [[09-cpp-string-literals-and-char8t|字符串字面量]] | **C/C++ 字面量编码** | `""` / `L""` / `u8""` / `u""` / `U""`、Raw String、C++20 `char8_t` 兼容性与 `sizeof`/`strlen` 坑 |
| [[10-transcoding-and-library-selection|常见编码简介]] | **转码原理与库选型** | 中间码点转码模型、自动编码探测局限、iconv / ICU / simdutf / Python / Go / Rust 选型 |
| [[11-iconv-cpp-raii-wrapper|iconv]] | **C++ `iconv` 封装实战** | `UniConv` 代码审阅（4 个隐蔽 Bug）、跨平台 RAII 工业级封装与 CMake 链接 |

---

## 问题速查：遇到状况看哪篇？

- 看到 `涓枃` / `ä¸­æ–‡` / `` 想秒判乱码原因 → [[01-encoding-fundamentals#2. 经典乱码（Mojibake）指纹速查表|编码基础知识]]
- 想知道 `"😀".length === 2` 或 MySQL 为何必须用 `utf8mb4` → [[06-unicode-and-utf-encodings#三、UTF-16、代理对（Surrogate Pairs）与 UCS-2 的本质区别|Unicode]]
- MSVC 编译中文字符串报 `C2001` 或运行期变成 GBK → [[08-execution-character-set#四、MSVC 经典“无 BOM UTF-8 吞引号”惨案|执行字符集]]
- C++20 `u8"你好"` 传不进 `std::string` → [[09-cpp-string-literals-and-char8t#四、C++20 char8_t 破坏性变更与工程适配|字符串字面量]]
- 写跨平台 C++ `iconv` 封装或遇到 `E2BIG`/`EILSEQ`/`EINVAL` → [[11-iconv-cpp-raii-wrapper|iconv]]
- HTTP URL 百分号编码、JSON UTF-8 与上传中文文件名 → [[01-url-structure|01-URL结构与组成]]、[[06-data-formats-json-form-multipart|06-数据格式与编码]]

---

## 跨模块关联

- HTTP 与 API 协议知识库：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]]
- URL 百分号编码与安全：[[01-url-structure|01-URL结构与组成]]
- JSON / Form / Multipart 报文编码：[[06-data-formats-json-form-multipart|06-数据格式与编码]]
