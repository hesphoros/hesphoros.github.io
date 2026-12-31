---
title: 02 - HTTP Request 与 Response 报文结构
aliases:
  - 02-HTTP请求与响应结构
aliases:
  - HTTP请求与响应结构
  - HTTP Request Response
  - HTTP报文结构
tags:
  - api-research
  - http-fundamentals
  - http-message
  - rfc9110
  - rfc9112
domain: networking-and-security
topic: api-research
order: 2
status: completed
rfc:
  - RFC 9110
  - RFC 9112
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[01-url-structure]]"
  - "[[03-http-method-semantics]]"
  - "[[04-http-message-elements]]"
  - "[[05-http-status-codes]]"
  - "[[07-https-tls-and-http-evolution]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
created: 2026-12-15
updated: 2026-12-31
---

# 02 - HTTP Request 与 Response 报文结构

> [!abstract] 核心概要
> HTTP 是一个**无状态（Stateless）、请求-响应（Request-Response）**驱动的应用层协议。RFC 9110 将 HTTP 的**抽象消息语义**与具体传输版本解耦，而 RFC 9112 定义了最直观的 **HTTP/1.1 文本报文格式**。掌握报文结构是后续调试（HTTPie/curl）、抓包（Wireshark/mitmproxy）与排查传输故障的基石。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 上一篇：[[01-url-structure|01-URL结构与组成]] | 下一篇：[[03-http-method-semantics|03-HTTP方法语义]]

---

## 一、HTTP 交互模型与完整生命周期

一次完整的 HTTP(S) 请求从发起到收到响应，跨越多个网络层次：

```mermaid
sequenceDiagram
    autonumber
    participant C as Client (浏览器 / HTTPie / App)
    participant DNS as DNS Resolver
    participant S as Server (Nginx / API Gateway)

    C->>DNS: 1. 解析 Host 域名 -> IP
    DNS-->>C: 返回 A / AAAA 记录
    C->>S: 2. TCP 三次握手 (SYN / SYN-ACK / ACK)
    Note over C,S: 3. 若为 HTTPS，执行 TLS 握手与 ALPN 协商
    C->>S: 4. 发送 HTTP Request 报文
    Note right of S: 路由、鉴权、业务处理、组装响应
    S-->>C: 5. 返回 HTTP Response 报文
    Note over C,S: 6. Keep-Alive 复用连接或 TCP 挥手关闭
```

### 为什么说 HTTP 是“无状态”的？
- 协议本身不会在服务端为连续两个请求自动保存上下文记忆：第二个请求并不知道第一个请求是谁发的。
- 业务需要的“登录态 / 购物车状态”，是通过在报文中显式携带凭证实现的，例如 `Cookie` 或 `Authorization` 头（详见 [[04-http-message-elements|04-HTTP报文要素]] 与 [[token-overview|Token全景速览]]）。

---

## 二、HTTP/1.1 报文通用结构（RFC 9112）

无论请求还是响应，HTTP/1.1 报文在字节流上都由 **四个部分** 组成，行尾严格使用 **`CRLF`（`\r\n`）** 分隔：

```text
+--------------------------------------------------+
| Start-Line (起始行: Request-Line 或 Status-Line)   |  <-- 末尾 \r\n
+--------------------------------------------------+
| Header-Field-1: Value-1                          |  <-- 末尾 \r\n
| Header-Field-2: Value-2                          |  <-- 末尾 \r\n
| ...                                              |
+--------------------------------------------------+
| (空行：仅包含一个 \r\n，标识头部结束、主体开始)       |  <-- \r\n
+--------------------------------------------------+
| Message Body (消息体 / Payload，可选)              |  <-- 字节流（JSON/HTML/二进制等）
+--------------------------------------------------+
```

---

## 三、HTTP Request（请求报文）解剖

一个真实的 HTTP/1.1 POST 请求报文如下：

```http
POST /v1/users?notify=true HTTP/1.1\r\n
Host: api.example.com\r\n
User-Agent: HTTPie/3.2.2\r\n
Accept: application/json\r\n
Content-Type: application/json; charset=utf-8\r\n
Content-Length: 43\r\n
\r\n
{"username":"hesphoros","role":"engineer"}
```

### 1. 请求行（Request-Line）
语法：`method SP request-target SP HTTP-version CRLF`
- **`method`**：请求方法，全大写且大小写敏感，如 `GET`、`POST`、`PUT`、`PATCH`、`DELETE`（详见 [[03-http-method-semantics|03-HTTP方法语义]]）。
- **`request-target`**：目标资源，由 [[01-url-structure|URL]] 转换而来，RFC 9112 定义了 4 种合法形式：

| 形式 | 示例 | 典型使用场景 |
| :--- | :--- | :--- |
| **origin-form** | `/v1/users?notify=true` | 最常见，直接向源站或反向代理发起请求 |
| **absolute-form** | `http://api.example.com/v1/users` | 通过**正向 HTTP 代理**发请求时，告知代理真实目标 |
| **authority-form** | `api.example.com:443` | 仅用于 `CONNECT` 方法建立 HTTPS 代理隧道 |
| **asterisk-form** | `*` | 仅用于 `OPTIONS * HTTP/1.1` 查询服务器整体能力 |

- **`HTTP-version`**：如 `HTTP/1.1`（在 HTTP/2 与 HTTP/3 中不再使用文本起始行，改为二进制伪首部 `:method`、`:path`、`:scheme`、`:authority`，见 [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]）。

