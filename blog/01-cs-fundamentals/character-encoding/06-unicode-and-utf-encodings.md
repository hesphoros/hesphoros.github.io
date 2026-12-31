---
title: Unicode 原理与系统级编码转换
aliases:
  - Unicode原理
  - UTF-8与UTF-16
  - Unicode
tags:
  - character-encoding
  - unicode
  - utf-8
  - utf-16
  - win32
  - iconv
  - cpp
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[01-encoding-fundamentals]]"
  - "[[07-utf16-endianness-and-bom]]"
  - "[[02-ascii-table]]"
  - "[[04-gb2312-gbk-gb18030]]"
  - "[[09-cpp-string-literals-and-char8t]]"
  - "[[08-execution-character-set]]"
  - "[[11-iconv-cpp-raii-wrapper]]"
  - "[[01-url-structure]]"
  - "[[06-data-formats-json-form-multipart]]"
created: 2026-03-02
updated: 2026-12-31
---

# Unicode 原理与系统级编码转换

> [!abstract] 核心概要
> **Unicode** 是为全世界所有书写系统、符号与 Emoji 分配唯一整数编号（**码点 Code Point**）的统一字符集标准；而 **UTF-8 / UTF-16 / UTF-32** 则是将码点编码为实际字节流的三种标准方案。本文从 Unicode 码点平面、UTF-8 位级算法、UTF-16 代理对（与 UCS-2 区别）、规范化（NFC/NFD）一路贯通至 Windows Win32 API（`MultiByteToWideChar` / `WideCharToMultiByte`）与 POSIX `iconv` 底层实践。

所属目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | 前置基础：[[01-encoding-fundamentals|编码基础知识]] | 延伸阅读：[[07-utf16-endianness-and-bom|UTF-16BE/LE与BOM]]

---

## 一、Unicode 核心架构：码点与 17 个平面

Unicode 为每个字符分配一个唯一编号，记作 `U+XXXX`（十六进制），有效范围固定为 **`U+0000` ~ `U+10FFFF`**，总计 $17 \times 65536 = 1,114,112$ 个码位，划分为 **17 个平面（Plane 0 – Plane 16）**：

| 平面 | 码点范围 | 名称 | 包含的典型字符 |
| :---: | :--- | :--- | :--- |
| **Plane 0** | `U+0000` – `U+FFFF` | **BMP（基本多文种平面，Basic Multilingual Plane）** | ASCII、拉丁/希腊/西里尔、绝大多数常用汉字（CJK 基本区 `U+4E00`–`U+9FFF`）、日韩假名与常用符号 |
| **Plane 1** | `U+10000` – `U+1FFFF` | **SMP（辅助多文种平面）** | 绝大多数 **Emoji**（如 `😀` = `U+1F600`）、古文字、数学符号、音乐符号 |
| **Plane 2** | `U+20000` – `U+2FFFF` | **SIP（辅助表意文字平面）** | 罕见/古籍生僻汉字（CJK 扩展 B/C/D/E/F 区，如 `𠀀` `U+20000`） |
| Plane 3–16 | `U+30000` – `U+10FFFF` | 第三表意平面、特殊用途与私用区 | 扩展汉字、标签字符、私用区（PUA） |

> [!info] 关键保留区：代理区（Surrogate Area）
> BMP 内的 **`U+D800` – `U+DFFF`**（共 2048 个码位）**永远不会分配给任何字符**，它们专门留给 UTF-16 组成“代理对”以表示 Plane 1–16 的辅助平面字符。在 UTF-8 中编码代理区码点属于**非法序列**！

---

## 二、UTF-8 编码原理（互联网与 API 事实标准）

**UTF-8（RFC 3629）** 是变长 1–4 字节编码，在存储空间、ASCII 兼容性与跨平台无损传输之间达到了最佳平衡，也是持久存储与 HTTP/JSON/URL 交互的首选编码（见 [[01-url-structure|01-URL结构与组成]]、[[06-data-formats-json-form-multipart|06-数据格式与编码]]）。

### 1. 位级编码规则表

