---
title: 05 - HTTP 状态码体系
aliases:
  - 05-HTTP状态码体系
aliases:
  - HTTP状态码
  - HTTP状态码体系
  - Status Codes
tags:
  - api-research
  - http-fundamentals
  - status-codes
  - rfc9110
domain: networking-and-security
topic: api-research
order: 5
status: completed
rfc:
  - RFC 9110
  - RFC 9457
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[02-http-request-and-response]]"
  - "[[03-http-method-semantics]]"
  - "[[04-http-message-elements]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
created: 2026-12-15
updated: 2026-12-31
---

# 05 - HTTP 状态码体系

> [!abstract] 核心概要
> **HTTP 状态码（Status Code）** 是三位十进制整数（RFC 9110 Section 15），用于向客户端、缓存代理、网关与监控系统精准传达请求的处理结果。第一位数字定义五大语义类别，客户端即使遇到不认识的细分码（如 `499`），也必须按其所属大类的通用语义（`400`）降级处理。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 上一篇：[[04-http-message-elements|04-HTTP报文要素]] | 下一篇：[[06-data-formats-json-form-multipart|06-数据格式与编码]]

---

## 一、五大分类哲学

| 类别 | 名称 | 核心语义 | 客户端/基础设施默认反应 |
| :---: | :--- | :--- | :--- |
| **`1xx`** | Informational（信息响应） | 请求已接收，仍在处理或需协议切换 | 临时响应，等待后续最终状态码 |
| **`2xx`** | Successful（成功） | 请求已成功接收、理解并处理 | 正常消费响应体或确认操作完成 |
| **`3xx`** | Redirection（重定向） | 需要客户端采取进一步操作以完成请求 | 读取 `Location` 自动跳转，或使用本地缓存（`304`） |
| **`4xx`** | Client Error（客户端错误） | 请求包含语法错误、鉴权失败或业务校验不通过 | **不要盲目原样重试**（`408`/`429` 除外），应修正请求 |
| **`5xx`** | Server Error（服务端错误） | 服务端在处理合法请求时发生故障或超时 | 属于服务端告警指标；对**幂等请求**可按指数退避重试 |

---

## 二、核心状态码全景详解

### 1. `1xx` 信息响应（临时响应，无 Body）
| 状态码 | 标准短语 | 典型场景 |
| :---: | :--- | :--- |
| **`100`** | Continue | 上传超大文件前客户端带 `Expect: 100-continue` 探测，服务端同意后才发送大 Body |
| **`101`** | Switching Protocols | HTTP/1.1 升级为 **WebSocket**（`Upgrade: websocket`）或 h2c |
| **`103`** | Early Hints | 服务端在主 HTML 生成前，提前推送 `Link: <...>; rel=preload` 让浏览器预加载关键 CSS/JS |

### 2. `2xx` 成功响应
| 状态码 | 标准短语 | 典型场景与搭配首部 |
| :---: | :--- | :--- |
| **`200`** | OK | 通用成功：`GET` 返回资源、`POST`/`PUT` 返回处理结果 |
| **`201`** | Created | 成功**创建新资源**（常用于 `POST` 或 `PUT`），推荐同时返回 `Location: /resources/{id}` 指向新资源 |
| **`202`** | Accepted | 请求已进入异步队列（如视频转码、批量导出），尚未完成；可返回任务状态查询 URI |
| **`204`** | No Content | 操作成功但**明确无响应体**（如 `DELETE`、`PUT`、保存草稿）；客户端无需解析 JSON |
| **`206`** | Partial Content | 配合请求头 `Range: bytes=0-1023` 返回分段内容，用于**断点续传、视频拖动、多线程下载**，响应带 `Content-Range` |

