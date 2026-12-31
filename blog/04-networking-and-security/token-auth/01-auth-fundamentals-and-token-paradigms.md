---
title: 01 - 认证授权基础与令牌范式：Session、Opaque Token 与自包含令牌
aliases:
  - 01-认证授权基础与令牌范式：Session、Opaque Token 与自包含令牌
aliases:
  - 认证与授权基础
  - Token与Session范式对比
  - Opaque Token与自包含令牌
  - Token存储与BFF架构
tags:
  - authentication
  - authorization
  - session
  - token
  - opaque-token
  - bff
  - security
domain: networking-and-security
topic: token-auth
order: 1
status: completed
rfc:
  - RFC 9110
  - RFC 6265
  - RFC 6750
  - RFC 7009
  - RFC 7662
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
  - "[[token-overview]]"
  - "[[02-jwt-jose-spec-and-paseto]]"
  - "[[03-refresh-token-rotation-revocation-and-sessions]]"
  - "[[04-http-message-elements]]"
  - "[[05-http-status-codes]]"
  - "[[ssl-tls-overview]]"
created: 2026-12-30
updated: 2026-12-31
---

# 01 - 认证授权基础与令牌范式：Session、Opaque Token 与自包含令牌

> [!abstract] 核心概要
> HTTP 协议本身是无状态（Stateless）的，服务端默认无法分辨相邻两次请求是否来自同一用户。要构建安全可靠的身份体系，必须先厘清 **认证（AuthN）与授权（AuthZ）的边界**，再从底层机制出发系统比较 **有状态 Session、不透明令牌（Opaque Token）与自包含令牌（JWT / PASETO）** 三大凭证范式，最后落脚到**客户端安全存储与 BFF 架构选型**。

所属模块：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | 速览入口：[[token-overview|Token全景速览]] | 下一篇：[[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]]

---

## 一、从零厘清身份安全核心概念（AuthN / AuthZ / 凭证 / 联邦）

在工程讨论中，“认证”与“授权”常被混为一谈，导致架构与状态码（`401` vs `403`）设计混乱。

| 概念 | 英文全称 | 核心问题 | 典型手段 / 载体 | 失败 HTTP 状态码 |
| :--- | :--- | :--- | :--- | :---: |
| **认证（AuthN）** | Authentication | **“你是谁？”**（验证主体身份真实性） | 密码、MFA/TOTP、Passkey/WebAuthn、OIDC ID Token、客户端证书（mTLS） | `401 Unauthorized` |
| **授权（AuthZ）** | Authorization | **“你能做什么？”**（校验对目标资源的权限边界） | OAuth 2.0 Access Token (`scope`)、RBAC / ABAC / ReBAC 策略 | `403 Forbidden` |
| **审计（Accounting）** | Accounting / Audit | **“你何时做了什么？”**（可追溯与合规留痕） | 携带 `sub`、`jti`、`sid`、`trace_id` 的结构化访问日志 | — |
| **身份联邦（Federation）** | Identity Federation | **“如何在跨组织系统间互信身份？”** | OIDC、SAML 2.0、跨信任域 JWKS 验签 | — |

> [!info] 凭证（Credential）vs 令牌（Token）
> - **原始凭证（Primary Credential）**：密码、私钥、生物特征等长期高危秘密，**绝不应在每次业务请求中反复明文/重放传输**。
> - **令牌（Token）**：通过一次认证换取的**短期、受限范围、可撤销或可轮换的代理凭证**。即使单个令牌泄露，攻击面也被限制在较短有效期与最小权限（Least Privilege）内。

---

## 二、HTTP 协议上的凭证承载方式与认证方案（RFC 9110）

HTTP 报文承载令牌主要有三种通道，其中**仅前两种符合生产安全规范**：

### 1. `Authorization` 请求头（API / 移动端 / 跨服务首选）
遵循 RFC 9110 Section 11 的通用语法：`Authorization: <auth-scheme> <credentials>`。

