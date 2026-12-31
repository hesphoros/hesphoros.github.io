---
title: ASCII Table（完整对照表与协议控制字符速查）
aliases:
  - ASCII Table
aliases:
  - ASCII码表
  - ASCII对照表
tags:
  - character-encoding
  - ascii
  - reference
domain: cs-fundamentals
topic: character-encoding
status: completed
related:
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[03-ascii-and-non-ascii-evolution]]"
  - "[[01-encoding-fundamentals]]"
  - "[[01-url-structure]]"
  - "[[02-http-request-and-response]]"
created: 2026-03-01
updated: 2026-12-31
---

# ASCII Table

> [!abstract] 核心概要
> **ASCII（American Standard Code for Information Interchange，美国信息交换标准代码）** 是 7-bit 字符编码标准，共定义 **128 个字符（`0x00`–`0x7F`）**，包括 **33 个不可打印控制字符**（`0–31` 与 `127`）和 **95 个可打印字符**（`32–126`）。它是 UTF-8、GBK、HTTP、JSON、URL 等所有现代协议与编码的共同子集。

所属目录：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | 原理演进：[[03-ascii-and-non-ascii-evolution|ASCII与非ASCII编码]] | 总纲：[[01-encoding-fundamentals|编码基础知识]]

---

## 一、ASCII 完整对照表（0 – 127）

