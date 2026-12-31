---
title: HesAPIResearch 知识库总览 (MOC)
aliases:
  - 00-HesAPIResearch-总览MOC
aliases:
  - HesAPIResearch MOC
  - API研究总览
tags:
  - api-research
  - moc
  - knowledge-base
domain: networking-and-security
topic: api-research
status: completed
created: 2026-12-15
updated: 2026-12-31
---

# HesAPIResearch 知识库总览 (MOC)

> [!abstract] 知识库定位
> `HesAPIResearch` 是面向 **API 协议基础、规范设计、安全认证、自动化调试、流量分析、逆向研究与工程化** 的系统化 Obsidian 知识库。本页作为顶层地图（Map of Content），负责组织各模块间的学习路径与双向知识网络。

---

## 知识体系演进图

```mermaid
flowchart TD
    M01["01-HttpFundamentals<br/>HTTP 协议与网络基础"] --> M02["02-RESTfulAPIDesign<br/>RESTful API 设计"]
    M01 --> M05["05-AuthenticationAPISecurity<br/>认证与 API 安全"]
    M01 --> M06["06-APIDebuggingAutomatedTesting<br/>调试与自动化测试"]
    M01 --> M07["07-APITrafficAnalysis<br/>API 流量分析"]

    M02 --> M03["03-APIStandards<br/>API 规范与风格"]
    M02 --> M04["04-OpenAPIDocumentation<br/>OpenAPI 与契约文档"]
    M03 --> M04

    M05 --> M07
    M06 --> M07
    M07 --> M08["08-APIReverseAnalysis<br/>API 逆向分析"]
    M08 --> M09["09-MobileDynamicAnalysis<br/>移动端动态分析"]

    M04 --> M10E["10-APIEngineering<br/>API 工程化实践"]
    M06 --> M10E
    M09 --> M10K["10-APIKnowledgeBase<br/>综合案例与知识沉淀"]
    M10E --> M10K
```

---

## 模块索引

| 序号 | 目录 | 主题定位 | 状态 | 入口索引 |
| :---: | :--- | :--- | :---: | :--- |
| 01 | `01-HttpFundamentals` | URL、HTTP 报文、方法语义、要素、状态码、数据格式、HTTPS/TLS 与 HTTP/2/3、RFC 9110、HTTPie & httpbin 实验 | ✅ 已建立 | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] |
| 02 | `02-RESTfulAPIDesign` | 资源建模、URI 设计规范、分页过滤、版本控制、HATEOAS | 🚧 规划中 | 承接 [[03-http-method-semantics|03-HTTP方法语义]]、[[05-http-status-codes|05-HTTP状态码体系]] |
| 03 | `03-APIStandards` | REST、GraphQL、gRPC、WebSocket、SSE、JSON-RPC 对比与选型 | 🚧 规划中 | 承接 [[06-data-formats-json-form-multipart|06-数据格式与编码]]、[[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]] |
| 04 | `04-OpenAPIDocumentation` | OpenAPI 3.x / JSON Schema / 契约驱动开发 | 🚧 规划中 | 承接 [[06-data-formats-json-form-multipart|06-数据格式与编码]] |
| 05 | `05-AuthenticationAPISecurity` | Cookie/Session、JWT、OAuth2、OIDC、HMAC 签名、防重放与常见漏洞 | 🚧 规划中 | 承接 [[04-http-message-elements|04-HTTP报文要素]]、[[token-overview|Token全景速览]]、[[hmac-overview|HMAC详解]] |
| 06 | `06-APIDebuggingAutomatedTesting` | HTTPie、curl、Postman、契约测试与接口自动化 | 🚧 规划中 | 承接 [[09-http-debugging-httpie-httpbin|09-HTTP调试与实验手册]] |
| 07 | `07-APITrafficAnalysis` | Wireshark、mitmproxy、Charles/Proxyman、TLS 解密与抓包 | 🚧 规划中 | 承接 [[02-http-request-and-response|02-HTTP请求与响应结构]]、[[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]] |
| 08 | `08-APIReverseAnalysis` | Web/App 接口签名分析、加解密参数定位、反爬与风控 | 🚧 规划中 | 承接 `05` / `07` |
| 09 | `09-MobileDynamicAnalysis` | SSL Pinning 绕过、Frida Hook、移动端网络栈分析 | 🚧 规划中 | 承接 [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]、[[ssl-tls-overview|SSL/TLS协议详解]] |
| 10a | `10-APIEngineering` | API 网关、限流熔断、幂等治理、可观测性 | 🚧 规划中 | 承接 [[03-http-method-semantics|03-HTTP方法语义]]、[[05-http-status-codes|05-HTTP状态码体系]] |
| 10b | `10-APIKnowledgeBase` | 常见坑位、专题复盘、参考资料沉淀 | 🚧 规划中 | 承接全库 |

---

## 本库外部跨主题关联（Vault 已有笔记）

本仓库（`blog`）中已存在以下底层关联笔记，建议在学习 `01-HttpFundamentals` 及后续安全/逆向模块时交叉参阅：

- 传输安全底层：[[ssl-tls-overview|SSL/TLS协议详解]]（SSL/TLS 历史与加解密基础）
- 认证与签名机制：[[token-overview|Token全景速览]]（Token 认证体系）、[[hmac-overview|HMAC详解]]（消息认证码与接口防篡改）
- 字符集与编码底层：[[06-unicode-and-utf-encodings|Unicode]]、[[01-encoding-fundamentals|编码基础知识]]（理解 URL 百分号编码与 JSON/Form UTF-8 编码的根基）

---

## 核心起步入口

> [!tip] 建议从哪里开始？
> 1. 先进入 [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] 查看学习路线与四大权威资料。
> 2. 结合 [[08-http-specs-and-rfc9110-guide|08-HTTP规范体系与RFC9110导读]] 建立 RFC 标准意识。
> 3. 全程打开终端，配合 [[09-http-debugging-httpie-httpbin|09-HTTP调试与实验手册]] 边读边发包验证。