### 2. 请求头与请求体
- **`Host` 首部在 HTTP/1.1 中是强制必选的**（缺失时服务端必须返回 `400 Bad Request`），用于支持同一 IP 托管多个虚拟主机（Virtual Hosting）。
- 请求头详情见 [[04-http-message-elements|04-HTTP报文要素]]；请求体格式见 [[06-data-formats-json-form-multipart|06-数据格式与编码]]。

---

## 四、HTTP Response（响应报文）解剖

服务端返回的完整 HTTP/1.1 响应报文示例：

```http
HTTP/1.1 201 Created\r\n
Date: Tue, 15 Dec 2026 09:30:00 GMT\r\n
Content-Type: application/json; charset=utf-8\r\n
Content-Length: 56\r\n
Location: /v1/users/10086\r\n
Cache-Control: no-store\r\n
\r\n
{"id":10086,"username":"hesphoros","status":"active"}
```

### 状态行（Status-Line）
语法：`HTTP-version SP status-code [ SP reason-phrase ] CRLF`
- **`status-code`**：三位数字状态码，决定客户端如何解析后续行为（详见 [[05-http-status-codes|05-HTTP状态码体系]]）。
- **`reason-phrase`**：给人看的可选短语（如 `OK`、`Created`、`Not Found`）。客户端程序**绝不应依赖 Reason-Phrase 做逻辑判断**；HTTP/2 与 HTTP/3 已彻底移除 Reason-Phrase。

---

## 五、消息边界判定：怎么知道 Body 在哪里结束？

HTTP 运行在面向字节流的 TCP 连接之上（尤其是开启 `Keep-Alive` 复用同一条连接发多个请求时），接收方必须精确判定一条报文的 Body 长度，否则会发生**粘包/拆包错位**。

RFC 9112 Section 6.3 规定了两种核心定界机制：

### 1. 定长传输：`Content-Length`
- 明确告知接收方 Body 占多少个**字节（Octets，不是字符数！）**。
- 适用场景：发送前已知完整大小的 JSON、图片、静态文件。

### 2. 分块传输编码：`Transfer-Encoding: chunked`
- 发送前不知道总长度（如流式生成响应、AI SSE 输出、实时压缩大文件）时使用。
- 将 Body 切成若干块，每块格式为：`十六进制长度\r\n数据\r\n`，最后以 `0\r\n\r\n` 结束：

```http
HTTP/1.1 200 OK
Content-Type: text/plain
Transfer-Encoding: chunked

5\r\n
Hello\r\n
7\r\n
, World\r\n
0\r\n
\r\n
```

> [!warning] 安全视角：HTTP 请求走私（HTTP Request Smuggling）
> 当请求报文中**同时**出现 `Content-Length` 和 `Transfer-Encoding: chunked` 时，RFC 9112 明确规定：**`Transfer-Encoding` 优先级高于 `Content-Length`**，且代理应直接拒绝这类歧义报文。
> 如果前端代理（如 CDN/LB）与后端源站对两者优先级解析不一致（如 CL.TE 或 TE.CL），攻击者就能将第二个恶意请求“走私”藏在第一个请求的 Body 中，污染其他用户的响应或绕过鉴权。

### 3. 明确无 Body 的响应
以下响应按照规范**永远不含 Message Body**（即使带有 `Content-Length` 也不应读取主体）：
- `HEAD` 请求的任何响应
- `1xx`（信息响应）、`204 No Content`、`304 Not Modified`

---

## 六、连接管理：短连接、Keep-Alive 与 Pipelining

| 机制 | 所属版本 | 工作方式 | 核心特征与局限 |
| :--- | :---: | :--- | :--- |
| **短连接（Non-persistent）** | HTTP/1.0 默认 | 1 次请求响应 = 1 次 TCP 握手与挥手 | 频繁 TCP/TLS 握手开销巨大，慢启动浪费带宽 |
| **持久连接（Keep-Alive）** | HTTP/1.1 默认 | 复用同一 TCP 连接串行发送多个请求（`Connection: keep-alive`） | 显著降低延迟；但同一连接上必须**先收到响应 1 才能发请求 2** |
| **管线化（Pipelining）** | HTTP/1.1 可选（已废弃） | 不等响应 1 返回就连续发请求 2、3 | 服务端仍须**按顺序**返回响应 1、2、3，导致严重的**应用层队头阻塞（HOL Blocking）**，现代浏览器默认禁用 |

正是 HTTP/1.1 持久连接下的串行瓶颈，直接催生了 **HTTP/2 多路复用** 与 **HTTP/3 QUIC**（详见 [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]）。

---

## 知识关联与动手实验

- **标准原文对照**：[[08-http-specs-and-rfc9110-guide#RFC 9110 核心章节导读|08-HTTP规范体系与RFC9110导读]]（RFC 9110 Section 6 + RFC 9112 Message Syntax）
- **立即动手验证**：[[09-http-debugging-httpie-httpbin#实验二：观察完整 HTTP Request / Response 报文|09-HTTP调试与实验手册]]
- **深入拆解报文各部分**：[[03-http-method-semantics|03-HTTP方法语义]]、[[04-http-message-elements|04-HTTP报文要素]]、[[05-http-status-codes|05-HTTP状态码体系]]

---

**导航**：[[01-url-structure|← 上一篇：URL 的结构与组成]] | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[03-http-method-semantics|下一篇：HTTP 方法语义 →]]
