---
title: C/C++ 执行字符集（Execution Character Set）与编译期编码流水线
aliases:
  - 执行字符集 execution character set
aliases:
  - 执行字符集
  - Execution Character Set
  - 源字符集与执行字符集
tags:
  - character-encoding
  - cpp
  - compiler
  - msvc
  - gcc
  - cmake
  - uniconv
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[09-cpp-string-literals-and-char8t]]"
  - "[[01-encoding-fundamentals]]"
  - "[[05-chinese-encodings-gbk-big5]]"
  - "[[06-unicode-and-utf-encodings]]"
created: 2026-10-14
updated: 2026-12-31
---

# C/C++ 执行字符集（Execution Character Set）与编译期编码流水线

> [!abstract] 核心概要
> 很多 C/C++ 开发者明明把 `.cpp` 文件保存成了 UTF-8，程序运行输出中文却依然乱码。根源在于没分清从源码到终端显示的 **四个独立编码环节**：**源文件保存编码 → 源字符集（Source Charset）→ 执行字符集（Execution Charset）→ 运行期/终端解释编码**。

所属目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | 紧密关联：[[09-cpp-string-literals-and-char8t|字符串字面量]]

---

## 一、核心定义与完整四阶段流水线

> **执行字符集（Execution Character Set）**：编译器把 C/C++ 源代码里的普通字符/字符串字面量（如 `"你好"`），最终翻译成可执行程序内存中 `char[]` 字节序列时所采用的字符集。

```mermaid
flowchart LR
    F["1. 磁盘 .cpp 文件<br/>(编辑器保存编码: 如 UTF-8)"] -->|"2. Source Charset<br/>编译器如何读懂源文件"| AST["编译器内部统一字符表示"]
    AST -->|"3. Execution Charset<br/>普通字面量生成何种字节"| BIN["可执行文件 .rodata<br/>UTF-8: E4 BD A0 E5 A5 BD<br/>或 GBK: C4 E3 BA C3"]
    BIN -->|"4. Runtime / Terminal<br/>程序/终端如何解释 char*"| OUT["控制台 / 文件 / HTTP 输出"]
```

### 三个极易混淆的概念对比

| 阶段概念      | 英文术语                    | 作用环节                                    | 谁决定它？                                                      |
| :-------- | :---------------------- | :-------------------------------------- | :--------------------------------------------------------- |
| **源字符集**  | Source Character Set    | 编译器**如何读取** `.cpp` 源文件字节                | 编辑器保存格式 + 编译器输入选项（如 `-finput-charset` / `/source-charset`） |
| **执行字符集** | Execution Character Set | 编译器把 `"你好"` **编译成什么编码的 `char[]`** 写入二进制 | 编译器输出选项（如 `-fexec-charset` / `/execution-charset`）         |
| **运行期编码** | Runtime Encoding        | 程序运行时，业务代码、日志、数据库或终端认为 `char*` 是什么编码    | 代码逻辑、`locale`、Windows 控制台 `chcp`、HTTP `Content-Type`       |

> [!info] 关键事实：`strlen` 根本不知道编码
> 对于 `const char* text = "你好";`：
> - 若执行字符集为 **UTF-8**：`text` 字节为 `E4 BD A0 E5 A5 BD`，`strlen(text) == 6`。
> - 若执行字符集为 **GBK**：`text` 字节为 `C4 E3 BA C3`，`strlen(text) == 4`。
> 两者在 C++ 类型上都是 `const char*`，运行期不会携带任何编码元信息！

---

## 二、三大编译器配置速查（MSVC / GCC / Clang）

| 编译器                             | 默认行为                                                             | 显式锁定 UTF-8 编译选项（推荐）                                                    |
| :------------------------------ | :--------------------------------------------------------------- | :--------------------------------------------------------------------- |
| **MSVC (Windows)**              | 无 BOM 源文件默认按系统 **ANSI（中文即 GBK/CP936）** 读取，执行字符集默认 **ANSI（GBK）**！ | **`/utf-8`**（等价于同时开启 `/source-charset:utf-8 /execution-charset:utf-8`） |
| **GCC (Linux / MinGW)**         | 默认源与执行字符集均为 UTF-8（受环境 locale 影响时可显式固定）                           | **`-finput-charset=UTF-8 -fexec-charset=UTF-8`**                       |
| **Clang (macOS / Linux / Win)** | 强制要求源文件为 UTF-8，执行字符集默认 UTF-8                                     | 原生 UTF-8（或兼容 `-fexec-charset=UTF-8`）                                   |