| 码点范围 | 字节数 | 字节二进制模板（`x` 依次填充码点二进制位） | 典型字符 |
| :--- | :---: | :--- | :--- |
| `U+0000` – `U+007F` | 1 | `0xxxxxxx` | ASCII（如 `A`） |
| `U+0080` – `U+07FF` | 2 | `110xxxxx` `10xxxxxx` | 拉丁扩展、希腊、俄语、阿拉伯 |
| `U+0800` – `U+FFFF` | 3 | `1110xxxx` `10xxxxxx` `10xxxxxx` | **绝大多数常用汉字**（如 `中`） |
| `U+10000` – `U+10FFFF` | 4 | `11110xxx` `10xxxxxx` `10xxxxxx` `10xxxxxx` | **Emoji**（如 `😀`）、生僻汉字 |

### 2. 手算 UTF-8 编码实战

- **示例 1：`中`（`U+4E2D`）**
  1. 落在 3 字节区间 `U+0800`–`U+FFFF`，十六进制 `4E2D` 转 16 位二进制：`0100 1110 0010 1101`。
  2. 从左到右填入 3 字节模板 `1110xxxx 10xxxxxx 10xxxxxx`：
     - 字节 1：`1110` + `0100` = `11100100` = **`0xE4`**
     - 字节 2：`10` + `111000` = `10111000` = **`0xB8`**
     - 字节 3：`10` + `101101` = `10101101` = **`0xAD`**
  3. 结果：`E4 B8 AD` → 这正是 URL 百分号编码 `%E4%B8%AD` 的由来！

- **示例 2：`😀`（`U+1F600`）**
  1. 落在 4 字节区间，转 21 位二进制：`000 011111 011000 000000`。
  2. 填入 4 字节模板：`11110000` (`F0`) `10011111` (`9F`) `10011000` (`98`) `10000000` (`80`)。
  3. 结果：`F0 9F 98 80`（4 字节，因此 MySQL 必须用 `utf8mb4` 而非 3 字节的 `utf8mb3`）。

### 3. UTF-8 的四大工程优势与安全警示
- **完全兼容 ASCII**：所有 `0x00`–`0x7F` 字节单字节直出，且多字节序列的任意字节最高位均为 `1`，**绝不会误撞 ASCII 分隔符（如 `/`, `\0`, `?`, `&`）**。
- **无字节序问题**：以单字节流顺序传输，无需区分 LE / BE，也不应添加 BOM。
- **自同步（Self-Synchronizing）**：首字节与后续字节（均以 `10` 开头）前缀完全不重叠，即使字节流中间损坏或随机定位，也能立刻找到下一个字符边界。
- > [!warning] 安全警示：过长编码（Overlong Encoding）
  > 按 RFC 3629，**必须使用最短合法字节数**表示码点。历史上攻击者曾用 2 字节 `C0 AF` 编码 ASCII 斜杠 `/`（`U+002F`）来绕过 Web 服务器的 `../` 路径穿越检查。现代合规范解码器（及 Win32 `MB_ERR_INVALID_CHARS`）必须直接拒绝过长编码！

---

## 三、UTF-16、代理对（Surrogate Pairs）与 UCS-2 的本质区别

### 1. 历史分叉：Windows vs Unix/Linux
- **Windows**：从 NT4 开始全面转向 Unicode。早期版本基于定长 2 字节的 **UCS-2**；从 Windows 2000 起升级为变长 **UTF-16LE**（以支持超过 65536 的辅助平面字符）。Java、JavaScript、C#/.NET 也因诞生年代相近而采用 UTF-16 作为内存字符串表示。
- ***nix（Linux / macOS）**：系统 API、文件系统与工具链全面拥抱 **UTF-8**。

### 2. UCS-2 vs UTF-16 核心差异

| 维度 | UCS-2（已过时） | UTF-16（现代标准） |
| :--- | :--- | :--- |
| **字节长度** | 严格定长 2 字节 | 变长 **2 字节（BMP）** 或 **4 字节（辅助平面）** |
| **支持范围** | 仅 BMP（`U+0000`–`U+FFFF`），无法表示 Emoji 与扩展汉字 | 完整支持全部 17 个平面（`U+0000`–`U+10FFFF`） |
| **代理对机制** | 无 | 使用高代理（`U+D800`–`U+DBFF`）+ 低代理（`U+DC00`–`U+DFFF`）组合成 4 字节 |

