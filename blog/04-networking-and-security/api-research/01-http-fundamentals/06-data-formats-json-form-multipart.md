---
title: 06 - 数据格式与编码：JSON、Form、Multipart
aliases:
  - 06-数据格式与编码-JSON-Form-Multipart
aliases:
  - JSON Form Multipart
  - HTTP数据格式与编码
  - Content-Type详解
tags:
  - api-research
  - http-fundamentals
  - json
  - form-urlencoded
  - multipart
  - mime
  - rfc8259
  - rfc7578
domain: networking-and-security
topic: api-research
order: 6
status: completed
rfc:
  - RFC 8259
  - RFC 7578
  - RFC 9110
  - RFC 5987
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[01-url-structure]]"
  - "[[02-http-request-and-response]]"
  - "[[03-http-method-semantics]]"
  - "[[04-http-message-elements]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[01-encoding-fundamentals]]"
created: 2026-12-15
updated: 2026-12-31
---

# 06 - 数据格式与编码：JSON、Form、Multipart

> [!abstract] 核心概要
> HTTP Body 本质上只是一串**无类型的原始字节流**，接收方能够正确解析它，完全依赖 `Content-Type` 首部声明的**媒体类型（MIME Type）**。在现代 Web 与 API 工程中，最核心的三种请求负载编码格式分别是 **`application/json`**、**`application/x-www-form-urlencoded`** 与 **`multipart/form-data`**。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 上一篇：[[05-http-status-codes|05-HTTP状态码体系]] | 下一篇：[[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]

---

## 一、媒体类型（MIME Type）与 `Content-Type` 语法

RFC 9110 Section 8.3 定义 `Content-Type` 语法：

```text
Content-Type: type "/" subtype *( ";" parameter )
```

常见示例：
- `application/json; charset=utf-8`
- `application/x-www-form-urlencoded`
- `multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW`
- `application/octet-stream`（通用原始二进制流，常用于单文件直传或下载）
- `text/event-stream`（Server-Sent Events / SSE 流式推送）

> [!warning] Content-Type 不匹配会怎样？
> 如果客户端发送 JSON 文本却漏设 `Content-Type`（或错设为 `text/plain`），严格的服务端会拒绝解析并返回 **`415 Unsupported Media Type`**（见 [[05-http-status-codes|05-HTTP状态码体系]]）。

---

## 二、application/json（现代 API 事实标准）

遵循 **RFC 8259**，用于传输任意层级嵌套的结构化数据。

### 原始报文示例
```http
POST /v1/orders HTTP/1.1
Host: api.example.com
Content-Type: application/json
Content-Length: 109

{
  "user_id": "9007199254740993",
  "items": [
    { "sku": "BOOK-9110", "qty": 2 }
  ],
  "express": true
}
```

### 核心规范与工程坑位
1. **字符编码**：RFC 8259 Section 8.1 规定在开放网络中交换的 JSON **必须使用 UTF-8 编码**，因此现代规范中 `application/json` 不再强制附加 `; charset=utf-8`（加上亦兼容）。参考底层笔记：[[06-unicode-and-utf-encodings|Unicode]]。
2. **原生类型丰富**：支持对象 `{}`、数组 `[]`、字符串、数值、布尔 `true/false`、`null`（无需像 Form 那样一切皆字符串）。
3. **三大高频坑位**：
   - **64 位大整数精度丢失**：JavaScript `Number` 遵循 IEEE 754 双精度浮点，安全整数上限为 `2^53 - 1`（`9007199254740991`）。后端雪花算法生成的 64 位 ID（如 `int64`）传给前端时，**必须序列化为字符串**！
   - **无原生日期与二进制类型**：日期统一推荐使用 **ISO 8601 / RFC 3339**（如 `2026-12-15T17:30:00Z`）或 Unix 毫秒时间戳；若硬要把二进制放进 JSON 需用 **Base64** 编码，会导致体积膨胀 **~33%**，大文件绝不应走 JSON Base64。
   - **严格语法**：不允许尾逗号、不允许单引号键名、不允许注释。
4. **流式变体**：批量导出或日志流常使用 **NDJSON / JSON Lines**（`application/x-ndjson`），每行一个独立 JSON 对象，配合 `Transfer-Encoding: chunked` 边收边解析。

---

## 三、application/x-www-form-urlencoded

HTML `<form method="POST">` 的默认提交格式，也常见于 **OAuth 2.0 Token Endpoint**（RFC 6749 明确规定 `POST /oauth/token` 使用此格式）以及各类传统接口与支付回调。

### 原始报文示例
```http
POST /oauth/token HTTP/1.1
Host: auth.example.com
Content-Type: application/x-www-form-urlencoded
Content-Length: 79

grant_type=client_credentials&scope=read+write&note=%E6%B5%8B%E8%AF%95%26%E9%AA%8C%E8%AF%81
```

### 编码机制与细节
- 结构与 URL Query（见 [[01-url-structure#三、URL 字符集与百分号编码（Percent-Encoding）|01-URL结构与组成]]）几乎相同：`key=value` 之间以 `&` 拼接。
- **关键编码差异**：
  - 空格编码为 **`+`**（而非 RFC 3986 的 `%20`），字面 `+` 号被编码为 `%2B`。
  - 非 ASCII 字符（如中文 `测试`）按 UTF-8 转成 `%XX`。
- **优缺点**：
  - ✅ 简单、轻量、属于浏览器 **CORS 简单请求**（不触发 `OPTIONS` 预检，但这也意味着**容易成为 CSRF 攻击载体**！）。
  - ❌ 天然扁平，缺乏类型信息（`"true"`、`"123"` 全是字符串），表达嵌套对象或数组非常丑陋；绝对不适合上传二进制文件（百分号编码会让每个非 ASCII 字节膨胀 3 倍！）。

---

## 四、multipart/form-data（文件上传与混合负载）

遵循 **RFC 7578**，专为**同时上传普通表单字段 + 一个或多个二进制文件**设计。它把单个 HTTP Body 通过唯一的分隔边界（`boundary`）切分成多个独立片段（Part），每个 Part 都拥有自己的局部首部与原始二进制字节流，**无需对二进制文件做 Base64 或百分号编码**，传输效率极高。

### 原始报文逐行解剖
```http
POST /v1/avatars HTTP/1.1
Host: api.example.com
Content-Type: multipart/form-data; boundary=----Boundary9110
Content-Length: 412

------Boundary9110\r\n
Content-Disposition: form-data; name="username"\r\n
\r\n
hesphoros\r\n
------Boundary9110\r\n
Content-Disposition: form-data; name="avatar"; filename="logo.png"; filename*=UTF-8''%E5%A4%B4%E5%83%8F.png\r\n
Content-Type: image/png\r\n
\r\n
<原始 PNG 二进制字节流，未经 Base64 膨胀>\r\n
------Boundary9110--\r\n
```

### 必须牢记的 4 条 `boundary` 铁律
1. **声明与使用相差两个横杠 `--`**：
   - 请求头里写：`boundary=----Boundary9110`
   - 每个 Part 开头写：`--` + boundary（即 `------Boundary9110`）
   - 整个 Body 结束写：`--` + boundary + `--`（即 `------Boundary9110--`）
2. **换行符必须为 `\r\n`**：每个 Part 的头部与内容之间同样用空行 `\r\n\r\n` 分隔。
3. **唯一性**：`boundary` 字符串不得出现在任何 Part 的正文数据中（客户端库通常随机生成高熵串）。
4. **切勿手写 `Content-Type: multipart/form-data` 而省略 `boundary`**：在前端 `fetch` + `FormData` 或 HTTPie 中，让客户端库自动生成完整的 `Content-Type`（带 `boundary`），手动硬编码 `Content-Type: multipart/form-data` 会丢掉 `boundary` 导致服务端解析失败！

### 中文文件名乱码问题（RFC 5987）
早期 HTTP 首部只允许 ASCII，直接写 `filename="头像.png"` 容易乱码。标准兼容写法是在 `Content-Disposition` 中同时提供：
- `filename="fallback.png"`（ASCII 兜底）
- `filename*=UTF-8''%E5%A4%B4%E5%83%8F.png`（RFC 5987 扩展参数，现代浏览器与服务端优先解析）

---

## 五、三大格式全景对比与选型指南

| 对比维度 | `application/json` | `application/x-www-form-urlencoded` | `multipart/form-data` |
| :--- | :--- | :--- | :--- |
| **数据结构能力** | ⭐⭐⭐ 任意嵌套对象、数组、原生类型 | ⭐ 扁平键值，全为字符串 | ⭐⭐ 多字段混合，单 Part 可嵌套 JSON |
| **二进制/文件上传** | ❌ 需 Base64（膨胀 ~33%） | ❌ 百分号编码（膨胀高达 ~300%） | ⭐⭐⭐ 原始二进制直传（仅微小 boundary 开销） |
| **可读性与调试** | ⭐⭐⭐ 极佳 | ⭐⭐ 较差（大量 `%XX` 转义） | ⭐⭐ 结构清晰但含二进制不可读段 |
| **触发浏览器 CORS 预检** | ✅ 会触发 `OPTIONS` | ❌ 不触发（简单请求） | ❌ 不触发（简单请求） |
| **典型适用场景** | 绝大多数 REST / 现代前后端 API | HTML 简单表单、OAuth2 Token 交换、老接口 | 文件/图片/音视频上传 + 附带元数据 |

> [!tip] 超大文件上传的进阶选型
> 若上传数百 MB / 数 GB 文件（如对象存储 S3/OSS 直传），除了 `multipart/form-data`，工程上更常采用 **分片直传（Chunked Upload）** + `PUT` + `application/octet-stream` + `Content-Range` 或预签名 URL，配合断点续传与 MD5/SHA-256 校验。

---

## 知识关联与动手实验

- **标准原文对照**：[[08-http-specs-and-rfc9110-guide#延伸核心 RFC 索引|08-HTTP规范体系与RFC9110导读]]（RFC 8259 / RFC 7578 / RFC 9110 Section 8）
- **立即动手验证**：[[09-http-debugging-httpie-httpbin#实验六：JSON、Form 与 Multipart 报文对比|09-HTTP调试与实验手册]]
- **底层字符集参考**：[[06-unicode-and-utf-encodings|Unicode]]、[[01-encoding-fundamentals|编码基础知识]]

---

**导航**：[[05-http-status-codes|← 上一篇：HTTP 状态码体系]] | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[07-https-tls-and-http-evolution|下一篇：HTTPS、TLS、HTTP/2、HTTP/3 →]]
