---
title: 01 - HTTP 基础学习路线与 MOC
aliases:
  - 00-HTTP基础学习路线与MOC
aliases:
  - HTTP Fundamentals MOC
  - HTTP基础总览
tags:
  - api-research
  - http-fundamentals
  - moc
  - rfc9110
domain: networking-and-security
topic: api-research
order: 0
status: completed
related:
  - "[[04-networking-and-security/api-research/00-moc]]"
  - "[[01-url-structure]]"
  - "[[02-http-request-and-response]]"
  - "[[03-http-method-semantics]]"
  - "[[04-http-message-elements]]"
  - "[[05-http-status-codes]]"
  - "[[06-data-formats-json-form-multipart]]"
  - "[[07-https-tls-and-http-evolution]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
created: 2026-12-15
updated: 2026-12-31
---

# 01 - HTTP 基础学习路线与 MOC

> [!abstract] 模块目标
> 建立 **符合 RFC 9110 现代规范** 的 HTTP 协议认知框架：从定位资源的 URL 出发，拆解 HTTP 报文与方法语义、掌握 Headers/Cookies/Query/Body 四大信息载体与状态码体系、精通 JSON/Form/Multipart 负载格式、理解 HTTPS/TLS 及 HTTP/2、HTTP/3 的传输演进，并通过 **HTTPie + httpbin** 完成全链路动手实验。

返回顶层索引：[[04-networking-and-security/api-research/00-moc|HesAPIResearch总览MOC]]

---

## 核心学习资源总览

本模块所有知识均以 **IETF 权威规范** 为准绳，以 **命令行调试工具 + 回显靶场** 为验证手段：

