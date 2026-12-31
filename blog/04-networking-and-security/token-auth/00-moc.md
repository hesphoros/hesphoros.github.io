---
title: 00 - Token 认证与授权知识体系总览 (MOC)
aliases:
  - 00-Token知识体系MOC
aliases:
  - Token知识体系MOC
  - Token MOC
  - 认证与授权学习路线
  - JWT与OAuth2知识体系
tags:
  - token
  - authentication
  - authorization
  - jwt
  - oauth2
  - oidc
  - api-security
  - moc
domain: networking-and-security
topic: token-auth
order: 0
status: completed
rfc:
  - RFC 6749
  - RFC 6750
  - RFC 7515
  - RFC 7516
  - RFC 7517
  - RFC 7519
  - RFC 7636
  - RFC 8705
  - RFC 8725
  - RFC 9068
  - RFC 9449
  - RFC 9700
related:
  - "[[token-overview]]"
  - "[[01-auth-fundamentals-and-token-paradigms]]"
  - "[[02-jwt-jose-spec-and-paseto]]"
  - "[[03-refresh-token-rotation-revocation-and-sessions]]"
  - "[[04-oauth2-oidc-pkce-and-sso]]"
  - "[[05-api-key-hmac-csrf-and-m2m]]"
  - "[[06-token-security-attacks-and-checklist]]"
  - "[[07-production-architecture-and-troubleshooting]]"
  - "[[04-networking-and-security/api-research/00-moc]]"
  - "[[04-http-message-elements]]"
  - "[[05-http-status-codes]]"
  - "[[ssl-tls-overview]]"
  - "[[hmac-overview]]"
  - "[[01-encoding-fundamentals]]"
created: 2026-12-30
updated: 2026-12-31
---

# 00 - Token 认证与授权知识体系总览 (MOC)

> [!abstract] 模块定位
> `About token` 系统梳理现代 Web、移动端、开放平台与云原生微服务的**身份认证（AuthN）、权限授权（AuthZ）与令牌安全工程体系**：从底层范式对比（Session / Opaque / JWT / PASETO）出发，深入 JOSE 规范家族、Refresh Token 轮换与多端会话治理、OAuth 2.0 / OIDC 与 SSO、API Key / HMAC / CSRF / DPoP / mTLS，直至经典漏洞攻防全景与大型网关微服务实战排障。

---

## 知识演进图谱

```mermaid
flowchart TD
    T0["token.md<br/>全景速览与快速入口"] -.导览总纲.-> T01

    T01["01 认证授权基础与令牌范式<br/>AuthN/AuthZ · Session/Opaque/JWT · 存储与BFF"] --> T02["02 JWT 与 JOSE 规范家族<br/>JWS/JWE/JWK/JWKS · 密钥轮换 · PASETO"]
    T01 --> T05["05 API Key / HMAC / CSRF / M2M<br/>结构化密钥 · 请求签名 · CSRF · DPoP/mTLS"]

    T02 --> T03["03 Refresh Token 与会话治理<br/>Rotation复用检测 · 多Tab锁 · 吊销体系 · 多端互踢"]
    T02 --> T04["04 OAuth 2.0 与 OIDC 协议剖析<br/>AuthCode+PKCE · ID Token · SSO/SLO · PAR"]

    T03 --> T06["06 Token 安全攻防全景<br/>JWT/OAuth经典漏洞 · 泄露链路 · 审计清单"]
    T04 --> T06
    T05 --> T06

    T03 --> T07["07 生产级架构与工程实战<br/>Phantom Token网关 · 防膨胀 · CLI调试 · 排障手册"]
    T06 --> T07

    T01 -.HTTP与传输底座.-> EXT1["04-HTTP报文要素 / 05-HTTP状态码 / SSL"]
    T02 -.密码学与编码底座.-> EXT2["HMAC / 编码基础知识"]
    T07 -.API知识库联动.-> EXT3["00-HesAPIResearch-总览MOC / 09-HTTP调试手册"]
```

---

## 一、核心体系深度专题（推荐按顺序精读）