### 3. `3xx` 重定向与缓存复用
| 状态码 | 标准短语 | 是否永久 | POST 会变 GET 吗？ | 典型场景 |
| :---: | :--- | :---: | :---: | :--- |
| **`301`** | Moved Permanently | ✅ 永久（可缓存） | ⚠️ 历史客户端常转为 GET | 域名迁移、HTTP 跳转 HTTPS、SEO 权重转移 |
| **`302`** | Found | ❌ 临时 | ⚠️ 历史客户端常转为 GET | 临时活动页、未登录跳转登录页 |
| **`303`** | See Other | ❌ 临时 | ✅ **强制转为 GET** | **PRG 模式（Post/Redirect/Get）**：表单 `POST` 提交后跳转到结果页，防止刷新重复提交 |
| **`304`** | Not Modified | — | — | **协商缓存命中**（无 Body），配合 `If-None-Match` / `If-Modified-Since`，直接用本地缓存 |
| **`307`** | Temporary Redirect | ❌ 临时 | ❌ **严格保持原方法与 Body** | API 临时重定向（如 `POST` 必须继续以 `POST` 跳转） |
| **`308`** | Permanent Redirect | ✅ 永久（可缓存） | ❌ **严格保持原方法与 Body** | API 永久路由迁移，避免 `POST`/`PUT` 丢失方法语义 |

### 4. `4xx` 客户端错误
| 状态码 | 标准短语 | 典型触发场景 |
| :---: | :--- | :--- |
| **`400`** | Bad Request | 语法错误：非法 JSON、缺失必填字段、错误的类型格式、缺失 `Host` 头 |
| **`401`** | Unauthorized | **未认证**（未登录、Token 缺失/过期/签名无效），按 RFC 9110 应附带 `WWW-Authenticate` 头 |
| **`403`** | Forbidden | **已认证但无权限**（普通用户访问管理员接口、IP 黑名单、账号被封禁） |
| **`404`** | Not Found | 资源不存在（或在安全设计中故意隐藏无权查看的私有资源，避免暴露存在性） |
| **`405`** | Method Not Allowed | URI 存在但不支持该方法（如对只读接口发 `DELETE`），按规范**必须返回 `Allow` 头**列出允许的方法 |
| **`406`** | Not Acceptable | 无法满足客户端 `Accept` 内容协商要求 |
| **`408`** | Request Timeout | 客户端在连接建立后长时间未发送完整请求 |
| **`409`** | Conflict | 与目标资源当前状态冲突（如唯一用户名重复注册、订单已取消无法再次发货） |
| **`410`** | Gone | 资源已**永久删除**且不再恢复（区别于暂时找不到的 `404`，告知搜索引擎直接移除索引） |
| **`412`** | Precondition Failed | 条件请求失败（如 `If-Match` 的 ETag 与服务端不一致，乐观锁冲突） |
| **`413`** | Content Too Large | 请求体超过服务端限制（如上传文件超出上限） |
| **`414`** | URI Too Long | URL 超出服务器可处理长度 |
| **`415`** | Unsupported Media Type | 请求头 `Content-Type` 不被接口支持（例如接口只要 JSON 却传了 `text/plain`） |
| **`422`** | Unprocessable Content | 请求语法与 JSON 格式都合法，但**业务语义校验失败**（如邮箱格式合法但年龄字段为负数、结束时间早于开始时间） |
| **`429`** | Too Many Requests | 触发**限流（Rate Limiting）**，推荐配合 `Retry-After` 响应头告知客户端等待秒数 |

### 5. `5xx` 服务端错误
| 状态码 | 标准短语 | 典型触发场景与排查方向 |
| :---: | :--- | :--- |
| **`500`** | Internal Server Error | 服务端未捕获异常、空指针、数据库崩溃等通用内部故障 |
| **`501`** | Not Implemented | 服务器不支持请求的方法（区别于 `405`：是整个服务器不认识该功能） |
| **`502`** | Bad Gateway | **网关/反向代理**从上游服务收到**无效响应**（上游进程崩溃、连接被重置、上游返回非 HTTP 垃圾数据） |
| **`503`** | Service Unavailable | 服务暂时过载、正在发布重启或维护中（常配 `Retry-After` 头，可重试） |
| **`504`** | Gateway Timeout | **网关/反向代理**等待上游服务响应**超时**（慢 SQL、死锁、下游 RT 超过 Nginx `proxy_read_timeout`） |