| 资源名称 | GitHub / 官方文档 | 学习重点 | 站内精读与实操笔记 |
| :--- | :--- | :--- | :--- |
| **HTTP Core** | [httpwg/http-core](https://github.com/httpwg/http-core) | HTTP 核心协议规范源仓库（RFC 9110 / 9111 / 9112 语义与传输解耦架构） | [[08-http-specs-and-rfc9110-guide#HTTP Core 规范体系（httpwg/http-core）|08-HTTP规范体系与RFC9110导读]] |
| **HTTP Semantics** | [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) | 资源抽象、请求方法、状态码、内容协商、条件请求、缓存与鉴权语义 | [[08-http-specs-and-rfc9110-guide#RFC 9110 核心章节导读|08-HTTP规范体系与RFC9110导读]] |
| **HTTPie** | [httpie/cli](https://github.com/httpie/cli) | 人性化 HTTP CLI 调试工具，构造请求、观察完整报文与会话管理 | [[09-http-debugging-httpie-httpbin#HTTPie CLI 调试精要|09-HTTP调试与实验手册]] |
| **httpbin** | [postmanlabs/httpbin](https://github.com/postmanlabs/httpbin) | HTTP 请求与响应回显实验靶场，验证方法、头、Cookie、状态码与编码 | [[09-http-debugging-httpie-httpbin#httpbin 请求与响应实验靶场|09-HTTP调试与实验手册]] |

---

## 知识关系图谱

```mermaid
flowchart LR
    R08["08 规范体系<br/>http-core & RFC 9110"] -.标准依据.-> N01
    R08 -.标准依据.-> N02
    R08 -.标准依据.-> N03
    R08 -.标准依据.-> N04
    R08 -.标准依据.-> N05

    N01["01 URL 结构与组成"] --> N02["02 HTTP 请求与响应"]
    N02 --> N03["03 方法语义<br/>GET/POST/PUT/PATCH/DELETE"]
    N02 --> N04["04 报文要素<br/>Headers/Cookies/Query/Body"]
    N02 --> N05["05 HTTP 状态码体系"]

    N04 --> N06["06 数据格式与编码<br/>JSON/Form/Multipart"]
    N03 --> N05
    N03 --> N06

    N02 --> N07["07 传输与演进<br/>HTTPS/TLS/HTTP2/HTTP3"]
    N04 --> N07

    N01 -.实验验证.-> R09["09 调试实验手册<br/>HTTPie & httpbin"]
    N03 -.实验验证.-> R09
    N04 -.实验验证.-> R09
    N05 -.实验验证.-> R09
    N06 -.实验验证.-> R09
    N07 -.实验验证.-> R09
```

---

## 系统化知识目录

### 一、协议核心七大专题

| 序号 | 笔记文档 | 核心关键词 | 对应 RFC | 配套实验 |
| :---: | :--- | :--- | :--- | :--- |
| 01 | [[01-url-structure|01-URL结构与组成]] | URI/URL/URN、Scheme、Authority、Path、Query、Fragment、百分号编码、解析安全 | RFC 3986 | [[09-http-debugging-httpie-httpbin#实验一：URL 结构、Query 与百分号编码|09-HTTP调试与实验手册]] |
| 02 | [[02-http-request-and-response|02-HTTP请求与响应结构]] | Start-Line、Headers、CRLF、Body、Chunked、`Content-Length`、Keep-Alive、生命周期 | RFC 9110 / 9112 | [[09-http-debugging-httpie-httpbin#实验二：观察完整 HTTP Request / Response 报文|09-HTTP调试与实验手册]] |
| 03 | [[03-http-method-semantics|03-HTTP方法语义]] | GET/POST/PUT/PATCH/DELETE、安全性、幂等性、可缓存性、Merge Patch / JSON Patch | RFC 9110 / 5789 | [[09-http-debugging-httpie-httpbin#实验三：五大 HTTP 方法语义验证|09-HTTP调试与实验手册]] |
| 04 | [[04-http-message-elements|04-HTTP报文要素]] | 首部分类、内容协商、缓存、CORS、Cookie 属性（HttpOnly/SameSite）、四者边界 | RFC 9110 / 6265 | [[09-http-debugging-httpie-httpbin#实验四：Headers、Cookies 与 Session 持久化|09-HTTP调试与实验手册]] |
| 05 | [[05-http-status-codes|05-HTTP状态码体系]] | 1xx–5xx 语义、301/302/307/308、401/403、400/422、502/503/504、错误码协同 | RFC 9110 / 9457 | [[09-http-debugging-httpie-httpbin#实验五：状态码、重定向链与条件请求|09-HTTP调试与实验手册]] |
| 06 | [[06-data-formats-json-form-multipart|06-数据格式与编码]] | MIME Type、JSON、Form Urlencoded、Multipart Boundary、文件上传、字符集坑位 | RFC 8259 / 7578 | [[09-http-debugging-httpie-httpbin#实验六：JSON、Form 与 Multipart 报文对比|09-HTTP调试与实验手册]] |
| 07 | [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]] | HTTPS、PKI/CA、TLS 1.2/1.3 握手、HTTP/2 二进制分帧与多路复用、HTTP/3 与 QUIC | RFC 8446 / 9113 / 9114 | [[09-http-debugging-httpie-httpbin#实验七：HTTPS 证书校验与协议版本观测|09-HTTP调试与实验手册]] |

### 二、权威规范与调试实验

| 序号 | 笔记文档 | 定位 |
| :---: | :--- | :--- |
| 08 | [[08-http-specs-and-rfc9110-guide|08-HTTP规范体系与RFC9110导读]] | 梳理 `httpwg/http-core` 架构与 `RFC 9110` 章节映射，构建查标准文档的能力 |
| 09 | [[09-http-debugging-httpie-httpbin|09-HTTP调试与实验手册]] | `HTTPie` 语法速查 + `httpbin` 部署与端点手册 + 覆盖 01–07 的七组动手实验 |

---

## 推荐学习节奏

> [!tip] 三遍学习法
> 1. **通读建立全局**：按 `01` → `07` 顺序通读，重点看每篇的「结构图」与「对比矩阵」，忽略过多边角细节。
> 2. **动手验证报文**：安装 HTTPie 并启动本地或远程 `httpbin`，完成 [[09-http-debugging-httpie-httpbin|09-HTTP调试与实验手册]] 中的 7 组实验，亲眼看到明文 HTTP/1.1 报文里的每一行。
> 3. **对照标准查漏**：带着疑问回查 [[08-http-specs-and-rfc9110-guide|08-HTTP规范体系与RFC9110导读]] 对应的 RFC 9110 章节，并延伸至安全（[[ssl-tls-overview|SSL/TLS协议详解]]、[[token-overview|Token全景速览]]、[[hmac-overview|HMAC详解]]）与编码（[[06-unicode-and-utf-encodings|Unicode]]、[[01-encoding-fundamentals|编码基础知识]]）底层笔记。

---

## 与后续模块的衔接

- **写好 API 设计**（`02-RESTfulAPIDesign`）：直接复用 [[01-url-structure|01-URL结构与组成]]、[[03-http-method-semantics|03-HTTP方法语义]]、[[05-http-status-codes|05-HTTP状态码体系]]。
- **做好认证与防攻防**（`05-AuthenticationAPISecurity`）：直接延伸 [[04-http-message-elements|04-HTTP报文要素]]（Cookie 安全属性、Authorization 头）与 [[01-url-structure#六、安全与解析差异陷阱|URL 安全与解析差异陷阱]]。
- **深入抓包与逆向**（`07-APITrafficAnalysis` / `08-APIReverseAnalysis`）：直接依赖 [[02-http-request-and-response|02-HTTP请求与响应结构]]、[[06-data-formats-json-form-multipart|06-数据格式与编码]] 与 [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]（TLS 证书链、ALPN、HTTP/2 帧解析）。