| 序号 | 笔记文档 | 核心关键词 | 解决的核心问题 |
| :---: | :--- | :--- | :--- |
| 00 | [[token-overview|Token全景速览]] | **一文全景速览** | 5 分钟快速通览五大类 Token 核心原理、基础代码与选型结论（全库 `[[token-overview|Token全景速览]]` 锚点入口） |
| 01 | [[01-auth-fundamentals-and-token-paradigms|01-认证授权基础与令牌范式]] | AuthN vs AuthZ、`Bearer`/`DPoP`、Session vs Opaque vs JWT/PASETO、Introspection、客户端存储安全、BFF 模式 | 建立清晰的认证授权底座，彻底搞懂 Token vs Session 与浏览器存储选型 |
| 02 | [[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]] | JWS/JWE/JWK/JWKS/JWA、Base64URL、`typ: at+jwt`、嵌套 JWT、`EdDSA`/`ES256`/`RS256`、三阶段公钥轮换、PASETO v4 | 吃透 JWT 规范底层、非对称公钥平滑轮换与新一代无算法陷阱方案 |
| 03 | [[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]] | Token Family、Rotation + 复用检测、弱网宽限窗口、单飞队列、多 Tab `Web Locks`、`jti`/`valid_after` 吊销、多设备管控 | 搞定生产环境最难的无感续期并发坑、JWT 即时踢人与多端会话管理 |
| 04 | [[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]] | 机密 vs 公共客户端、Auth Code + PKCE、`state`/`nonce`、Client Credentials、Device Flow、Token Exchange、ID Token 7 步验签、SSO & Back-Channel SLO | 彻底打通第三方登录、委托授权、微服务令牌交换与企业单点登录/登出 |
| 05 | [[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]] | 前缀+校验和 API Key、Pepper+HMAC 存储、`timingSafeEqual`、规范化 HMAC 请求签名、防重放、`Sec-Fetch-Site`、Signed Double-Submit CSRF、DPoP、mTLS/SPIFFE | 补齐开放平台密钥、防篡改签名、Cookie CSRF 纵深防护与零信任发送方约束令牌 |
| 06 | [[06-token-security-attacks-and-checklist|06-Token安全攻防全景]] | `alg: none`、RS256→HS256 算法混淆、弱密钥爆破、`kid`/`jku`/`jwk` 注入、`aud`/`typ` 绕过、OAuth 开放重定向/Login CSRF/Mix-Up、CORS 与日志脱敏 | 从红蓝对抗视角封堵全部高频漏洞，提供上线前可直接核对的安全审计清单 |
| 07 | [[07-production-architecture-and-troubleshooting|07-生产级Token架构与排障实战]] | 幻影令牌（Phantom Token）网关、多租户防 JWT 膨胀、RFC 9457 标准鉴权中间件、CLI 本地解码、7 类高频线上事故排查 | 将理论落地到网关/微服务生产架构，掌握零泄露调试与故障秒级排查 |

---

## 二、核心 RFC 标准速查索引

| 标准编号 | 规范名称 | 对应精读篇章 |
| :--- | :--- | :--- |
| **RFC 6749 / 6750** | OAuth 2.0 Authorization Framework & Bearer Token Usage | [[01-auth-fundamentals-and-token-paradigms|01-认证授权基础与令牌范式]]、[[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]] |
| **RFC 7009 / 7662** | OAuth 2.0 Token Revocation & Token Introspection | [[01-auth-fundamentals-and-token-paradigms|01-认证授权基础与令牌范式]]、[[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]] |
| **RFC 7515–7519** | JOSE 核心家族（JWS / JWE / JWK / JWA / JWT） | [[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]] |
| **RFC 7636** | PKCE（Proof Key for Code Exchange） | [[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]] |
| **RFC 8628 / 8693** | OAuth 2.0 Device Authorization Grant & Token Exchange | [[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]] |
| **RFC 8705 / 9449** | mTLS Certificate-Bound Tokens & DPoP（发送方约束令牌） | [[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]] |
| **RFC 8725 / 9068** | JWT Security BCP & OAuth 2.0 Access Token JWT Profile (`at+jwt`) | [[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]]、[[06-token-security-attacks-and-checklist|06-Token安全攻防全景]] |
| **RFC 9700** | OAuth 2.0 Security Best Current Practice（正式废弃 Implicit / Password） | [[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]]、[[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]]、[[06-token-security-attacks-and-checklist|06-Token安全攻防全景]] |

---

## 三、高频问题速查：遇到状况直接看这里

- **纠结前端 JWT 该存 `localStorage` 还是 `HttpOnly Cookie`，或者想了解最安全的 BFF 模式** → [[01-auth-fundamentals-and-token-paradigms#四、客户端令牌存储安全全景对比|01-认证授权基础与令牌范式]]
- **想看懂 JWS vs JWE、选 `EdDSA`/`ES256`/`RS256`、做 JWKS 无停机密钥轮换或了解 PASETO** → [[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]]
- **开了多个浏览器标签页同时刷新导致被踢下线 / 改密或封号想让 JWT 立刻失效** → [[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]]
- **分不清 OAuth 2.0 与 OIDC、`state`/`PKCE`/`nonce` 各自防什么，或要做跨域 SSO / 单点登出** → [[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]]
- **要设计带前缀的 API Key、防篡改 HMAC 开放接口签名、防子域 Cookie 投毒的 CSRF 或 DPoP** → [[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]]
- **做安全评审或排查 `alg: none`、算法混淆、`kid`/`jku` 注入、CORS 泄露与 OAuth 漏洞** → [[06-token-security-attacks-and-checklist|06-Token安全攻防全景]]
- **网关落地幻影令牌模式、解决 JWT 权限膨胀 `400` 报错、CLI 离线解码与时钟偏差排障** → [[07-production-architecture-and-troubleshooting|07-生产级Token架构与排障实战]]

---

## 四、跨模块知识关联

- **HTTP 报文头、Cookie 属性与 401/403 状态码**：[[04-http-message-elements|04-HTTP报文要素]] | [[05-http-status-codes|05-HTTP状态码体系]]
- **传输层加密与 mTLS 双向认证底层**：[[ssl-tls-overview|SSL/TLS协议详解]] | [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]
- **消息认证码（HS256 / 请求签名底层）**：[[hmac-overview|HMAC详解]]
- **Base64URL 与 UTF-8 编码底层**：[[01-encoding-fundamentals|编码基础知识]]
- **API 协议与安全研究总控台**：[[04-networking-and-security/api-research/00-moc|HesAPIResearch总览MOC]] | [[09-http-debugging-httpie-httpbin|09-HTTP调试与实验手册]]
- **误提交密钥到 Git 的紧急救援**：[[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]
