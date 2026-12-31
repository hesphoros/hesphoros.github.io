---
title: 中文编码实战：GBK、BIG5、Windows CP936 与工程坑位
aliases:
  - "Chinese编码(GBK等)"
aliases:
  - Chinese编码
  - 中文编码实战
  - CP936与BIG5
tags:
  - character-encoding
  - chinese-encoding
  - gbk
  - big5
  - cp936
  - security
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[04-gb2312-gbk-gb18030]]"
  - "[[01-encoding-fundamentals]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[08-execution-character-set]]"
  - "[[11-iconv-cpp-raii-wrapper]]"
created: 2026-03-02
updated: 2026-12-31
---

# 中文编码实战：GBK、BIG5、Windows CP936 与工程坑位

> [!abstract] 核心概要
> 关于中国大陆国标 **GB2312 → GBK → GB18030** 的标准演进与字节区间定义，请参阅姐妹篇 [[04-gb2312-gbk-gb18030|GB2312/GBK/GB18030]]。本文聚焦 **大中华区多地区编码全景（GB 系 vs BIG5）、Windows 代码页真相（CP936/CP950）以及工程与安全中最常踩的中文编码暗坑**。

所属目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | 国标规范篇：[[04-gb2312-gbk-gb18030|GB2312/GBK/GB18030]] | 总纲：[[01-encoding-fundamentals|编码基础知识]]

---

## 一、大中华区中文编码全景对照

| 编码          | 主要使用地区     | Windows 代码页 |      字节结构       | 工程定位与现状                                                         |
| :---------- | :--------- | :---------: | :-------------: | :-------------------------------------------------------------- |
| **GB2312**  | 中国大陆（历史）   |      —      |    1 / 2 字节     | 已被 GBK/GB18030 完全覆盖；现代浏览器遇到 `charset=gb2312` 实际按 **GB18030** 解码 |
| **GBK**     | 中国大陆       |  **CP936**  |    1 / 2 字节     | 旧版 Windows 文本、银行/政务老接口、遗留数据库高频出现                                |
| **GB18030** | 中国大陆（强制国标） | **CP54936** |  1 / 2 / 4 字节   | 覆盖全部 Unicode，金融/政务/操作系统强制认证标准                                   |
| **BIG5**    | 中国台湾、香港、澳门 |  **CP950**  |    1 / 2 字节     | 传统繁体中文编码（香港另有 **Big5-HKSCS** 粤语用字扩展）                            |
| **UTF-8**   | 全球 / 互联网   | **CP65001** | 1–4 字节（常用汉字 3B） | **现代新系统唯一推荐**，同时原生无损支持简繁汉字、生僻字与 Emoji                           |

---

## 二、Windows 代码页真相：`ANSI` 到底是什么？

在 Windows 编程与记事本中经常见到 `ANSI`（或 Win32 API 里的 `CP_ACP`）：
- **`ANSI` 并不是一种固定编码，也不是 ASCII！** 它指“当前 Windows 系统区域设置的本地默认单/多字节代码页”：
  - 简体中文 Windows：`CP_ACP` = **CP936**（微软对 GBK 的实现，比标准 GBK 多了 `0x80` 处的欧元符号 `€` 等微小扩展）
  - 繁体中文 Windows：`CP_ACP` = **CP950**（BIG5）
  - 英文 Windows：`CP_ACP` = **CP1252**（Windows-1252）
  - 日文 Windows：`CP_ACP` = **CP932**（Shift_JIS）
- **教训**：永远不要把 `CP_ACP` 当作跨机器交换格式！同一段程序在中文 Windows 上输出 GBK，到了英文 Windows 上会变成完全无法表示中文的 CP1252。

---

## 三、中文编码高频工程与安全坑位

### 1. 尾字节 `0x5C`（`\`）引发的“许功盖”与宽字节 SQL 注入
在 **GBK** 和 **BIG5** 中，双字节汉字的**第二字节允许落在 `0x40`–`0x7E`**，其中就包含 ASCII 反斜杠 **`\`（`0x5C`）**！
- **BIG5 著名的“许功盖”问题**：繁体字“許”（`B3 5C`）、“功”（`A5 5C`）、“蓋”（`BB 5C`）的第二个字节恰好是 `\`！当老旧 C/PHP/Shell 解析器不识别多字节编码、只按单字节扫描转义符时，就会把汉字的后半个字节误当成转义符吃掉后面的引号，导致语法报错或截断。
- **GBK 宽字节 SQL 注入经典原理（`%bf%27`）**：
  1. 攻击者通过 URL 传入 `%bf%27`（字节 `0xBF 0x27`，即高位字节 + 单引号 `'`）。
  2. 服务端防注入函数（如旧版 `addslashes`）在单引号前插入反斜杠 `\`（`0x5C`），字节变成：**`0xBF 0x5C 0x27`**。
  3. 当数据库连接字符集设为 **GBK** 时，数据库按 GBK 解析：`0xBF 0x5C` 恰好组成了一个合法的 GBK 汉字 **“缞”**，于是后面的 **`0x27`（`'`）成功逃逸出来闭合 SQL 语句**！
  - **根本防御**：全链路统一使用 **UTF-8（`utf8mb4`）** + **参数化预编译查询（Prepared Statements）**。

### 2. 繁简转换 ≠ 编码转换
- 很多人误以为用 `iconv -f GBK -t BIG5` 就能把简体转繁体——**大错特错！**
- 编码转换只把同一个字的不同字节表示互换（例如简体“国”在 BIG5 里根本没有对应码位，转换会直接报 `EILSEQ` 失败！）。
- **正确做法**：存储与传输统一用 **UTF-8**（同时包含简体与繁体），若需要简繁字形/词汇转换（如“软件” ↔ “軟體”），应使用 **OpenCC** 等语言学转换库。

### 3. Windows 与 macOS/Linux 互传 ZIP 中文文件名乱码
- Windows 资源管理器传统打包 ZIP 时，未设置 ZIP 头的 **UTF-8 通用标志位（Bit 11）**，直接把 CP936 (GBK) 字节写进文件名。
- macOS / Linux 默认按 UTF-8 解压，导致满屏乱码。
- **解决方法**：
  ```bash
  # Linux / macOS 指定 GBK 解压 Windows ZIP
  unzip -O GBK archive.zip
  # 或使用 7z / ditto / unar 自动探测编码
  unar archive.zip
  ```

### 4. Windows 控制台输出 UTF-8 中文乱码
即使 C++ 程序已按 [[08-execution-character-set|UTF-8 执行字符集]] 编译，Windows CMD 默认代码页仍可能是 936（GBK）：
- 临时命令行切换：`chcp 65001`
- C++ 程序启动时显式切换控制台输入输出代码页：
  ```cpp
  #ifdef _WIN32
  #include <windows.h>
  SetConsoleOutputCP(CP_UTF8);
  SetConsoleCP(CP_UTF8);
  #endif
  ```

---

## 知识关联

- 国标历史与字节范围定义：[[04-gb2312-gbk-gb18030|GB2312/GBK/GB18030]]
- 编译器处理中文源文件的坑位：[[08-execution-character-set|执行字符集]] | [[09-cpp-string-literals-and-char8t|字符串字面量]]
- GBK ↔ UTF-8 跨平台转换实现：[[06-unicode-and-utf-encodings|Unicode]] | [[11-iconv-cpp-raii-wrapper|iconv]] | [[10-transcoding-and-library-selection|常见编码简介]]