| Scheme | 标准 RFC | 典型格式 | 安全评估与适用场景 |
| :--- | :--- | :--- | :--- |
| **`Bearer`** | RFC 6750 | `Authorization: Bearer <token>` | 现代 API 最主流；但属于**持票即生效（Bearer）**机制，必须全程配合 HTTPS（[[ssl-tls-overview|SSL/TLS协议详解]]），否则截获即可冒用 |
| **`DPoP`** | RFC 9449 | `Authorization: DPoP <token>` + `DPoP: <proof-jwt>` | **发送方约束令牌（Sender-Constrained）**，将令牌绑定到客户端私钥，即使被盗也无法异地重放（见 [[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]]） |
| **`Basic`** | RFC 7617 | `Authorization: Basic base64(user:pass)` | Base64 可逆解码非加密！仅限 HTTPS 下极简内部调用或 OAuth 客户端换取 Token |
| **`Digest`** | RFC 7616 | 质询-响应摘要认证 | 历史过渡协议，现代已被 TLS + Token 取代 |
| **自定义签名方案** | 私有 / AWS | `Authorization: AWS4-HMAC-SHA256 ...` | 开放平台防篡改、防重放请求签名（见 [[hmac-overview|HMAC详解]]） |

### 2. `Cookie` 请求头（浏览器同源 Web 应用 / BFF）
由服务端通过 `Set-Cookie` 下发，浏览器按域名与路径自动携带。
- **优势**：配合 `HttpOnly` 可使 JavaScript 彻底无法读取凭证，显著降低 XSS 直接窃取令牌的风险。
- **代价**：浏览器自动携带会天然引入 **CSRF（跨站请求伪造）** 风险，必须叠加 `SameSite=Lax/Strict` + CSRF Token 防护（详见 [[04-http-message-elements|04-HTTP报文要素]] 与 [[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]]）。

### 3. URL Query / Form Body（❌ 严禁用于生产 Access Token）
RFC 6750 虽曾提及 `?access_token=...`，但在 RFC 9700（OAuth 2.0 Security BCP）中已被**明确禁止**：URL 会明文残留在浏览器历史、Nginx/CDN 访问日志、代理服务器以及 `Referer` 头中，造成静默泄露。

---

## 三、三大核心令牌范式深度解剖

从**状态存放在哪里**与**验证是否依赖中心存储**两个维度，所有现代认证架构都可以归结为三大范式：

```mermaid
flowchart LR
    subgraph P1["范式一：有状态 Session"]
        C1["Client<br/>Cookie: sid=9f8a..."] --> S1["App Server"]
        S1 <--> R1[("Redis / DB<br/>{uid, role, exp, csrf}")]
    end

    subgraph P2["范式二：Opaque Token (引用令牌)"]
        C2["Client<br/>Bearer: opq_7k2m..."] --> G2["API Gateway / RS"]
        G2 <-->|"RFC 7662 Introspect / Redis"| A2[("Auth Server<br/>Token Store")]
    end

    subgraph P3["范式三：Self-Contained Token (自包含令牌)"]
        C3["Client<br/>Bearer: hdr.payload.sig"] --> S3["任意微服务"]
        S3 -.->|"定时缓存公钥 (JWKS)"| A3["Auth Server<br/>/.well-known/jwks.json"]
    end
```

### 范式一：传统有状态 Session（Cookie + 服务端会话存储）

服务端在用户登录成功后，生成高熵随机字符串 `session_id`（至少 **128-bit / 16 字节** CSPRNG 随机数，推荐 256-bit），将用户上下文写入 Redis/数据库，仅把 `session_id` 通过 `HttpOnly + Secure + SameSite` Cookie 下发给浏览器。

