---
title: C/C++ 字符串字面量与编码前缀全解
aliases:
  - 字符串字面量
  - String Literal
  - C++20 char8_t
tags:
  - character-encoding
  - cpp
  - string-literal
  - char8-t
  - uniconv
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[08-execution-character-set]]"
  - "[[01-encoding-fundamentals]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[11-iconv-cpp-raii-wrapper]]"
created: 2026-10-14
updated: 2026-12-31
---

# C/C++ 字符串字面量与编码前缀全解

> [!abstract] 核心概要
> **字符串字面量（String Literal）** 是直接写在 C/C++ 源代码里的字符串常量（如 `"Hello"`、`u8"你好"`）。在编写跨平台编码库（如 `UniConv`）时，能否分清 **5 种字面量前缀对应的类型、底层编码归属以及 C++20 `char8_t` 带来的破坏性变更**，直接决定中文字符串在 Windows/Linux 上是否乱码与接口是否易用。

所属目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | 紧密关联：[[08-execution-character-set|执行字符集]]

---

## 一、什么是“字面量（Literal）”？

“字面量”就是你在代码里**按字面直接写死的常量值**，而非变量或表达式计算结果：

```cpp
int         a = 123;      // 整数字面量
double      b = 3.14;     // 浮点数字面量
char        c = 'A';      // 字符字面量
const char* s = "Hello";  // 字符串字面量（静态存储期，位于只读段 .rodata，末尾自动补 '\0'）
```

---

## 二、C++ 五种标准字符串字面量全景对照

在 `UniConv` 或跨平台 C++ 开发中，表面上都写着 `"你好"`，前缀不同，编译器生成的**类型与底层字节完全不同**：

| 写法 | C++11–C++17 类型 | **C++20+ 类型** | 底层编码决定者 | 单个码元大小 |
| :--- | :--- | :--- | :--- | :---: |
| **`"你好"`** | `const char[N]` | `const char[N]` | **普通执行字符集**（依赖编译器！见 [[08-execution-character-set|执行字符集]]） | 1 byte |
| **`L"你好"`** | `const wchar_t[N]` | `const wchar_t[N]` | **宽执行字符集**（Windows=UTF-16LE；Linux/macOS=UTF-32） | 2 或 4 bytes |
| **`u8"你好"`** | `const char[N]` | **`const char8_t[N]`** ⚠️ | **强制 UTF-8**（与执行字符集无关！） | 1 byte |
| **`u"你好"`** | `const char16_t[N]` | `const char16_t[N]` | **强制 UTF-16**（主机字节序） | 2 bytes |
| **`U"你好"`** | `const char32_t[N]` | `const char32_t[N]` | **强制 UTF-32**（主机字节序） | 4 bytes |

```cpp
auto a = "你好";    // const char*     -> 字节可能是 UTF-8 (E4 BD A0 E5 A5 BD) 也可能是 GBK (C4 E3 BA C3)!
auto b = L"你好";   // const wchar_t*  -> Win: 2B UTF-16; Linux/macOS: 4B UTF-32
auto c = u8"你好";  // C++20: const char8_t* -> 永远保证是 UTF-8 (E4 BD A0 E5 A5 BD)
auto d = u"你好";   // const char16_t* -> UTF-16
auto e = U"你好";   // const char32_t* -> UTF-32
```

---

## 三、原始字符串字面量（Raw String Literal）与 `sizeof` 陷阱

### 1. 原始字符串字面量 `R"(...)"`
在 C++11+ 中可与任意编码前缀组合（`R"(...)"`、`u8R"(...)"`、`LR"(...)"`），括号内**禁用反斜杠转义**，写 Windows 路径、正则表达式、JSON 模板极爽：

```cpp
const char* win_path = R"(C:\Users\hesphoros\new\test.txt)";
const char* json_tpl = R"json({"name": "你好", "regex": "\d+"})json"; // 支持自定义分隔符 json(...)json
```

### 2. `sizeof` vs `strlen` vs 字符数（经典踩坑）
假设执行字符集为 UTF-8，对于 `"你好"`：
- 汉字数（码点数）：**2**
- UTF-8 有效字节数（`strlen("你好")`）：**6**（`E4 BD A0` + `E5 A5 BD`）
- 数组总占用（`sizeof("你好")`）：**7**（6 字节内容 + 末尾隐式 `'\0'`）

---

## 四、C++20 char8_t 破坏性变更与工程适配

C++20 引入了独立的基本类型 **`char8_t`**（以及 `std::u8string` / `std::u8string_view`），目的是在**类型系统层面**彻底把“确认是 UTF-8 的字节”与“编码未知的 `char`”区分开来。

### 带来的工程痛点
在 C++17 中合法的代码，升级到 C++20 后会直接**编译失败**：
```cpp
// C++17 OK，C++20 编译报错！const char8_t* 不能隐式转换为 const char*
std::string s = u8"你好";          // ❌ C++20 error
printf("%s\n", u8"你好");          // ❌ C++20 error
```

### 面向 `UniConv` 等现代 C++ 库的 3 种工程适配方案

1. **方案 A（最推荐，现代主流）**：通过编译器全局锁定 UTF-8 执行字符集（MSVC `/utf-8`、GCC/Clang `-fexec-charset=UTF-8`，详见 [[08-execution-character-set|执行字符集]]），代码里直接写普通 `"你好"`（类型为 `const char*`），与 `std::string` / `std::string_view` / 现有生态零摩擦。
2. **方案 B（库接口重载）**：在 `UniConv` 对外 API 同时提供 `std::string_view` 与 `std::u8string_view` 重载（C++20 `#if defined(__cpp_char8_t)` 条件编译），调用方无论传 `"你好"` 还是 `u8"你好"` 都能无缝编译。
3. **方案 C（边界显式转换工具）**：如需将 `u8string_view` 桥接至传统 `char*` 接口（如 `iconv` / `std::string`），封装统一的窄边界辅助函数：
   ```cpp
   #if defined(__cpp_char8_t)
   inline std::string from_u8(std::u8string_view sv) {
       return std::string(reinterpret_cast<const char*>(sv.data()), sv.size());
   }
   #endif
   ```
   *(注：在 C++ 中通过 `char*` 读取任何对象的底层字节表示是标准明确允许的，不违反严格别名规则 Strict Aliasing。)*

---

## 五、核心记忆导图

```text
"你好"   ──► 普通字符串字面量 ──► 实际字节取决于「执行字符集」(UTF-8 / GBK / ...)
u8"你好" ──► UTF-8 字面量     ──► 永远编码为 UTF-8（C++20 类型变为 const char8_t[]）
L"你好"  ──► 宽字符串字面量   ──► 依赖平台 wchar_t（Win: UTF-16, Unix: UTF-32）
u / U    ──► 显式 UTF-16/32   ──► 跨平台固定宽度（char16_t / char32_t）
```

---

## 知识关联

- 决定普通字面量 `"你好"` 最终字节的幕后机制：[[08-execution-character-set|执行字符集]]
- 底层编码对比与字节表：[[01-encoding-fundamentals|编码基础知识]] | [[06-unicode-and-utf-encodings|Unicode]]
- 回到目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]]
