---
title: 04 - HTTP 报文要素：Headers、Cookies、Query、Body
aliases:
  - 04-HTTP报文要素-Headers-Cookies-Query-Body
aliases:
  - Headers Cookies Query Body
  - HTTP报文要素
  - HTTP Headers
  - HTTP Cookies
tags:
  - api-research
  - http-fundamentals
  - headers
  - cookies
  - query
  - body
  - rfc9110
  - rfc6265
domain: networking-and-security
topic: api-research
order: 4
status: completed
rfc:
  - RFC 9110
  - RFC 9111
  - RFC 6265
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[01-url-structure]]"
  - "[[02-http-request-and-response]]"
  - "[[03-http-method-semantics]]"
  - "[[05-http-status-codes]]"
  - "[[06-data-formats-json-form-multipart]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
  - "[[token-overview]]"
  - "[[hmac-overview]]"
created: 2026-12-15
updated: 2026-12-31
---

# 04 - HTTP 报文要素：Headers、Cookies、Query、Body

> [!abstract] 核心概要
> 客户端与服务端交换的信息，分布在 HTTP 请求与响应的四个核心载体：**Headers（首部元数据）**、**Cookies（有状态会话凭证）**、**Query（URL 查询参数）** 和 **Body（业务消息体）**。明确它们的协议规范、安全边界与选型原则，是设计优雅 API、排查跨域/缓存问题以及分析抓包流量的关键。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 上一篇：[[03-http-method-semantics|03-HTTP方法语义]] | 下一篇：[[05-http-status-codes|05-HTTP状态码体系]]

---

## 一、四大要素全景定位对比

| 维度 | Headers | Cookies | Query | Body |
| :--- | :--- | :--- | :--- | :--- |
| **物理位置** | 请求/响应头区块 | 本质是特殊的 `Cookie` / `Set-Cookie` 头 | URL `?` 之后（请求行） | 空行 `\r\n` 之后 |
| **核心职责** | 控制协议行为与传输元数据（格式、缓存、鉴权、代理） | 在无状态 HTTP 上维持浏览器端会话态与偏好 | 资源过滤、排序、分页、检索条件 | 业务实体数据、表单、JSON、文件二进制流 |
| **数据形态** | ASCII 键值对 | `name=value; Attr...` 键值对 | 扁平 `k=v&...`（需百分号编码） | 任意结构化（JSON）或二进制（Multipart） |
| **大小限制** | 常见网关限制单头 4KB–8KB，总头 8KB–64KB | 单条 ~4KB，单域条数受限（约 50+） | 整条 URL 通常受限 2KB–8KB | 理论上无上限（受网关 `client_max_body_size` 控制） |
| **可见性与日志** | 默认不入浏览器历史，但网关可能按需记录 | 浏览器自动附带，易受 CSRF/XSS 威胁 | **暴露在地址栏、历史、访问日志与 `Referer`** | 默认不记录在 Nginx 标准 access log |
| **典型示例** | `Authorization: Bearer ...`、`Accept` | `Set-Cookie: sid=xyz; HttpOnly; Secure` | `?status=open&page=2&sort=-created_at` | `{"title":"RFC 9110","tags":["http"]}` |

---

## 二、Headers（首部字段）体系详解

### 1. 语法规范（RFC 9110 Section 5）
- 格式：`field-name ":" OWS field-value OWS`（OWS = 可选空白）。
- **字段名大小写不敏感**：`Content-Type`、`content-type`、`CONTENT-TYPE` 语义完全等价；HTTP/2 与 HTTP/3 强制规范化为**全小写**。
- **自定义首部不再强制 `X-` 前缀**（RFC 6648 已废止 `X-` 约定，但历史习惯如 `X-Request-Id`、`X-Forwarded-For` 仍广泛存在）。
- **Hop-by-Hop（逐跳首部） vs End-to-End（端到端首部）**：
  - `Connection`、`Keep-Alive`、`Transfer-Encoding`、`TE`、`Upgrade` 属于**逐跳首部**，仅对当前相邻两跳有效，代理转发时必须剥离。
  - 其余绝大多数首部为**端到端首部**，穿透代理抵达最终接收方。

### 2. 六大高频功能分组

#### (1) 内容协商首部（Content Negotiation）
客户端声明偏好，服务端返回匹配格式：
- 请求：`Accept`（期望 MIME 类型，如 `application/json`）、`Accept-Encoding`（支持压缩，如 `gzip, br, zstd`）、`Accept-Language`（如 `zh-CN,zh;q=0.9,en;q=0.8`，`q` 为权重 0–1）。
- 响应：`Content-Type`（实际格式，详见 [[06-data-formats-json-form-multipart|06-数据格式与编码]]）、`Content-Encoding`（实际压缩算法）、`Vary`（告知缓存按哪些请求头区分缓存副本，如 `Vary: Accept-Encoding, Origin`）。