### 关于 `#pragma execution_character_set("utf-8")`（历史用法对比）
在早期 MSVC（VS 2010–2015 时期）常在头文件顶部看到：
```cpp
#pragma execution_character_set("utf-8")
const char* text = "你好"; // 生成 UTF-8 字节 E4 BD A0 E5 A5 BD
```
**为什么现代工程应优先用 `/utf-8` 替代该 `#pragma`？**
1. `#pragma execution_character_set("utf-8")` **只改变执行字符集，不改变源字符集！** 如果 `.cpp` 是无 BOM 的 UTF-8，MSVC 读源文件阶段就会先误按 GBK 解错（见第四节惨案）。
2. 该 `#pragma` 是 MSVC 私有未公开扩展，跨平台还需写 `#ifdef _MSC_VER`；而 Visual Studio 2015 Update 2 起官方正式提供了标准的 **`/utf-8`** 编译器开关。

---

## 三、跨平台 CMake 统一配置模板（直接用于 `UniConv`）

在 `CMakeLists.txt` 中添加如下配置，即可在 Windows / Linux / macOS 三端彻底统一源码与执行字符集为 UTF-8：

```cmake
# 针对目标或全局强制统一 UTF-8 源字符集与执行字符集
if(MSVC)
    add_compile_options(/utf-8)
elseif(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    add_compile_options(-finput-charset=UTF-8 -fexec-charset=UTF-8)
endif()
```

> [!tip] C++23 里程碑（P2295R6）
> C++23 正式规定所有合规范的 C++ 编译器必须原生支持 UTF-8 编码的源文件，并默认将 UTF-8 源文件作为首要标准，长期困扰 C++ 的跨平台源码编码割裂正在被标准彻底终结。

---

## 四、MSVC 经典“无 BOM UTF-8 吞引号”惨案

为什么无 BOM 的 UTF-8 文件在中文 Windows 上不加 `/utf-8` 编译，常常出现莫名其妙的语法报错 **`error C2001: newline in constant`**？

来看一段完全合法的代码：`const char* s = "你好";`（假设文件是无 BOM UTF-8，共 6 字节，换一个 **奇数汉字** 比如 `"中"` = 3 字节 `E4 B8 AD`）：
1. 磁盘上 `"中"` 对应的真实字节是：`22` (`"`) **`E4 B8 AD`** `22` (`"`)。
2. MSVC 没看到 UTF-8 BOM 且未开 `/utf-8`，于是按简体中文系统代码页 **GBK（双字节）** 强行读取源文件：
   - 读到开引号 `22`（`"`）；
   - 把 `E4 B8` 拼成一个乱码 GBK 汉字；
   - 把剩下的 **`AD`** 和后面的闭引号 **`22`（`"`）** 强行拼成了一个非法/乱码双字节！
3. 结果：**字符串结尾的双引号 `"` 被前面的字节“吞掉”了**，编译器一直找到行尾都找不到闭引号，于是报 `C2001: newline in constant`！
4. **根治方法**：永远给 MSVC 加上 **`/utf-8`**（无需给源文件加破坏跨平台的 BOM）！

---

## 知识关联

- 字面量前缀与 C++20 `char8_t` 机制：[[09-cpp-string-literals-and-char8t|字符串字面量]]
- 中文 Windows 控制台 `chcp 65001` 与 CP936 真相：[[05-chinese-encodings-gbk-big5|Chinese编码(GBK等)]]
- 运行期编码转换封装：[[11-iconv-cpp-raii-wrapper|iconv]] | [[06-unicode-and-utf-encodings|Unicode]]
- 返回目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]]