- **核心工程细节**：
  1. **防会话固定攻击（Session Fixation）**：登录成功、权限提升（如普通用户切换管理员）时，**必须销毁旧 `session_id` 并重新生成全新的 `session_id`**，防止攻击者提前植入已知 ID。
  2. **双超时模型（Idle vs Absolute Timeout）**：
     - **滑动过期（Idle / Sliding Timeout）**：例如 30 分钟无操作自动登出；
     - **绝对过期（Absolute Timeout）**：即便持续活跃，最长 24 小时或 7 天强制重新认证，防止被盗会话永久存活。
  3. **横向扩展**：单机内存 Session 无法集群部署，现代工程一律使用 **集中式 Redis 集群** 或粘性会话（Sticky Session，不推荐作为唯一依赖）。

### 范式二：不透明令牌（Opaque / Reference Token）

Opaque Token 在形式上与 Session ID 非常接近——客户端拿到的是一串**没有任何业务语义、无法解码的高熵随机串**（如 `at_live_9vK2...`），区别在于它常通过 `Authorization: Bearer` 传输，面向 API、移动端与第三方 OAuth 生态。

- **标准化验证协议**：
  - **Token Introspection（RFC 7662）**：资源服务器收到 Opaque Token 后，向认证服务器的 `POST /oauth/introspect` 发起校验，返回 `{"active": true, "sub": "u_101", "scope": "read", "exp": ...}`。
  - **Token Revocation（RFC 7009）**：客户端登出或撤销授权时调用 `POST /oauth/revoke`，服务端立即从存储中删除记录，全网毫秒级生效。
- **典型工程变体：幻影令牌模式（Phantom Token Pattern）**
  - 外网客户端一律只拿到 **Opaque Token**（不暴露内部架构、用户字段、权限细节，且支持随时秒级撤销）；
  - 流量进入 **API 网关** 后，网关通过本地短缓存 / Redis / Introspection 将 Opaque Token 换算为**短期内部 JWT** 转发给下游微服务，兼具外网高安全与内网零中心查库优势（详见 [[07-production-architecture-and-troubleshooting|07-生产级Token架构与排障实战]]）。

### 范式三：自包含令牌（Self-Contained Token）

令牌本身直接编码了身份声明（Claims）与密码学防篡改签名（或认证加密密文），任何持有公钥（或共享密钥）的服务都能**完全离线验签**。

| 实现标准 | 核心结构 | 优势 | 局限性 |
| :--- | :--- | :--- | :--- |
| **JWT / JWS（RFC 7519 / 7515）** | `Base64URL(Header).Base64URL(Payload).Sig` | 生态最庞大、OIDC 法定标准、所有语言和网关原生支持 | 存在“算法协商灵活性”历史陷阱（`alg: none`、算法混淆）；Payload 默认明文可见；原生不可即时撤销 |
| **JWE（RFC 7516）** | 5 段式混合加密封装 | Payload 密文传输，可隐藏敏感声明 | 规范复杂、体积更大、加解密 CPU 开销高于纯签名 |
| **PASETO** | `v4.local.<payload>` / `v4.public.<payload>` | **彻底消除算法协商漏洞**（版本号锁死现代密码套件 XChaCha20-Poly1305 / Ed25519），默认认证安全 | 第三方 SaaS / OIDC 兼容性不如 JWT，适合自主可控的现代微服务体系 |
| **Macaroons / Biscuit** | 支持离线权限衰减（Attenuation）的链式/Datalog 令牌 | 持有者可在不联系认证中心的情况下，自行派生出**权限更窄的子令牌**委托给下游 | 概念门槛高，生态相对小众（Fly.io 等云平台使用） |

### 三大范式全景对比