---

## 三、高频易混淆状态码深度辨析

### 1. `401 Unauthorized` vs `403 Forbidden`
- **`401`（你是谁？）**：身份认证（Authentication）失败。历史命名 `Unauthorized` 极易误导，实际语义是 **Unauthenticated（未认证）**。解决方法：重新登录或刷新 Token。
- **`403`（我知道你是谁，但你不准进）**：授权（Authorization）失败。重新登录同一个账号也**无济于事**，需要提升权限。

### 2. `400 Bad Request` vs `422 Unprocessable Content`
- **`400`**：报文层或语法层坏了（如 JSON 少了一个大括号、`Content-Length` 不匹配、查询参数类型无法解析）。
- **`422`**：报文完全能解析成合法对象，但违反业务/领域校验规则（如“转账金额必须 > 0”、“优惠券已过期”）。现代 REST API（如 GitHub、FastAPI、Rails）广泛用 `422` 区分字段校验错误。

### 3. `502` vs `503` vs `504`（网关三兄弟定位法）

```mermaid
flowchart LR
    C["Client"] --> GW["Gateway / Nginx"]
    GW -- "上游直接断连 / 返回非法响应" --> E502["502 Bad Gateway"]
    GW -- "自身过载 / 熔断 / 维护模式" --> E503["503 Service Unavailable"]
    GW -- "上游处理太慢，超出等待阈值" --> E504["504 Gateway Timeout"]
```

### 4. `301`/`302` vs `307`/`308`
记忆口诀：
- **单数/旧版**（`301` 永久、`302` 临时）：历史浏览器会把 `POST` 改写成 `GET` 再跳转。
- **新版严格版**（`308` 永久、`307` 临时）：**绝对保持原始 HTTP Method 与 Request Body 不变**。API 服务端重定向务必使用 `307`/`308`。

---

## 四、HTTP 状态码与业务错误码的协同设计

> [!tip] 反模式警告：不要“万物皆 `200 OK`”
> 部分传统 RPC 风格接口无论成功、鉴权失败还是服务器崩溃，一律返回 `HTTP 200 OK` 并在 JSON 里塞 `{"code": 50001, "msg": "error"}`。这会彻底破坏：
> - HTTP 缓存与 CDN 策略（CDN 可能把错误页面当成 200 缓存起来！）
> - 监控系统与 APM 的自动错误率统计（5xx/4xx 指标全部失真）
> - 网关自动重试与熔断机制

**推荐的现代 API 双层设计（参考 RFC 9457 Problem Details for HTTP APIs）**：
1. **外层 HTTP 状态码**：严格表达**传输与通用协议语义**（`400`/`401`/`403`/`404`/`409`/`422`/`429`/`500`）。
2. **内层 JSON 结构化错误体**（`Content-Type: application/problem+json`）：表达细粒度的**业务错误码**与字段级详情：

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{
  "type": "https://api.example.com/errors/insufficient-balance",
  "title": "Insufficient Balance",
  "status": 422,
  "code": "ORDER_BALANCE_NOT_ENOUGH",
  "detail": "Account balance 30.00 is less than order total 50.00.",
  "instance": "/v1/orders/ord_9981"
}
```

---

## 知识关联与动手实验

- **标准原文对照**：[[08-http-specs-and-rfc9110-guide#RFC 9110 核心章节导读|08-HTTP规范体系与RFC9110导读]]（Section 15: Status Codes）
- **立即动手验证**：[[09-http-debugging-httpie-httpbin#实验五：状态码、重定向链与条件请求|09-HTTP调试与实验手册]]
- **上下游联动**：状态码与 [[03-http-method-semantics|方法语义]]、[[04-http-message-elements|条件请求与缓存首部]] 共同构成完整控制流。

---

**导航**：[[04-http-message-elements|← 上一篇：Headers、Cookies、Query、Body]] | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[06-data-formats-json-form-multipart|下一篇：JSON、Form、Multipart →]]
