---
title: 03 - HTTP 方法语义：GET、POST、PUT、PATCH、DELETE
aliases:
  - 03-HTTP方法语义-GET-POST-PUT-PATCH-DELETE
aliases:
  - HTTP方法语义
  - GET POST PUT PATCH DELETE
  - HTTP Methods
tags:
  - api-research
  - http-fundamentals
  - http-methods
  - idempotency
  - rfc9110
domain: networking-and-security
topic: api-research
order: 3
status: completed
rfc:
  - RFC 9110
  - RFC 5789
  - RFC 6902
  - RFC 7396
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[02-http-request-and-response]]"
  - "[[04-http-message-elements]]"
  - "[[05-http-status-codes]]"
  - "[[06-data-formats-json-form-multipart]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
created: 2026-12-15
updated: 2026-12-31
---

# 03 - HTTP 方法语义：GET、POST、PUT、PATCH、DELETE

> [!abstract] 核心概要
> **HTTP 方法（Method）** 表达客户端希望对目标资源执行的**动作语义**（RFC 9110 Section 9）。方法不只是给开发者看的名字，更直接驱动**浏览器、CDN 缓存、反向代理、负载均衡重试策略以及搜索引擎爬虫**的自动化行为。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 上一篇：[[02-http-request-and-response|02-HTTP请求与响应结构]] | 下一篇：[[04-http-message-elements|04-HTTP报文要素]]

---

## 一、理解 HTTP 方法的三大核心性质

RFC 9110 Section 9.2 用三个标准属性刻画每个 HTTP 方法：

1. **安全性（Safe）**：
   - 定义：方法语义是**只读的**，客户端不要求也不预期在源站产生任何状态变更副作用（服务端记访问日志、增加阅读计数器不算破坏安全性）。
   - 意义：安全的方法可以被爬虫预抓取、浏览器预加载、网络失败时无脑自动重试。
2. **幂等性（Idempotent）**：
   - 定义：**连续发送 N 次（N ≥ 1）相同请求，对服务端资源最终状态产生的影响与发送 1 次相同**。
   - 注意：幂等关注的是**服务端资源状态**，而非每次返回的 HTTP 状态码完全一样！例如第一次 `DELETE /users/42` 返回 `200`/`204`，第二次返回 `404`，但资源最终状态都是“42 号用户不存在”，因此 `DELETE` 依然是幂等的。
   - 意义：客户端/网关在发生超时、不确定请求是否到达服务端时，可以安全地对幂等方法执行**自动重试**。