### 3. 代理对计算与高频踩坑：为什么 `"😀".length === 2`？

对于辅助平面码点 $U \ge \text{0x10000}$：
1. 减去 `0x10000` 得 20 位值 $U' = U - \text{0x10000}$。
2. 高 10 位加上 `0xD800` 得 **高代理（High Surrogate）**，低 10 位加上 `0xDC00` 得 **低代理（Low Surrogate）**。
3. 以 `😀`（`U+1F600`）为例：$U' = \text{0x0F600}$ → 高代理 `0xD83D`，低代理 `0xDE00`。

因此，在 JavaScript / Java / C#（按 16 位 UTF-16 **码元 Code Unit** 计数）中：
- `"😀".length === 2`（两个 16 位码元，而非 1 个字符！）
- 如果粗暴使用 `str.slice(0, 1)` 截断字符串，会把代理对劈成两半，留下孤立的非法代理码元（Lone Surrogate），导致序列化 JSON 或传输给 UTF-8 接口时直接报错或乱码！

### 4. UTF-32 与字节序
UTF-32 固定使用 4 字节直接存放码点值，不需要代理对，但存储与传输内存开销巨大（纯英文膨胀 4 倍）。关于 UTF-16LE / UTF-16BE / UTF-32 的大小端存储细节，参见 [[07-utf16-endianness-and-bom|UTF-16BE/LE与BOM]]。

---

## 四、组合字符、规范化（NFC / NFD）与字素簇

理解字符串长度和比较时，需要区分三个容易混淆的层级：
1. **码元（Code Unit）**：编码最小单位（UTF-8 为 1 字节，UTF-16 为 2 字节）。
2. **码点（Code Point）**：一个 Unicode 编号（如 `U+0041`）。
3. **字素簇（Grapheme Cluster）**：人类肉眼看到的“一个字符”，可能由多个码点组合而成！例如：
   - 德语字母 `Ä` 可以写成 **单个预组合码点** `U+00C4`，也可以写成 **基本字母 + 组合变音符** `U+0041 (A)` + `U+0308 (̈)`。
   - 家庭 Emoji `👨‍👩‍👧‍👦` 由 4 个人物 Emoji + 3 个零宽连字 `U+200D`（ZWJ）共 **7 个码点**、**25 个 UTF-8 字节** 组成！

### 四种 Unicode 规范化形式（Normalization）
| 形式 | 名称 | 行为 | 典型应用场景 |
| :--- | :--- | :--- | :--- |
| **NFC** | Canonical Composition | 先标准分解再尽量**合成为预组合字符**（`A + ̈` → `Ä`） | **W3C / Web / API / Linux 推荐标准** |
| **NFD** | Canonical Decomposition | 彻底**拆解为基字符 + 组合标记**（`Ä` → `A + ̈`） | macOS 历史 HFS+ 文件名规范；对应 Win32 `MB_COMPOSITE` |
| **NFKC / NFKD** | Compatibility ... | 进一步将兼容变体（如全角 `Ａ`、上标 `²`、连字 `ﬁ`）规整为标准形式（`A`、`2`、`fi`） | 全文搜索索引、标识符/安全清洗 |

> [!warning] API 安全提醒
> 若用户名查重、WAF 关键词过滤或签名校验前未统一规范化，攻击者可能利用不同规范化表示（或 NFKC 全角字符如 `＇`、`／`）绕过校验规则。

---

## 五、C/C++ 与系统级编码转换实战

### 1. `std::wstring` 与 `wchar_t` 的跨平台陷阱

```cpp
typedef std::basic_string<wchar_t> wstring;
```

- 在 **Windows (MSVC / MinGW)** 上：`sizeof(wchar_t) == 2`，`std::wstring` 实际存放 **UTF-16LE**（早期 IEC 61131-3 / 旧版 WinNT 文档常称其为 UCS-2，但现代 Windows API 均按 UTF-16 支持代理对）。
- 在 **Linux / macOS (GCC / Clang)** 上：`sizeof(wchar_t) == 4`，`std::wstring` 实际存放 **UTF-32**。
- **最佳实践（UTF-8 Everywhere）**：跨平台 C++ 业务逻辑层统一使用 `std::string` 存放 **UTF-8**，仅在调用 Windows `W` 系列宽字符 API 的最外层边界上做一次转换。