| dec  | oct  | hex  | ch                        | dec  | oct  | hex  | ch      | dec  | oct  | hex  | ch   | dec  | oct  | hex  | ch           |
| ---- | ---- | ---- | ------------------------- | ---- | ---- | ---- | ------- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ------------ |
| 0    | 0    | 00   | NUL (null)                | 32   | 40   | 20   | (space) | 64   | 100  | 40   | @    | 96   | 140  | 60   | `` ` ``      |
| 1    | 1    | 01   | SOH (start of header)     | 33   | 41   | 21   | !       | 65   | 101  | 41   | A    | 97   | 141  | 61   | a            |
| 2    | 2    | 02   | STX (start of text)       | 34   | 42   | 22   | "       | 66   | 102  | 42   | B    | 98   | 142  | 62   | b            |
| 3    | 3    | 03   | ETX (end of text)         | 35   | 43   | 23   | #       | 67   | 103  | 43   | C    | 99   | 143  | 63   | c            |
| 4    | 4    | 04   | EOT (end of transmission) | 36   | 44   | 24   | $       | 68   | 104  | 44   | D    | 100  | 144  | 64   | d            |
| 5    | 5    | 05   | ENQ (enquiry)             | 37   | 45   | 25   | %       | 69   | 105  | 45   | E    | 101  | 145  | 65   | e            |
| 6    | 6    | 06   | ACK (acknowledge)         | 38   | 46   | 26   | &       | 70   | 106  | 46   | F    | 102  | 146  | 66   | f            |
| 7    | 7    | 07   | BEL (bell)                | 39   | 47   | 27   | '       | 71   | 107  | 47   | G    | 103  | 147  | 67   | g            |
| 8    | 10   | 08   | BS (backspace)            | 40   | 50   | 28   | (       | 72   | 110  | 48   | H    | 104  | 150  | 68   | h            |
| 9    | 11   | 09   | HT (horizontal tab)       | 41   | 51   | 29   | )       | 73   | 111  | 49   | I    | 105  | 151  | 69   | i            |
| 10   | 12   | 0a   | LF (line feed - new line) | 42   | 52   | 2a   | *       | 74   | 112  | 4a   | J    | 106  | 152  | 6a   | j            |
| 11   | 13   | 0b   | VT (vertical tab)         | 43   | 53   | 2b   | +       | 75   | 113  | 4b   | K    | 107  | 153  | 6b   | k            |
| 12   | 14   | 0c   | FF (form feed - new page) | 44   | 54   | 2c   | ,       | 76   | 114  | 4c   | L    | 108  | 154  | 6c   | l            |
| 13   | 15   | 0d   | CR (carriage return)      | 45   | 55   | 2d   | -       | 77   | 115  | 4d   | M    | 109  | 155  | 6d   | m            |
| 14   | 16   | 0e   | SO (shift out)            | 46   | 56   | 2e   | .       | 78   | 116  | 4e   | N    | 110  | 156  | 6e   | n            |
| 15   | 17   | 0f   | SI (shift in)             | 47   | 57   | 2f   | /       | 79   | 117  | 4f   | O    | 111  | 157  | 6f   | o            |
| 16   | 20   | 10   | DLE (data link escape)    | 48   | 60   | 30   | 0       | 80   | 120  | 50   | P    | 112  | 160  | 70   | p            |
| 17   | 21   | 11   | DC1 (device control 1)    | 49   | 61   | 31   | 1       | 81   | 121  | 51   | Q    | 113  | 161  | 71   | q            |
| 18   | 22   | 12   | DC2 (device control 2)    | 50   | 62   | 32   | 2       | 82   | 122  | 52   | R    | 114  | 162  | 72   | r            |
| 19   | 23   | 13   | DC3 (device control 3)    | 51   | 63   | 33   | 3       | 83   | 123  | 53   | S    | 115  | 163  | 73   | s            |
| 20   | 24   | 14   | DC4 (device control 4)    | 52   | 64   | 34   | 4       | 84   | 124  | 54   | T    | 116  | 164  | 74   | t            |
| 21   | 25   | 15   | NAK (negative ack)        | 53   | 65   | 35   | 5       | 85   | 125  | 55   | U    | 117  | 165  | 75   | u            |
| 22   | 26   | 16   | SYN (synchronous idle)    | 54   | 66   | 36   | 6       | 86   | 126  | 56   | V    | 118  | 166  | 76   | v            |
| 23   | 27   | 17   | ETB (end transmission)    | 55   | 67   | 37   | 7       | 87   | 127  | 57   | W    | 119  | 167  | 77   | w            |
| 24   | 30   | 18   | CAN (cancel)              | 56   | 70   | 38   | 8       | 88   | 130  | 58   | X    | 120  | 170  | 78   | x            |
| 25   | 31   | 19   | EM (end of medium)        | 57   | 71   | 39   | 9       | 89   | 131  | 59   | Y    | 121  | 171  | 79   | y            |
| 26   | 32   | 1a   | SUB (substitute)          | 58   | 72   | 3a   | :       | 90   | 132  | 5a   | Z    | 122  | 172  | 7a   | z            |
| 27   | 33   | 1b   | ESC (escape)              | 59   | 73   | 3b   | ;       | 91   | 133  | 5b   | [    | 123  | 173  | 7b   | {            |
| 28   | 34   | 1c   | FS (file separator)       | 60   | 74   | 3c   | <       | 92   | 134  | 5c   | `\`  | 124  | 174  | 7c   | `\|`         |
| 29   | 35   | 1d   | GS (group separator)      | 61   | 75   | 3d   | =       | 93   | 135  | 5d   | ]    | 125  | 175  | 7d   | }            |
| 30   | 36   | 1e   | RS (record separator)     | 62   | 76   | 3e   | >       | 94   | 136  | 5e   | ^    | 126  | 176  | 7e   | ~            |
| 31   | 37   | 1f   | US (unit separator)       | 63   | 77   | 3f   | ?       | 95   | 137  | 5f   | _    | 127  | 177  | 7f   | DEL (delete) |

---

## 二、区间结构与位运算巧思

ASCII 的排布并非随意，而是在二进制位设计上高度对称：

| 十进制范围 | 十六进制范围 | 分组说明 | 记忆与编程技巧 |
| :--- | :--- | :--- | :--- |
| `0 – 31` | `0x00 – 0x1F` | C0 控制字符 | `Ctrl + A` 对应 `0x01`，`Ctrl + C` 对应 `0x03`（`ETX`，中断信号） |
| `32` | `0x20` | 空格 `SPACE` | 最小可打印字符；URL 中编码为 `%20` 或 Form 中为 `+`（见 [[01-url-structure|01-URL结构与组成]]） |
| `48 – 57` | `0x30 – 0x39` | 数字 `'0'` – `'9'` | 低 4 位恰好等于数值本身：`c - '0'` 或 `c & 0x0F` |
| `65 – 90` | `0x41 – 0x5A` | 大写 `'A'` – `'Z'` | 第 5 位（`0x20`）为 `0` |
| `97 – 122` | `0x61 – 0x7A` | 小写 `'a'` – `'z'` | 第 5 位（`0x20`）为 `1`；与对应大写字母恰好差 **`32`（`0x20`）** |
| `127` | `0x7F` | `DEL` 控制字符 | 二进制 `0111 1111`，历史上用于纸带全打孔抹除字符 |

```c
// ASCII 字母位运算小技巧（前提：已知 c 为英文字母）
char lower = c | 0x20;    // 'A' (0x41) -> 'a' (0x61)
char upper = c & ~0x20;   // 'a' (0x61) -> 'A' (0x41)
char flip  = c ^ 0x20;    // 大小写互转
```

---

## 三、开发与网络协议中最关键的 6 个控制字符

| 字符        |  十六进制  |      转义写法       | 工程与协议核心意义                                                                                                                |
| :-------- | :----: | :-------------: | :----------------------------------------------------------------------------------------------------------------------- |
| **`NUL`** | `0x00` |      `\0`       | C 字符串终止符；Web/安全中需防 **Null Byte Injection（`%00` 截断攻击）**                                                                   |
| **`HT`**  | `0x09` |      `\t`       | 水平制表符；HTTP 首部可选空白（OWS）由 `SP (0x20)` 与 `HTAB (0x09)` 组成                                                                   |
| **`LF`**  | `0x0A` |      `\n`       | Unix / Linux / macOS 换行符                                                                                                 |
| **`CR`**  | `0x0D` |      `\r`       | 回车符；与 `LF` 组成 **`CRLF`（`\r\n`）**，是 Windows 换行符及 **HTTP/1.1、SMTP、FTP 协议标准行尾**（见 [[02-http-request-and-response|02-HTTP请求与响应结构]]），也是 **CRLF 响应拆分攻击**的根源 |
| **`ESC`** | `0x1B` | `\x1b` / `\033` | ANSI 终端转义序列前导符（如 `\x1b[32mGreen\x1b[0m` 控制彩色日志输出）                                                                        |
| **`\`**   | `0x5C` |      `\\`       | C/JSON/Shell 转义符；在 GBK / Shift_JIS 等双字节编码中可能作为汉字第二字节出现，引发**宽字节注入与字符串截断坑**（见 [[05-chinese-encodings-gbk-big5|Chinese编码(GBK等)]]）                         |

---

## 知识关联

- 上层总览：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | [[01-encoding-fundamentals|编码基础知识]]
- 历史演进：[[03-ascii-and-non-ascii-evolution|ASCII与非ASCII编码]]
- 协议应用：[[01-url-structure|01-URL结构与组成]]、[[02-http-request-and-response|02-HTTP请求与响应结构]]