3. **可缓存性（Cacheable）**：
   - 定义：响应是否允许被缓存供后续请求复用（仍受 [[04-http-message-elements#(2) 缓存控制首部|Cache-Control]] 与 [[05-http-status-codes|状态码]] 约束）。

---

## 二、核心方法全景特性矩阵

| 方法 | 语义定位 | 安全性 (Safe) | 幂等性 (Idempotent) | 可缓存性 (Cacheable) | 请求通常带 Body | 成功响应常见状态码 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`GET`** | 获取目标资源的当前表示 | ✅ 是 | ✅ 是 | ✅ 是 | ❌ 无定义语义 | `200 OK`、`206`、`304` |
| **`POST`** | 交由目标资源处理请求负载（创建/提交/动作） | ❌ 否 | ❌ 否 | ⚠️ 仅显式声明新鲜度时 | ✅ 是 | `200 OK`、`201 Created`、`202` |
| **`PUT`** | 用请求负载**完整替换**目标资源（不存在可创建） | ❌ 否 | ✅ 是 | ❌ 否 | ✅ 是 | `200 OK`、`201 Created`、`204` |
| **`PATCH`** | 对目标资源应用**局部修改**（RFC 5789） | ❌ 否 | ⚠️ 取决于补丁本身 | ❌ 否 | ✅ 是 | `200 OK`、`204 No Content` |
| **`DELETE`** | 移除目标资源与其当前功能的关联 | ❌ 否 | ✅ 是 | ❌ 否 | ❌ 无定义语义 | `200 OK`、`202`、`204` |
| `HEAD` | 与 `GET` 相同，但**只返回响应头，不返回 Body** | ✅ 是 | ✅ 是 | ✅ 是 | ❌ 否 | `200 OK`、`304` |
| `OPTIONS` | 描述目标资源的通信选项（如 CORS 预检） | ✅ 是 | ✅ 是 | ❌ 否 | ❌ 否 | `200 OK`、`204` |
| `CONNECT` | 建立到目标服务器的双向隧道（HTTPS 代理） | ❌ 否 | ❌ 否 | ❌ 否 | ❌ 否 | `200 Connection Established` |
| `TRACE` | 沿请求路径回环测试（生产常禁用防 XST） | ✅ 是 | ✅ 是 | ❌ 否 | ❌ 否 | `200 OK` |

---

## 三、五大核心方法详解

### 1. `GET` — 获取资源
- **语义**：检索资源，不应该引起数据修改。
- **常见用法**：查询单条资源（`GET /users/42`）、列表检索与过滤（`GET /users?role=admin&page=2`）。
- **关于 `GET` 携带 Body 的规范真相**：
  - RFC 9110 Section 9.3.1 指出：客户端**不应**在 `GET` 请求中生成负载内容；即使发了，该负载也没有定义语义，许多代理、CDN（如 Cloudflare）、浏览器 `fetch()` API 会直接拒绝或丢弃 `GET` Body。
  - 唯一广为人知的工程特例是 Elasticsearch `_search`（且正在推动新的 `QUERY` 方法草案替代）。常规 API 复杂查询应使用 `POST /resources/search`。

### 2. `POST` — 提交处理 / 创建子资源
- **语义**：HTTP 中最通用的“非幂等处理”动词。常见四大用途：
  1. 在集合下**创建新资源**，由服务端生成 ID（如 `POST /orders` → 返回 `201 Created` + `Location: /orders/9001`）。
  2. 提交表单或向数据流追加数据（如发评论、发消息）。
  3. 触发非 CRUD 业务动作（如 `POST /orders/9001/cancel`、`POST /payments/refund`）。
  4. 替代超长复杂查询（无法放进 Query 时）。
- **非幂等风险与解法**：连续两次 `POST /orders` 会创建两笔订单！工程上通常配合自定义请求头 **`Idempotency-Key: <uuid>`** 实现业务级幂等去重。

### 3. `PUT` — 完整替换（或指定 URI 创建）
- **语义**：将目标 URI 对应的资源状态**完全替换**为请求 Body 中的表示；如果该 URI 资源尚不存在，服务端可以选择创建它并返回 `201 Created`。
- **关键特征**：
  - 客户端**必须知道确切的资源 URI**（如 `PUT /users/42`），而不是集合 URI。
  - **全量语义**：若用户原本有 `{name, email, phone}`，执行 `PUT /users/42` 只传 `{name: "Alice"}`，未提供的 `email` 和 `phone` 应被置空或恢复默认值（而非保留原值）。
  - 连续执行两次相同的 `PUT /users/42`，结果完全一致 → **天然幂等**。

### 4. `PATCH` — 局部更新（RFC 5789）
- **语义**：请求 Body 中包含一组**修改指令（Patch Document）**，描述如何将当前资源局部变更为新状态。
- **为什么 `PATCH` 不一定幂等？**
  - 如果补丁是**赋值型**：`{"status": "published"}`，执行 1 次和 10 次结果相同（本次幂等）。
  - 如果补丁是**增量/操作型**：`{"op": "increment", "field": "views", "by": 1}` 或向数组追加元素，执行多次会累加（非幂等）。
  - 可结合条件请求头 `If-Match: "<etag>"`（见 [[04-http-message-elements#(3) 条件请求首部|条件请求首部]]）避免并发覆盖并实现安全更新。
- **两种标准 JSON Patch 媒体类型**：
  1. **JSON Merge Patch（RFC 7396）** — `Content-Type: application/merge-patch+json`：最简洁直观，传需要修改的字段，`null` 表示删除该字段（缺点：无法区分“设为 null”和“删除键”，数组只能整体替换）。
     ```json
     { "email": "new@example.com", "nickname": null }
     ```
  2. **JSON Patch（RFC 6902）** — `Content-Type: application/json-patch+json`：操作数组，支持 `add`、`remove`、`replace`、`move`、`copy`、`test` 原子指令：
     ```json
     [
       { "op": "replace", "path": "/email", "value": "new@example.com" },
       { "op": "add", "path": "/tags/-", "value": "vip" }
     ]
     ```

### 5. `DELETE` — 删除资源
- **语义**：请求源站移除目标 URI 与资源之间的关联（物理删除或逻辑软删除均可）。
- **常见响应**：
  - `204 No Content`：已删除，无响应体（最推荐）。
  - `200 OK`：已删除，响应体包含删除回执或被删对象摘要。
  - `202 Accepted`：已接受异步删除任务，稍后后台清理。

---

## 四、高频面试与架构辨析

### 1. `GET` vs `POST` 的本质区别
> [!warning] 破除常见误区
> 不要回答“GET 参数在 URL 不安全、POST 在 Body 安全”！在明文 HTTP 下，抓包工具对 URL 和 Body **一览无余**；真正的传输加密依赖 [[07-https-tls-and-http-evolution|HTTPS / TLS]]。
> 也不要回答“GET 发 1 个 TCP 包，POST 发 2 个 TCP 包”——这只是部分浏览器/客户端在特定条件下（如启用 `Expect: 100-continue`）的实现细节，**并非 HTTP 协议规定**。

真正的协议级区别在于：
1. **语义与副作用**：`GET` 是安全、幂等、可缓存的读操作；`POST` 是非安全、非幂等、默认不可缓存的写/处理操作。
2. **参数载体习惯**：`GET` 通过 URL Path / Query 传参（可被收藏为书签、记录在浏览器历史和访问日志中，受 URL 长度限制）；`POST` 通过 Request Body 传参（支持任意大体积与二进制 [[06-data-formats-json-form-multipart|JSON/Form/Multipart]]）。
3. **浏览器与缓存行为**：刷新/回退页面时，`GET` 可无感重放，`POST` 浏览器会弹窗警告“确认重新提交表单”。

### 2. `PUT` vs `POST` vs `PATCH` 一图选型

```mermaid
flowchart TD
    Q1{"操作是否针对已知<br/>具体资源 URI?"}
    Q1 -- "否 (向集合提交/触发动作)" --> POST["使用 POST<br/>例: POST /articles"]
    Q1 -- "是 (例: /articles/42)" --> Q2{"需要全量覆盖<br/>还是局部修改?"}
    Q2 -- "全量替换 (缺失字段清空)" --> PUT["使用 PUT<br/>幂等 · 完整表示"]
    Q2 -- "局部字段修改" --> PATCH["使用 PATCH<br/>Merge Patch / JSON Patch"]
```

---

## 五、工程实践中的辅助方法速记

- **`HEAD`**：在下载大文件前先发 `HEAD`，通过响应头 `Content-Length`、`ETag`、`Last-Modified` 判断文件大小或是否更新，避免浪费带宽。
- **`OPTIONS`**：浏览器的 **CORS 跨域预检请求（Preflight）** 会自动发送 `OPTIONS`，询问服务端允许哪些方法（`Access-Control-Allow-Methods`）与自定义请求头（`Access-Control-Allow-Headers`）。只要发 `PUT`/`PATCH`/`DELETE` 或 `Content-Type: application/json` 跨域请求，就会触发 `OPTIONS` 预检。

---

## 知识关联与动手实验

- **标准原文对照**：[[08-http-specs-and-rfc9110-guide#RFC 9110 核心章节导读|08-HTTP规范体系与RFC9110导读]]（RFC 9110 Section 9: Methods）
- **立即动手验证**：[[09-http-debugging-httpie-httpbin#实验三：五大 HTTP 方法语义验证|09-HTTP调试与实验手册]]
- **下一步衔接**：方法决定动作，具体参数放哪里看 [[04-http-message-elements|04-HTTP报文要素]]，结果怎么反馈看 [[05-http-status-codes|05-HTTP状态码体系]]

---

**导航**：[[02-http-request-and-response|← 上一篇：HTTP Request / Response]] | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[04-http-message-elements|下一篇：Headers、Cookies、Query、Body →]]