#### (2) 缓存控制首部
决定资源能否被浏览器或 CDN 缓存（RFC 9111）：
- **强缓存**（不发请求直接命中本地缓存）：
  - `Cache-Control: public, max-age=3600`（缓存 1 小时）
  - `Cache-Control: private, no-cache`（允许存缓存，但每次用前必须向源站重新验证！）
  - `Cache-Control: no-store`（彻底禁止任何缓存，适用于银行余额/隐私接口）
- **协商缓存**（与条件请求配合，未变则返回 `304 Not Modified`，见 [[05-http-status-codes|05-HTTP状态码体系]]）：
  - 响应下发指纹：`ETag: "v1-8a3f9c"`（内容哈希，精度高）或 `Last-Modified: Tue, 15 Dec 2026 08:00:00 GMT`（秒级时间）。

#### (3) 条件请求首部
- `If-None-Match: "v1-8a3f9c"` / `If-Modified-Since: ...`：配合 `GET` 做协商缓存验证，未变化返回 `304`。
- `If-Match: "v1-8a3f9c"`：配合 `PUT`/`PATCH`/`DELETE` 实现**乐观锁（Optimistic Concurrency Control）**——若资源已被他人修改导致 ETag 不匹配，服务端拒绝覆盖并返回 `412 Precondition Failed`（避免丢失更新）。

#### (4) 鉴权与身份凭证首部
- `Authorization: Basic <base64(user:pass)>`
- `Authorization: Bearer <JWT / OAuth2 Access Token>`（延伸阅读：[[token-overview|Token全景速览]]）
- 自定义签名头（如 `X-Signature` / AWS SigV4 `Authorization: AWS4-HMAC-SHA256 ...`，延伸阅读：[[hmac-overview|HMAC详解]]）
- 服务端要求认证时配合 `401 Unauthorized` 返回 `WWW-Authenticate` 头。

#### (5) 跨域资源共享（CORS）首部
- 请求：`Origin: https://app.example.com`（浏览器自动附加，JS 无法篡改）。
- 响应：
  - `Access-Control-Allow-Origin`: 允许的源（携带凭证时**不能**为 `*`）。
  - `Access-Control-Allow-Credentials: true`：允许跨域携带 Cookie / Authorization。
  - `Access-Control-Allow-Methods` / `Access-Control-Allow-Headers` / `Access-Control-Max-Age`：响应 `OPTIONS` 预检。

#### (6) 代理与链路追踪首部
- `Host`：目标主机与端口（HTTP/1.1 必选）。
- `Forwarded`（RFC 7239 标准）与 `X-Forwarded-For` / `X-Forwarded-Proto` / `X-Real-IP`：记录经过反向代理前的真实客户端 IP 与协议。
- `User-Agent`：客户端软件标识；`Referer`：来源页面（受 `Referrer-Policy` 控制隐私）。
- `traceparent`（W3C Trace Context） / `X-Request-Id`：分布式全链路追踪 ID。

---

## 三、Cookies 完整机制（RFC 6265）

Cookie 本质是**服务端通过响应头下发、客户端（主要是浏览器）按域名与路径规则存储、并在后续匹配请求中自动回传**的小段状态数据。

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Server (api.example.com)

    B->>S: POST /login (账号密码)
    S-->>B: 200 OK<br/>Set-Cookie: sid=abc123; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=3600
    Note left of B: 按 Domain/Path 保存 Cookie
    B->>S: GET /profile<br/>Cookie: sid=abc123
    S-->>B: 200 OK (识别出已登录用户)
