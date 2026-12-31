---
title: 01 - URL 的结构与组成
aliases:
  - 01-URL结构与组成
aliases:
  - URL结构与组成
  - URI与URL
  - RFC 3986
tags:
  - api-research
  - http-fundamentals
  - url
  - uri
  - rfc3986
domain: networking-and-security
topic: api-research
order: 1
status: completed
rfc:
  - RFC 3986
  - RFC 9110
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[02-http-request-and-response]]"
  - "[[04-http-message-elements]]"
  - "[[06-data-formats-json-form-multipart]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
  - "[[06-unicode-and-utf-encodings]]"
  - "[[01-encoding-fundamentals]]"
created: 2026-12-15
updated: 2026-12-31
---

# 01 - URL 的结构与组成

> [!abstract] 核心概要
> 在 HTTP 协议中，一切交互都围绕**资源（Resource）**展开，而 **URL（Uniform Resource Locator）** 是定位与寻址资源的统一入口。本文基于 **RFC 3986** 与 **RFC 9110 Section 4** 拆解 URL 的标准语法组件、百分号编码机制、相对引用解析规则以及 API 工程与安全中的常见解析陷阱。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 下一篇：[[02-http-request-and-response|02-HTTP请求与响应结构]]

---

## 一、URI、URL 与 URN 的关系

在阅读 [[08-http-specs-and-rfc9110-guide|RFC 9110]] 时，规范绝大多数地方使用 **URI** 而非 URL，三者关系如下：

```mermaid
flowchart TD
    URI["URI (Uniform Resource Identifier)<br/>统一资源标识符"] --> URL["URL (Uniform Resource Locator)<br/>统一资源定位符：指出如何访问/位置"]
    URI --> URN["URN (Uniform Resource Name)<br/>统一资源名称：持久且位置无关的命名"]
```

| 概念 | 关注点 | 典型示例 | 说明 |
| :--- | :--- | :--- | :--- |
| **URI** | 标识任何资源（总称） | 上述两者皆属于 URI | RFC 3986 与 RFC 9110 的正式术语 |
| **URL** | 资源**在哪里**及**用什么协议访问** | `https://api.example.com:8443/v1/users?role=admin#profile` | Web 与 API 开发中日常所指 |
| **URN** | 资源**叫什么**（不关心位置） | `urn:isbn:978-0-13-110362-7` | 命名空间持久唯一 |

---

## 二、URL 的标准语法与组件拆解（RFC 3986）

RFC 3986 定义了通用 URI 的 5 大顶层组件：

```text
  https://alice:s3cr3t@api.example.com:8443/v1/users/42?fields=name,email&active=true#bio
  \___/   \_______________________________/\__________/ \___________________________/ \_/
    |                     |                      |                    |                |
  scheme              authority                path                 query          fragment
          \__________/ \_____________/ \__/
               |              |         |
           userinfo         host       port
```

正则化结构形式：
```text
URI = scheme ":" ["//" authority] path ["?" query] ["#" fragment]
authority = [userinfo "@"] host [":" port]
```

### 各组件详解