---

### 2. Windows API 双向转换（Win32 `stringapiset.h`）

Windows 提供一对互逆的核心转换函数（注意区分方向！）：
- **`MultiByteToWideChar`**：多字节（如 UTF-8 / GBK） → 宽字符（UTF-16 `wchar_t`）
- **`WideCharToMultiByte`**：宽字符（UTF-16 `wchar_t`） → 多字节（如 UTF-8 / GBK）

#### (1) `MultiByteToWideChar`（MultiByte → UTF-16）
官方文档：[MultiByteToWideChar (Microsoft Learn)](https://learn.microsoft.com/en-us/windows/win32/api/stringapiset/nf-stringapiset-multibytetowidechar)

```c
int MultiByteToWideChar(
  [in]            UINT   CodePage,       // 源多字节编码的代码页（推荐 CP_UTF8）
  [in]            DWORD  dwFlags,        // 转换标志（如 MB_ERR_INVALID_CHARS）
  [in]            LPCCH  lpMultiByteStr, // 源多字节字符串指针
  [in]            int    cbMultiByte,    // 源字节长度（-1 表示以 '\0' 结尾并包含结尾空字符）
  [out, optional] LPWSTR lpWideCharStr,  // 目标 UTF-16 缓冲区（传 NULL 查询所需 wchar_t 数量）
  [in]            int    cchWideChar     // 目标缓冲区大小（单位：wchar_t 码元数；0 表示仅查询大小）
);
```

#### (2) `WideCharToMultiByte`（UTF-16 → MultiByte）
官方文档：[WideCharToMultiByte (Microsoft Learn)](https://learn.microsoft.com/en-us/windows/win32/api/stringapiset/nf-stringapiset-widechartomultibyte)

```c
int WideCharToMultiByte(
  [in]            UINT    CodePage,          // 目标多字节编码的代码页（推荐 CP_UTF8）
  [in]            DWORD   dwFlags,           // 转换标志（如 WC_ERR_INVALID_CHARS）
  [in]            LPCWCH  lpWideCharStr,     // 源 UTF-16 字符串指针
  [in]            int     cchWideChar,       // 源 wchar_t 数量（-1 表示含结尾 L'\0'）
  [out, optional] LPSTR   lpMultiByteStr,    // 目标缓冲区（传 NULL 查询所需字节数）
  [in]            int     cbMultiByte,       // 目标缓冲区字节大小（0 表示仅查询大小）
  [in, optional]  LPCCH   lpDefaultChar,     // 无法映射时的替换字符（CP_UTF8 时必须为 NULL！）
  [out, optional] LPBOOL  lpUsedDefaultChar  // 是否发生默认替换（CP_UTF8 时必须为 NULL！）
);
```

#### (3) 常用 `CodePage` 与 `dwFlags` 速查

| `CodePage` 值 | 说明 |
| :--- | :--- |
| **`CP_UTF8`** (65001) | **UTF-8 代码页（现代开发首选）** |
| `CP_ACP` | 系统当前默认 Windows ANSI 代码页（中文系统通常为 936 / GBK） |
| `CP_OEMCP` | 系统当前 OEM 控制台代码页 |
| `CP_THREAD_ACP` | 当前线程 ANSI 代码页 |
| `CP_MACCP` / `CP_SYMBOL` | Macintosh / 符号代码页（极少使用） |
| `CP_UTF7` | 历史 7 位编码，已不推荐使用 |

| `dwFlags` 值 | 适用函数 | 含义说明 |
| :--- | :--- | :--- |
| **`MB_ERR_INVALID_CHARS`** / **`WC_ERR_INVALID_CHARS`** | `MultiByte...` / `WideChar...` | 遇到非法字节或孤立代理对时立即返回 0 报错（`GetLastError() == ERROR_NO_UNICODE_TRANSLATION`）；不设时 Vista+ 默认静默替换为 `U+FFFD` |
| `MB_PRECOMPOSED`（默认） | `MultiByte...` | 尽量转换为预组合字符（类似 NFC），与 `MB_COMPOSITE` 互斥；**`CP_UTF8` 下不能设置** |
| `MB_COMPOSITE` | `MultiByte...` | 转换为分解字符（类似 NFD，如 `Ä` → `U+0041` + `U+0308`）；**`CP_UTF8` 下不能设置** |

> [!warning] Win32 `CP_UTF8` 经典踩坑
> 当 `CodePage == CP_UTF8` 时：
> - `MultiByteToWideChar` 的 `dwFlags` **只能**传 `0` 或 `MB_ERR_INVALID_CHARS`（传 `MB_PRECOMPOSED` 会直接失败返回 `ERROR_INVALID_FLAGS`！）。
> - `WideCharToMultiByte` 的 `lpDefaultChar` 与 `lpUsedDefaultChar` **必须**为 `nullptr`，否则失败。

#### (4) 标准两步调用 C++ 封装示例（UTF-8 ↔ UTF-16）
```cpp
#include <windows.h>
#include <string>
#include <stdexcept>

std::wstring utf8_to_utf16(const std::string& utf8) {
    if (utf8.empty()) return {};
    int needed = MultiByteToWideChar(
        CP_UTF8, MB_ERR_INVALID_CHARS,
        utf8.data(), static_cast<int>(utf8.size()),
        nullptr, 0);
    if (needed <= 0) throw std::runtime_error("MultiByteToWideChar failed");
    std::wstring out(needed, L'\0');
    MultiByteToWideChar(
        CP_UTF8, MB_ERR_INVALID_CHARS,
        utf8.data(), static_cast<int>(utf8.size()),
        out.data(), needed);
    return out;
}

std::string utf16_to_utf8(const std::wstring& utf16) {
    if (utf16.empty()) return {};
    int needed = WideCharToMultiByte(
        CP_UTF8, WC_ERR_INVALID_CHARS,
        utf16.data(), static_cast<int>(utf16.size()),
        nullptr, 0, nullptr, nullptr);
    if (needed <= 0) throw std::runtime_error("WideCharToMultiByte failed");
    std::string out(needed, '\0');
    WideCharToMultiByte(
        CP_UTF8, WC_ERR_INVALID_CHARS,
        utf16.data(), static_cast<int>(utf16.size()),
        out.data(), needed, nullptr, nullptr);
    return out;
}
```

---

### 3. POSIX `iconv` 跨平台转码机制

在 Linux / macOS（以及 Windows MinGW + GNU libiconv）中，标准字符集转换接口为 `iconv`（更多代码实例见同目录专题笔记 [[11-iconv-cpp-raii-wrapper|iconv]]）。

```mermaid
flowchart LR
    Open["1. iconv_open(tocode, fromcode)<br/>创建转换描述符 cd"] --> Loop["2. 循环调用 iconv(cd, &in, &inleft, &out, &outleft)<br/>消耗输入并写入输出，自动推进指针"]
    Loop -->|"errno == E2BIG<br/>输出缓冲满"| Grow["扩容/刷新 outbuf 后继续"] --> Loop
    Loop -->|"inbytesleft == 0"| Flush["3. 传入 inbuf = NULL<br/>刷新有状态编码末尾移位序列"]
    Flush --> Close["4. iconv_close(cd)<br/>释放转换描述符"]
```

#### 核心函数签名
```c
#include <iconv.h>

iconv_t iconv_open(const char *tocode, const char *fromcode);

size_t iconv(iconv_t cd,
             char **inbuf,  size_t *inbytesleft,
             char **outbuf, size_t *outbytesleft);

int iconv_close(iconv_t cd);
```

#### 工作机制与三种调用模式
1. **正常转换（`inbuf != NULL && *inbuf != NULL`）**：
   - 从 `*inbuf`（剩余 `*inbytesleft` 字节）逐字符转换并写入 `*outbuf`（可用 `*outbytesleft` 字节）。
   - **输入与输出字节数并非 1:1 对应**（例如 GBK 2 字节汉字转 UTF-8 变成 3 字节）。
   - 每转换一个字符，`iconv()` 会自动**递增 `*inbuf` / `*outbuf`** 并**递减 `*inbytesleft` / `*outbytesleft`**，返回非可逆转换次数；出错返回 `(size_t)-1` 并设置 `errno`。
   - GNU libiconv 支持在 `tocode` 后附加 `//TRANSLIT`（无法精确映射时音译近似替换）或 `//IGNORE`（静默忽略无法转换的字符）；不加后缀时默认严格报错 `EILSEQ`。
2. **刷新末尾状态（`inbuf == NULL || *inbuf == NULL`，但 `outbuf != NULL`）**：
   - 将有状态编码（如 ISO-2022）恢复到初始移位状态，并将必要复位序列写入 `*outbuf`。**在完整转换序列结束时务必调用一次**。
3. **重置描述符状态（`inbuf` 与 `outbuf` 均为 `NULL`）**：
   - 仅重置 `cd` 内部状态机，便于复用描述符。

#### 常见 `errno` 错误码处理

| `errno` | 触发原因 | 正确处理策略 |
| :--- | :--- | :--- |
| **`E2BIG`** | 输出缓冲区剩余空间不足以放下下一个转换后字符 | 保存/消费已有输出，扩容或重置 `outbuf` 后继续循环（**不是致命错误**） |
| **`EILSEQ`** | 输入遇到非法多字节序列，或目标编码无法表示该字符 | `*inbuf` 精确停在非法字节起始处；记录报错、或跳过并写入替代字符 |
| **`EINVAL`** | 输入在末尾遇到**被截断的不完整多字节序列** | 若为流式分块读取，将剩余未处理字节搬到下一次缓冲开头拼接后再转 |
| **`ENOMEM`** | 内存不足（常见于 `iconv_open`） | 检查系统资源并释放句柄 |

#### `iconv` 使用注意事项
- **不要把 `inbuf`/`outbuf` 当成以 `\0` 结尾的 C 字符串**：在 UTF-16 / UTF-32 等编码中，`0x00` 是合法的内部字节，必须严格依赖 `inbytesleft` 与 `outbytesleft` 计数。
- **保留原始缓冲区指针**：由于 `iconv()` 会原地修改传入的 `inbuf` 与 `outbuf` 指针，释放内存或计算输出长度前应保留初始指针副本。
- **缓冲区对齐**：在严格对齐架构上，确保传入缓冲区满足目标编码的对齐要求。

---

## 六、权威参考与知识关联

### 官方文档与参考链接
- [Unicode Standard Official](https://home.unicode.org/) / [RFC 3629: UTF-8](https://www.rfc-editor.org/rfc/rfc3629)
- Microsoft Win32 Docs：[MultiByteToWideChar](https://learn.microsoft.com/en-us/windows/win32/api/stringapiset/nf-stringapiset-multibytetowidechar) | [WideCharToMultiByte](https://learn.microsoft.com/en-us/windows/win32/api/stringapiset/nf-stringapiset-widechartomultibyte)
- POSIX / GNU libiconv：[Linux man7 iconv(3)](https://man7.org/linux/man-pages/man3/iconv.3.html) | [GNU libiconv 文档](https://www.gnu.org/savannah-checkouts/gnu/libiconv/documentation/libiconv-1.18/iconv.3.html)

### 站内知识关联网络
- **总览基础**：[[01-encoding-fundamentals|编码基础知识]]（字符集/编码/传输编码分层与乱码指纹速查）
- **同主题延伸**：[[07-utf16-endianness-and-bom|UTF-16BE/LE与BOM]]、[[11-iconv-cpp-raii-wrapper|iconv]]、[[09-cpp-string-literals-and-char8t|字符串字面量]]、[[08-execution-character-set|执行字符集]]、[[04-gb2312-gbk-gb18030|GB2312/GBK/GB18030]]
- **HTTP 与 API 实战落地**：[[01-url-structure|01-URL结构与组成]]（UTF-8 百分号编码）、[[06-data-formats-json-form-multipart|06-数据格式与编码]]（RFC 8259 JSON UTF-8 与 RFC 5987 中文文件名编码）