| 评估维度 | Session (Cookie + Redis) | Opaque Token (+ Introspection) | Self-Contained (JWT / PASETO) |
| :--- | :---: | :---: | :---: |
| **即时吊销 / 强制下线** | ⭐⭐⭐⭐⭐ 秒级原生支持 | ⭐⭐⭐⭐⭐ 秒级原生支持 | ⭐⭐ 需引入短 TTL + `jti` 黑名单 / 版本号 |
| **敏感信息暴露风险** | ⭐⭐⭐⭐⭐ 客户端零业务信息 | ⭐⭐⭐⭐⭐ 客户端零业务信息 | ⭐⭐ JWT Payload 明文可解（除非改用 JWE） |
| **微服务水平扩展** | ⭐⭐⭐ 需共享 Redis | ⭐⭐⭐ 需网关缓存 / Introspection | ⭐⭐⭐⭐⭐ 配合 JWKS 纯离线 CPU 验签 |
| **跨端 / 跨域 / 第三方开放** | ⭐⭐ 强绑定浏览器 Cookie | ⭐⭐⭐⭐⭐ 全端通吃 | ⭐⭐⭐⭐⭐ 全端通吃、适合跨组织联邦 |
| **带宽开销** | 极小（~32B） | 极小（~32–64B） | 较大（200B–2KB+，每次请求携带） |
| **单点故障容忍** | Redis 挂则鉴权不可用 | 认证中心/Redis 挂则不可用 | 只要网关已缓存 JWKS 公钥，短期仍可继续验签 |

---

## 四、客户端令牌存储安全全景对比

“JWT 应该存在 `localStorage` 还是 `Cookie`？”是前端安全争论最多的问题。本质上，这是在权衡 **XSS（跨站脚本）** 与 **CSRF（跨站请求伪造）** 两种攻击面的代价。

| 存储位置 | 抵御 XSS 窃取 | 抵御 CSRF | 刷新页面留存 | 适用令牌与架构建议 |
| :--- | :---: | :---: | :---: | :--- |
| **JS 内存变量（Closure / Store）** | ⭐⭐⭐⭐（无法持久化扫描，但同页面实时 XSS 仍可劫持调用） | ⭐⭐⭐⭐⭐（不自动发送） | ❌ 刷新丢失（需靠 Refresh 恢复） | **SPA 存放短期 Access Token 的首选** |
| **`HttpOnly + Secure + SameSite` Cookie** | ⭐⭐⭐⭐⭐（`document.cookie` 完全不可见，无法直接外带原令牌） | ⭐⭐⭐（需 `SameSite=Lax/Strict` + CSRF Token 补齐） | ✅ 持久留存 | **存放 Session ID 或 Refresh Token 的首选** |
| **`localStorage` / `IndexedDB`** | ❌ **极危**（任意一段第三方脚本 XSS 即可 `localStorage.getItem` 拖走长期令牌） | ⭐⭐⭐⭐⭐ | ✅ 持久留存 | **生产环境强烈不建议存放长期凭证或 Refresh Token** |
| **`sessionStorage`** | ❌ 仍可被 XSS 读取（仅限单标签页隔离） | ⭐⭐⭐⭐⭐ | 仅当前 Tab 有效 | 不建议存高权限长期 Token |
| **Web Worker 隔离内存** | ⭐⭐⭐⭐（主线程 XSS 无法直接读取 Worker 闭包内变量，仅能发消息代签） | ⭐⭐⭐⭐⭐ | ❌ | 高安全要求 SPA 的进阶隔离方案 |
| **iOS Keychain / Android Keystore** | ⭐⭐⭐⭐⭐（硬件级安全 enclave 隔离） | 不适用（无浏览器自动 Cookie） | ✅ | **原生移动端 App 的唯一标准方案** |

> [!danger] 为什么“Cookie + HttpOnly”依然不能忽视 XSS？
> `HttpOnly` 能防止 XSS **偷走令牌本身并带到攻击者服务器上离线滥用**，但如果页面存在 XSS，攻击者依然可以在受害者浏览器里直接调用 `fetch('/api/transfer', { credentials: 'include' })` **借壳代发请求**。因此防 XSS（CSP、输出转义、禁用危险 `innerHTML`、依赖审计）永远是前端安全的底线。

---

## 五、现代 Web 架构的终极收敛：BFF 模式（Backend for Frontend）