| 组件                  | 语法定界符               |        是否必选        |       大小写敏感性       | 核心作用与规范细节                                                                                                                                                                |               |
| :------------------ | :------------------ | :----------------: | :----------------: | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
| **Scheme（协议方案）**    | 末尾 `:`              |     必选（绝对 URL）     |  **不敏感**（规范化为小写）   | 指定访问协议，如 `http`、`https`、`ws`、`wss`。在 HTTP/1.1 中决定默认端口与是否启用 TLS（见 [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]）                                                                              |               |
| **Userinfo（用户信息）**  | `//` 后、`@` 前        |         可选         |         敏感         | 形如 `user:pass`。**RFC 9110 Section 4.2.4 明确弃用**在 `http`/`https` URL 中明文携带密码，易泄露在日志、浏览器历史和 `Referer` 中，应改用 `Authorization` 头（见 [[04-http-message-elements|04-HTTP报文要素]]） |               |
| **Host（主机）**        | `@` 后、`:` 或 `/` 前   |     HTTP(S) 必选     | **不敏感**（DNS 域名小写化） | 支持域名（`api.example.com`）、IPv4（`127.0.0.1`）或方括号包裹的 IPv6（`[::1]`）。会被直接放入 HTTP 请求的 `Host` 头（HTTP/2+ 为 `:authority` 伪首部）                                                      |               |
| **Port（端口）**        | `:` 后               |         可选         |         数字         | 省略时采用协议默认端口：`http` 默认 `80`，`https` 默认 `443`                                                                                                                              |               |
| **Path（路径）**        | 首个 `/` 起至 `?` 或 `#` | 可选（HTTP 请求至少为 `/`） |      **通常敏感**      | 层级定位具体资源，由 `/` 分隔段（segment）。注意 `/users` 与 `/users/` 在语义上是两个不同 URI                                                                                                        |               |
| **Query（查询参数）**     | `?` 后至 `#` 前        |         可选         |       **敏感**       | 非层级参数，通常采用 `key=value&key2=value2` 组织，用于过滤、排序、分页、搜索（详见 [[04-http-message-elements#四、Query 参数详解                                                             | Query 参数详解]]） |
| **Fragment（片段标识符）** | `#` 后至末尾            |         可选         |       客户端决定        | **绝不会随 HTTP 请求发送到服务器！** 仅由客户端（浏览器锚点定位、SPA 前端路由）消费                                                                                                                        |               |

> [!warning] 关键事实：Fragment 不会进入 HTTP 报文
> 当浏览器访问 `https://example.com/docs/http#status-codes` 时，发往服务器的 HTTP 请求行（Request-Line）只有：
> `GET /docs/http HTTP/1.1`
> `#status-codes` 留在本地客户端。若需向服务端传递包含 `#` 的字面值，必须先进行百分号编码为 `%23`。

---

## 三、URL 字符集与百分号编码（Percent-Encoding）

URL 本身设计为纯 **US-ASCII** 字符序列（参考底层笔记 [[01-encoding-fundamentals|编码基础知识]] 与 [[06-unicode-and-utf-encodings|Unicode]]）。RFC 3986 将允许出现的字符划分为三类：

1. **非保留字符（Unreserved）**：`A-Z` `a-z` `0-9` `-` `.` `_` `~`
   - 无需编码，编码后与原字符语义等价（例如 `%7E` 等价于 `~`）。
2. **保留字符（Reserved）**：
   - `gen-delims`（组件分隔符）：`:` `/` `?` `#` `[` `]` `@`
   - `sub-delims`（子组件分隔符）：`!` `$` `&` `'` `(` `)` `*` `+` `,` `;` `=`
   - 当这些字符作为**普通数据值**（而非结构分隔符）出现时，**必须编码**。例如查询值包含 `&` 时，不编码会破坏参数拆分。
3. **其他字符（非 ASCII、空格、控制字符等）**：
   - **必须**先按 **UTF-8** 编码为字节序列，再将每个字节表示为 `%XX`（两位十六进制）。

### 编码示例：`中` 与空格

- 汉字 `中` 的 UTF-8 字节为 `0xE4 0xB8 0xAD` → 编码后为 `%E4%B8%AD`。
- **空格编码的经典差异**：
  - 在 **RFC 3986（Path 与通用 URI）** 中，空格编码为 `%20`。
  - 在 **`application/x-www-form-urlencoded`**（HTML 表单与传统 Query 字符串）中，空格常编码为 `+`（详见 [[06-data-formats-json-form-multipart#三、application/x-www-form-urlencoded|application/x-www-form-urlencoded]]）。
  - 工程建议：构造 Path 时使用 `%20`（如 JS `encodeURIComponent`）；解析 Query 时同时兼容 `+` 与 `%20`。

> [!tip] 避免双重编码（Double Encoding）
> 如果已经编码的 `%20` 再次经过编码函数，其中的 `%` 会被编成 `%25`，变成 `%2520`。在网关转发、签名校验（如 [[hmac-overview|HMAC详解]] 对规范化 URL 签名）时，双重编码是高频 Bug 来源。

---

## 四、相对引用与路径规范化

在网页链接、重定向 `Location` 头（见 [[05-http-status-codes|05-HTTP状态码体系]]）中常见相对 URL，RFC 3986 Section 5 定义了基于 Base URI 的解析规则：

假设当前 Base URI 为 `https://api.example.com/v1/orders/123`：

| 相对引用 | 解析结果 | 规则说明 |
| :--- | :--- | :--- |
| `items` | `https://api.example.com/v1/orders/items` | 替换最后一段 |
| `./items` | `https://api.example.com/v1/orders/items` | `.` 表示当前目录 |
| `../users` | `https://api.example.com/v1/users` | `..` 回退上级目录（Dot-segment removal） |
| `/v2/orders` | `https://api.example.com/v2/orders` | 以单 `/` 开头，从根路径替换 |
| `//cdn.example.com/a.js` | `https://cdn.example.com/a.js` | 协议相对 URL（Scheme-relative），继承当前 Scheme |
| `?page=2` | `https://api.example.com/v1/orders/123?page=2` | 仅替换 Query |

---

## 五、URL 如何映射到 HTTP 请求报文

当客户端发起请求时，URL 会被拆分进 HTTP 请求的不同位置（与 [[02-http-request-and-response|02-HTTP请求与响应结构]] 强关联）：

```http
GET /v1/users/42?fields=name,email HTTP/1.1
Host: api.example.com:8443
```

- `scheme` (`https`) → 决定建立 TLS 加密连接与默认端口
- `host` + `port` → 决定 TCP 连接目标，并写入 `Host` 请求头（HTTP/2+ 写入 `:authority`）
- `path` + `?query` → 组合成 HTTP/1.1 的 **origin-form** `request-target`（若经过正向 HTTP 代理，则可能使用包含完整 scheme/host 的 **absolute-form**）
- `fragment` → 丢弃，不发送

---

## 六、安全与解析差异陷阱

不同语言/库（RFC 3986 vs WHATWG URL Standard）对畸形 URL 的宽容解析差异，是 API 安全与逆向（`05-AuthenticationAPISecurity` / `08-APIReverseAnalysis`）的高发战场：

1. **SSRF（服务端请求伪造）绕过**：
   - 利用 `@`（userinfo）：`http://trusted.com@127.0.0.1/admin`，正则检查误判 Host 为 `trusted.com`，实际请求发往 `127.0.0.1`。
   - 反斜杠差异：`http://127.0.0.1\@trusted.com`，部分解析器将 `\` 当作 `/` 切分路径。
2. **Open Redirect（开放重定向）**：
   - 校验回调参数仅检查是否以 `/` 开头，攻击者传入 `//evil.com`，浏览器将其视为协议相对 URL 跳转至外部站。
3. **路径穿越（Path Traversal）与鉴权绕过**：
   - 反向代理（Nginx）与后端框架对 `/public/../admin` 或 `/admin%2f..` 的规范化时机不一致，导致网关放行而后端访问受限路由。
4. **URL 长度限制**：
   - RFC 9110 未强制规定上限，但建议服务端至少支持 8000 字节；实际生产中常见代理/CDN 上限在 **2KB–8KB**，超长数据应放入 Request Body（见 [[04-http-message-elements|04-HTTP报文要素]]），超长请求服务端应返回 `414 URI Too Long`（见 [[05-http-status-codes|05-HTTP状态码体系]]）。

---

## 知识关联与动手实验

- **标准原文对照**：[[08-http-specs-and-rfc9110-guide#RFC 9110 核心章节导读|08-HTTP规范体系与RFC9110导读]]（Section 4: HTTP-Related URI Schemes）
- **立即动手验证**：[[09-http-debugging-httpie-httpbin#实验一：URL 结构、Query 与百分号编码|09-HTTP调试与实验手册]]
- **底层编码延伸**：[[06-unicode-and-utf-encodings|Unicode]]、[[01-encoding-fundamentals|编码基础知识]]

---

**导航**：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[02-http-request-and-response|下一篇：HTTP Request / Response →]]
