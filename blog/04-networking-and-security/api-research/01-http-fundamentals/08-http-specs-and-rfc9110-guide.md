---
title: 08 - HTTP 规范体系与 RFC 9110 导读
aliases:
  - 08-HTTP规范体系与RFC9110导读
aliases:
  - HTTP Core
  - RFC 9110导读
  - HTTP规范体系
tags:
  - api-research
  - http-fundamentals
  - rfc9110
  - rfc9111
  - rfc9112
  - httpwg
domain: networking-and-security
topic: api-research
order: 8
status: completed
rfc:
  - RFC 9110
  - RFC 9111
  - RFC 9112
  - RFC 9113
  - RFC 9114
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[01-url-structure]]"
  - "[[02-http-request-and-response]]"
  - "[[03-http-method-semantics]]"
  - "[[04-http-message-elements]]"
  - "[[05-http-status-codes]]"
  - "[[06-data-formats-json-form-multipart]]"
  - "[[07-https-tls-and-http-evolution]]"
  - "[[09-http-debugging-httpie-httpbin]]"
created: 2026-12-15
updated: 2026-12-31
---

# 08 - HTTP 规范体系与 RFC 9110 导读

> [!abstract] 核心概要
> 互联网上关于 HTTP 的二手博客常混杂过时结论（例如仍引用已废止的 RFC 2616 或 RFC 7230–7235）。2022 年 6 月，IETF HTTP Working Group 完成了里程碑式的 **HTTP Core 重构**，将 **HTTP 语义** 与 **各版本传输语法** 彻底解耦。本文作为 [httpwg/http-core](https://github.com/httpwg/http-core) 与 [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) 的精读导航，帮助你建立直接查阅一手权威规范的能力。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 上一篇：[[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]] | 下一篇：[[09-http-debugging-httpie-httpbin|09-HTTP调试与实验手册]]

---

## HTTP Core 规范体系（httpwg/http-core）

- **官方源码仓库**：[https://github.com/httpwg/http-core](https://github.com/httpwg/http-core)
- **维护组织**：IETF HTTP Working Group（`httpwg`）
- **仓库价值**：保存了现代 HTTP 核心三大 RFC 的 Markdown 源码、Issue 讨论记录（为什么这样设计、哪些历史行为被弃用）以及勘误（Errata）。

### 为什么 2022 年要重构 HTTP 核心规范？

过去 HTTP/1.1 的标准（RFC 2616 → RFC 7230–7235）把“方法/状态码/首部语义”和“HTTP/1.1 文本帧语法”耦合在一起，导致 HTTP/2 与 HTTP/3 规范不得不反复交叉引用 HTTP/1.1 文档。

**HTTP Core（RFC 9110 / 9111 / 9112）** 完成了清晰的**分层解耦**：

```mermaid
flowchart TD
    S["RFC 9110: HTTP Semantics<br/>核心语义层：资源、方法、状态码、首部、内容协商、条件请求、鉴权"]
    C["RFC 9111: HTTP Caching<br/>缓存层：强缓存、协商缓存、共享缓存与失效规则"]

    S --> H1["RFC 9112: HTTP/1.1<br/>文本报文语法与 TCP 连接管理"]
    S --> H2["RFC 9113: HTTP/2<br/>二进制分帧、多路复用、HPACK"]
    S --> H3["RFC 9114: HTTP/3<br/>基于 QUIC/UDP 的分帧与 QPACK"]
    C -.作用于所有版本.-> H1
    C -.作用于所有版本.-> H2
    C -.作用于所有版本.-> H3
```

### 新旧 RFC 对照速查

| 历史旧规范（已废止 Obsoleted） | 现代权威规范（2022.06 发布） | 核心内容 |
| :--- | :--- | :--- |
| RFC 7230（部分）+ 7231 + 7232 + 7233 + 7235 | **[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)** (HTTP Semantics) | 与版本无关的全部 HTTP 语义（**最重要必读**） |
| RFC 7234 | **[RFC 9111](https://www.rfc-editor.org/rfc/rfc9111)** (HTTP Caching) | 浏览器、代理、CDN 缓存模型 |
| RFC 7230（语法与连接部分） | **[RFC 9112](https://www.rfc-editor.org/rfc/rfc9112)** (HTTP/1.1) | HTTP/1.1 报文帧语法、Chunked、Keep-Alive |
| RFC 7540 | **[RFC 9113](https://www.rfc-editor.org/rfc/rfc9113)** (HTTP/2) | HTTP/2 修订版（正式弃用 Server Push 优先级树） |
| — | **[RFC 9114](https://www.rfc-editor.org/rfc/rfc9114)** (HTTP/3) | HTTP/3 正式标准 |

---

## RFC 9110 核心章节导读

- **官方权威文档**：[https://www.rfc-editor.org/rfc/rfc9110](https://www.rfc-editor.org/rfc/rfc9110)

不要把 RFC 9110 当小说从第一页硬啃到最后一页，而应把它当**工具书与协议法典**按专题查阅。下表将 RFC 9110 核心章节精准映射至本知识库对应笔记：

| RFC 9110 章节 | 章节主题 | 学习重点 | 站内精讲笔记 |
| :--- | :--- | :--- | :--- |
| **Section 3–4** | Architecture & HTTP-Related URI Schemes | 资源、表示、中介（Proxy/Gateway/Tunnel）、`http`/`https` URI 规范化、弃用 Userinfo | [[01-url-structure|01-URL结构与组成]] |
| **Section 5–6** | Fields & Message Abstraction | 字段命名与合并规则、请求/响应抽象模型、Control Data vs Content | [[02-http-request-and-response|02-HTTP请求与响应结构]]、[[04-http-message-elements|04-HTTP报文要素]] |
| **Section 7** | Routing HTTP Messages | `Host` / `:authority` 路由、中介转发规则、`Max-Forwards`、`Via` | [[02-http-request-and-response|02-HTTP请求与响应结构]] |
| **Section 8** | Representations | 表示元数据：`Content-Type`、`Content-Encoding`、`Content-Length`、`Content-Location` | [[04-http-message-elements|04-HTTP报文要素]]、[[06-data-formats-json-form-multipart|06-数据格式与编码]] |
| **Section 9** | **Methods** | Safe / Idempotent / Cacheable 定义；GET/HEAD/POST/PUT/DELETE/CONNECT/OPTIONS/TRACE 权威语义 | [[03-http-method-semantics|03-HTTP方法语义]] |
| **Section 10** | Context Fields | `From`、`Referer`、`User-Agent`、`Allow`、`Location`、`Retry-After`、`Server` | [[04-http-message-elements|04-HTTP报文要素]] |
| **Section 11** | HTTP Authentication | `401`、`WWW-Authenticate`、`Authorization`、`407` 代理认证框架 | [[04-http-message-elements|04-HTTP报文要素]]、[[token-overview|Token全景速览]] |
| **Section 12** | Content Negotiation | 主动协商（`Accept*` + `q` 权重、`Vary`）与被动协商 | [[04-http-message-elements|04-HTTP报文要素]] |
| **Section 13** | Conditional Requests | 强弱 `ETag`、`Last-Modified`、`If-Match`（防覆盖）、`If-None-Match`（协商缓存） | [[04-http-message-elements|04-HTTP报文要素]]、[[05-http-status-codes|05-HTTP状态码体系]] |
| **Section 14** | Range Requests | `Range`、`Accept-Ranges`、`Content-Range`、`206 Partial Content`、`416` | [[05-http-status-codes|05-HTTP状态码体系]] |
| **Section 15** | **Status Codes** | 1xx–5xx 全部标准状态码的精确定义、可缓存性与客户端处理约束 | [[05-http-status-codes|05-HTTP状态码体系]] |
| **Section 17** | Security Considerations | 敏感信息泄露、攻击面、Host 伪造、重定向与缓存投毒风险 | [[01-url-structure|01-URL结构与组成]]、[[04-http-message-elements|04-HTTP报文要素]] |

> [!tip] 阅读 RFC 的关键词纪律（RFC 2119 / RFC 8174）
> 在 RFC 中，全大写英文词具有严格法律级含义：
> - **`MUST` / `MUST NOT`**：绝对强制要求，违反即不合规。
> - **`SHOULD` / `SHOULD NOT`**：强烈建议，除非有充分理由并理解后果否则应遵守。
> - **`MAY`**：完全可选的实现自由度。

---

## 延伸核心 RFC 索引

除 HTTP Core 三件套外，API 研发与安全研究最常翻阅的周边 RFC：

| 主题 | RFC 编号 | 关键用途 | 站内关联笔记 |
| :--- | :--- | :--- | :--- |
| **URI 通用语法** | [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986) | URL 结构、百分号编码、相对路径解析 | [[01-url-structure|01-URL结构与组成]] |
| **PATCH 方法** | [RFC 5789](https://www.rfc-editor.org/rfc/rfc5789) | 定义 `PATCH` 方法及其原子性语义 | [[03-http-method-semantics|03-HTTP方法语义]] |
| **JSON Patch / Merge Patch** | [RFC 6902](https://www.rfc-editor.org/rfc/rfc6902) / [RFC 7396](https://www.rfc-editor.org/rfc/rfc7396) | 两种标准的 JSON 局部更新补丁格式 | [[03-http-method-semantics|03-HTTP方法语义]] |
| **HTTP Cookies** | [RFC 6265](https://www.rfc-editor.org/rfc/rfc6265)（及 6265bis 草案） | `Set-Cookie` / `Cookie`、Domain/Path/HttpOnly/SameSite | [[04-http-message-elements|04-HTTP报文要素]] |
| **JSON 数据交换格式** | [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259) | `application/json` 语法与 UTF-8 规范 | [[06-data-formats-json-form-multipart|06-数据格式与编码]] |
| **Multipart 表单上传** | [RFC 7578](https://www.rfc-editor.org/rfc/rfc7578) | `multipart/form-data` 与 `boundary` 规则 | [[06-data-formats-json-form-multipart|06-数据格式与编码]] |
| **API 错误响应规范** | [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) | `application/problem+json` 标准错误结构 | [[05-http-status-codes|05-HTTP状态码体系]] |
| **TLS 1.3** | [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) | 现代 HTTPS 1-RTT / 0-RTT 安全握手 | [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]、[[ssl-tls-overview|SSL/TLS协议详解]] |
| **QUIC 传输协议** | [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000) | HTTP/3 底层 UDP 多路流与连接迁移 | [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]] |

---

## 如何配合实践消化规范？

读标准最怕纸上谈兵。每读完 RFC 9110 的一个章节（例如 Section 9 Methods 或 Section 15 Status Codes），立即打开终端，用 [[09-http-debugging-httpie-httpbin|HTTPie + httpbin]] 构造真实报文并观察响应头与响应体，把抽象条文转化为肌肉记忆。

---

**导航**：[[07-https-tls-and-http-evolution|← 上一篇：HTTPS、TLS、HTTP/2、HTTP/3]] | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[09-http-debugging-httpie-httpbin|下一篇：HTTPie 与 httpbin 调试实验手册 →]]