对于现代 SPA（React / Vue / Next.js），**OAuth 2.0 for Browser-Based Applications（IETF 草案）** 最推荐的最高安全架构是 **BFF（Backend for Frontend）模式**——让浏览器彻底不接触任何 Access Token / Refresh Token！

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser (SPA)
    participant BFF as BFF Server (同域代理层)
    participant IdP as Auth Server / IdP
    participant API as Downstream Microservices

    B->>BFF: 发起登录 /auth/login
    BFF-->>B: 302 重定向到 IdP (Authorization Code + PKCE)
    B->>IdP: 用户认证并授权
    IdP-->>B: 302 回调 BFF /auth/callback?code=...
    B->>BFF: 转发回调请求
    BFF->>IdP: 后端机密通道用 client_secret + code + code_verifier 换取 Token
    IdP-->>BFF: 返回 Access Token + Refresh Token + ID Token
    Note right of BFF: Token 全部加密存入服务端 Redis Session！<br/>绝不下发到浏览器前端！
    BFF-->>B: Set-Cookie: __Host-sid=... (HttpOnly; Secure; SameSite=Lax; Path=/)

    B->>BFF: GET /api/orders (仅携带 HttpOnly Cookie + CSRF Header)
    Note right of BFF: 1. 校验 Cookie Session 与 CSRF<br/>2. 若 AT 临近过期，由 BFF 静默完成 Refresh<br/>3. 取出 Access Token 注入 Authorization 头
    BFF->>API: GET /orders (Authorization: Bearer <AT>)
    API-->>BFF: 200 OK (订单数据)
    BFF-->>B: 200 OK (订单数据)
```

### BFF 模式的四大架构红利
1. **浏览器零 Token 暴露**：XSS 彻底拿不到 Access Token 与 Refresh Token，无法离线冒充。
2. **Cookie 前缀安全加固**：使用 `__Host-` 前缀 Cookie（强制要求 `Secure`、无 `Domain` 属性、`Path=/`），从浏览器规范层面封堵子域名 Cookie 投毒。
3. **机密客户端（Confidential Client）能力**：BFF 运行在受控服务端，可安全保管 `client_secret` 或使用 mTLS / `private_key_jwt` 与 IdP 通信。
4. **前端彻底解耦复杂续期**：Refresh Token Rotation、并发锁、多 Tab 同步全部收口在 BFF 后端，前端代码大幅简化。

---

## 六、架构选型速查决策树

| 业务场景 | 推荐认证范式 | 令牌传输与存储策略 |
| :--- | :--- | :--- |
| **同域 Web 站点 / 管理后台 / SaaS 前端** | **Session Cookie** 或 **BFF + OIDC** | `__Host-sid` Cookie（`HttpOnly + Secure + SameSite=Lax`）+ CSRF 防护 |
| **纯前后端分离跨域 SPA（无 BFF）** | **短期 JWT (5–15m) + Refresh Rotation** | Access Token 仅存 JS 内存；Refresh Token 存 `HttpOnly` Cookie + 复用检测 |
| **iOS / Android / 桌面客户端 / 小程序** | **OAuth 2.0 (PKCE) + JWT/Opaque + Refresh** | `Authorization: Bearer`；令牌存入 Keychain / Keystore；高敏场景叠加 DPoP |
| **开放平台 / CLI / SDK 开发者调用** | **高熵前缀 API Key** 或 **HMAC 请求签名** | `Authorization: Bearer sk_...` 或规范化 HMAC 签名头；服务端仅存哈希 |
| **内网微服务间调用（M2M）** | **mTLS (SPIFFE)** 或 **Client Credentials 短期 JWT** | 网关负责外部凭证转换（Phantom Token），内部走非对称 JWKS + 最小 Scope |

---

## 七、导航与关联阅读

- **上一篇 / 总览**：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | [[token-overview|Token全景速览]]
- **下一篇**：[[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]]
- **相关基础**：[[04-http-message-elements|04-HTTP报文要素]] | [[05-http-status-codes|05-HTTP状态码体系]] | [[ssl-tls-overview|SSL/TLS协议详解]]