```

> [!info] 多条 Cookie 的写法差异
> - 服务端下发多个 Cookie 时，**必须分多行 `Set-Cookie` 响应头**（因为 `Expires` 日期含逗号，不能像普通头一样逗号合并）。
> - 客户端回传多个 Cookie 时，合并在**单个 `Cookie` 请求头**中，以分号加空格分隔：`Cookie: sid=abc123; theme=dark`。

### Cookie 核心属性与安全防线

| 属性 | 作用说明 | 防御风险 / 最佳实践 |
| :--- | :--- | :--- |
| **`Expires` / `Max-Age`** | 控制有效期。两者都不设则为**会话 Cookie**（关闭浏览器清除）；同时设置时 `Max-Age`（相对秒数）优先级更高 | 设为 `Max-Age=0` 可主动让浏览器删除 Cookie |
| **`Domain`** | 指定生效域名。不设时默认为**当前精确主机（Host-Only）**，不含子域；设为 `example.com` 则所有子域共享 | 敏感会话尽量不设 `Domain`，缩小暴露面 |
| **`Path`** | 指定生效路径前缀（如 `/api`） | 默认使用响应路径目录；登录态通常设为 `Path=/` |
| **`Secure`** | 仅允许在 **HTTPS** 加密连接中传输（`localhost` 例外） | 生产环境**必须开启**，防止明文抓包窃取 |
| **`HttpOnly`** | 禁止前端 JavaScript 通过 `document.cookie` 读取或修改 | **核心防 XSS 窃取会话**，所有 Session/Auth Cookie 必开 |
| **`SameSite`** | 控制跨站请求是否自动携带 Cookie：<br/>• `Strict`：完全禁止跨站携带<br/>• `Lax`（现代浏览器默认）：允许安全的顶层导航（如点击链接 `GET`），阻断跨站 `POST`/AJAX<br/>• `None`：允许跨站携带（**必须同时搭配 `Secure`**） | **核心防 CSRF 攻击**，常规站点推荐 `Lax` 或 `Strict` |

### Cookie-Session vs Header Token（JWT）速览
- **浏览器 Web 应用**：`HttpOnly + Secure + SameSite` Cookie 存放 Session ID 或 Token 更抗 XSS（JS 读不到），需注意 CSRF 防护。
- **移动端 App / 微服务 / 第三方开放 API**：无浏览器自动管理负担，天然跨域，首选 `Authorization: Bearer <token>`（详见 [[token-overview|Token全景速览]]）。

---

## 四、Query 参数详解

Query 位于 [[01-url-structure|URL]] 的 `?` 之后，以 `&` 分隔多个 `key=value` 对，适合作为**可分享、可书签、可缓存的读操作参数**：

- **典型场景**：
  - 分页：`?page=2&page_size=20` 或游标分页 `?cursor=eyJpZCI6MTAwfQ&limit=20`
  - 过滤与搜索：`?status=active&q=http%20core`
  - 排序与字段裁剪：`?sort=-created_at,id&fields=id,name,email`
- **数组/多值传递的常见约定**（HTTP 规范未统一，由框架与团队约定）：
  - 重复键：`?tag=http&tag=rfc`（OpenAPI 默认 `explode=true`，兼容性最好）
  - 逗号分隔：`?tag=http,rfc`（适合枚举值不含逗号）
  - 方括号风格：`?tag[]=http&tag[]=rfc`（PHP/Ruby/部分 JS 库习惯）

> [!warning] 严禁将敏感信息放入 Query！
> **永远不要**把密码、`access_token`、`api_key`、身份证号放进 Query（如 `?api_key=sk-xxxx`）！因为 URL 会明文落盘在 Nginx/CDN/代理访问日志、浏览器历史记录、书签同步、以及跨站跳转的 `Referer` 头中。凭证必须放进 `Authorization` Header 或 `HttpOnly` Cookie。

---

## 五、Body（消息体）载体机制

Body 承载请求的实质业务负载或响应的资源表示（Representation）：

1. **格式声明**：必须通过 `Content-Type` 告知接收方如何反序列化（如 JSON、Form、Multipart，详见 [[06-data-formats-json-form-multipart|06-数据格式与编码]]）。
2. **长度与流式**：由 `Content-Length` 或 `Transfer-Encoding: chunked` 定界（详见 [[02-http-request-and-response#五、消息边界判定：怎么知道 Body 在哪里结束？|02-HTTP请求与响应结构]]）。
3. **内容压缩**：通过 `Accept-Encoding` 与 `Content-Encoding`（`gzip`、`br` Brotli、`zstd`）透明压缩文本类 Body（JSON/HTML/JS 压缩率通常达 70%–85%）；注意对已压缩的 JPEG/PNG/MP4 不应二次压缩。

---

## 六、设计决策速查：一个参数该放哪里？

```mermaid
flowchart TD
    Start["要传递一个参数/信息"] --> Q1{"属于协议元数据、鉴权凭证<br/>或链路追踪?"}
    Q1 -- 是 --> Q2{"需要浏览器自动持久化<br/>并随同域请求附带?"}
    Q2 -- 是 --> Cookie["放 Cookie (HttpOnly+Secure+SameSite)"]
    Q2 -- 否 --> Header["放 Header (如 Authorization / X-Request-Id)"]

    Q1 -- 否 --> Q3{"用于唯一标识某个资源<br/>或层级关系?"}
    Q3 -- 是 --> Path["放 URL Path (如 /users/42/orders)"]
    Q3 -- 否 --> Q4{"用于只读过滤/分页/排序<br/>且不含敏感数据?"}
    Q4 -- 是 --> Query["放 URL Query (如 ?page=2&sort=-id)"]
    Q4 -- 否 --> Body["放 Request Body (JSON / Form / Multipart)"]
```

---

## 知识关联与动手实验

- **标准原文对照**：[[08-http-specs-and-rfc9110-guide#RFC 9110 核心章节导读|08-HTTP规范体系与RFC9110导读]]（Section 5 Fields, Section 8 Representations, Section 11 Auth, Section 12 Content Negotiation, Section 13 Conditional Requests）
- **立即动手验证**：[[09-http-debugging-httpie-httpbin#实验四：Headers、Cookies 与 Session 持久化|09-HTTP调试与实验手册]]
- **安全与认证延伸**：[[token-overview|Token全景速览]]、[[hmac-overview|HMAC详解]]

---

**导航**：[[03-http-method-semantics|← 上一篇：HTTP 方法语义]] | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[05-http-status-codes|下一篇：HTTP 状态码体系 →]]
