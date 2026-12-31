---
title: 05 - API Key、请求签名（HMAC）、CSRF Token 与机器间（M2M）认证
aliases:
  - 05-API Key、请求签名（HMAC）、CSRF Token与机器间（M2M）认证
aliases:
  - API Key安全设计
  - HMAC请求签名与防重放
  - CSRF Token深度防御
  - DPoP与mTLS机器间认证
tags:
  - api-key
  - hmac
  - csrf
  - mtls
  - dpop
  - m2m
  - zero-trust
  - rfc9449
  - rfc8705
domain: networking-and-security
topic: token-auth
order: 5
status: completed
rfc:
  - RFC 2104
  - RFC 8705
  - RFC 9449
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
  - "[[token-overview]]"
  - "[[04-oauth2-oidc-pkce-and-sso]]"
  - "[[06-token-security-attacks-and-checklist]]"
  - "[[04-http-message-elements]]"
  - "[[hmac-overview]]"
  - "[[ssl-tls-overview]]"
created: 2026-12-30
updated: 2026-12-31
---

# 05 - API Key、请求签名（HMAC）、CSRF Token 与机器间（M2M）认证

> [!abstract] 核心概要
> 除面向人类用户的 JWT 与 OAuth 之外，生产级系统还依赖四类关键令牌与防线：**面向开发者的结构化 API Key**、**面向开放平台的防篡改 HMAC 请求签名**、**保护 Cookie 会话的现代 CSRF 防护体系**，以及**突破“持票即有效（Bearer）”局限的发送方约束令牌（mTLS 绑定与 DPoP）**。本篇给出可直接落地的工程规范与代码模型。

所属模块：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | 上一篇：[[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]] | 下一篇：[[06-token-security-attacks-and-checklist|06-Token安全攻防全景]]

---

## 一、生产级 API Key / PAT（Personal Access Token）工程设计

现代一线云平台与开发者工具（GitHub `ghp_...`、Stripe `sk_live_...`、OpenAI `sk-proj-...`）早已告别无结构的裸 UUID，演进为**高熵 + 可识别前缀 + 校验和**的规范化密钥体系。

### 1. 结构化格式设计（助力 Secret Scanning 零误报拦截）

```text
hes_live_7fK9pQ2mX8vR4wZ1nB6cT3yL5jH0dG8a_a4f9c2
├───────┘ ├──────────────────────────────┘ ├────┘
│         │                                └─ 可选 6 字符 Base62/Hex CRC32 校验和
│         └─ 256-bit CSPRNG 高熵随机载荷        （静态扫描器先算校验和，彻底消除正则误报！）
└─ 可识别业务与环境前缀（hes_live_ / hes_test_）
```

**为什么要带固定前缀与校验和？**
1. **环境防呆**：开发者一眼分辨 `test` 与 `live` 密钥，防止测试脚本误刷生产环境；
2. **GitHub Secret Scanning 自动预警**：一旦开发者不小心把 Key 推送到公开仓库，扫描引擎根据固定前缀 + CRC32 校验和毫秒级精准命中，立即触发平台自动吊销并告警。

### 2. 存储与校验核心规范（为什么不用 bcrypt 而用 SHA-256 / HMAC？）

> [!info] 密码哈希（Argon2id / bcrypt）vs API Key 哈希（HMAC-SHA256）
> - **用户密码**：熵极低（如 8–12 位人类字符），极易被 GPU 离线字典爆破，因此**必须**使用故意消耗大量 CPU/内存的慢哈希（Argon2id / bcrypt / scrypt）。
> - **256-bit 高熵 API Key**：拥有 $2^{256}$ 种可能，地球上所有算力穷举至宇宙热寂也无法离线暴力破解！每个 API 请求都要校验 API Key，若使用 bcrypt 会把 CPU 打满导致自毁式 DoS。
> - **最佳实践**：数据库中**绝不明文存 API Key**，仅存**带服务端全局 Pepper 的 `HMAC-SHA256(pepper, raw_key)`**，并保留极短的 `key_prefix`（如前 12 位 `hes_live_7fK`）用于索引检索与前端列表展示！

### 3. 生产级 Node.js API Key 生成、存储与恒定时间校验

```javascript
const crypto = require('crypto');

const KEY_PEPPER = process.env.API_KEY_PEPPER; // 存于 KMS/环境变量，与数据库隔离

function generateStructuredApiKey(env = 'live') {
  const prefix = `hes_${env}_`;
  const secretBody = crypto.randomBytes(32).toString('base64url'); // 256-bit 熵
  const checksum = crypto.createHash('sha256').update(secretBody).digest('hex').slice(0, 6);
  const fullKey = `${prefix}${secretBody}_${checksum}`;

  // 仅存储可检索的短展示前缀 + 不可逆 HMAC 摘要
  const lookupId = fullKey.slice(0, 16);
  const storedDigest = crypto.createHmac('sha256', KEY_PEPPER).update(fullKey).digest('hex');

  return {
    plainKeyShowOnce: fullKey, // 仅在创建响应中返回给用户一次
    lookupId,
    storedDigest,
  };
}

function verifyStructuredApiKey(incomingKey, storedDigestHex) {
  const candidate = crypto.createHmac('sha256', KEY_PEPPER).update(incomingKey).digest();
  const expected = Buffer.from(storedDigestHex, 'hex');
  if (candidate.length !== expected.length) return false;
  // 恒定时间比对，消除字节级时序侧信道泄露
  return crypto.timingSafeEqual(candidate, expected);
}
```

### 4. API Key 生命周期治理清单
- **最小权限 Scope**：每把 Key 绑定细粒度权限（如只读 `reports:read`）、允许访问的 CIDR IP 白名单与独立 QPS 限流配额。
- **双键无缝轮换（Graceful Rotation）**：允许同一应用同时存在 `Primary Key` 和 `Secondary Key`，先切客户端到新 Key，确认旧 Key 监控流量归零后再吊销旧 Key。
- **强制过期策略**：默认设置合理有效期（如 90/180 天）并在到期前发邮件提醒，避免“僵尸永久密钥”长期潜伏。

---

## 二、开放平台请求签名（HMAC Request Signing，类 AWS SigV4）

在金融支付、Webhook 回调、云厂商 OpenAPI 等高安全场景中，仅靠 `Bearer API Key` 仍面临两大局限：
1. **传输途中（如 TLS 卸载后的代理层 / 客户端 SDK）无法保证请求体与参数未被篡改**；
2. **需要独立于 TLS 的请求级防重放能力**。

此时采用 **AccessKey ID + SecretAccessKey 的规范化 HMAC 请求签名**（底层数学原理详见 [[hmac-overview|HMAC详解]]）：

### 1. 规范化待签字符串（Canonical Request）构造模型

```text
CanonicalRequest =
    HTTPMethod + "\n" +
    CanonicalURI + "\n" +
    CanonicalQueryString (按参数名 ASCII 字典序排列并 RFC 3986 编码) + "\n" +
    CanonicalHeaders (小写键名排序，必含 host, x-timestamp, x-nonce) + "\n" +
    Hex(SHA256(RequestBody))

Signature = HMAC-SHA256(SecretKey, CanonicalRequest)
```

客户端随请求发送：
```http
POST /v1/payouts HTTP/1.1
Host: api.example.com
Content-Type: application/json
X-Access-Key: ak_live_9821a
X-Timestamp: 1767028800
X-Nonce: 5f9b8c7d-2e1a-4b3c-9d0e-1f2a3b4c5d6e
X-Signature: 8e4c1a9f0d2b...
```

### 2. 服务端防篡改 + 防重放双层校验流程

```mermaid
flowchart TD
    R["收到签名 API 请求"] --> T{"1. 校验 X-Timestamp<br/>|now - ts| ≤ 300s ?"}
    T -- 否 --> E1["401 请求已过期/时钟偏移过大"]
    T -- 是 --> N{"2. Redis SET NX<br/>nonce:{ak}:{nonce} EX 310<br/>是否首次出现 ?"}
    N -- 否 --> E2["401 检测到重放攻击 (Replay)"]
    N -- 是 --> K["3. 按 X-Access-Key 查 SecretKey"]
    K --> S{"4. 重构 CanonicalRequest<br/>并 timingSafeEqual 比对 HMAC ?"}
    S -- 否 --> E3["401 签名无效或报文已被篡改"]
    S -- 是 --> OK["✅ 校验通过，进入业务逻辑"]
```

> [!warning] Webhook 签名校验同样必须防重放！
> 接入 Stripe / GitHub / 微信支付 Webhook 时，务必使用**原始未经解析的 Raw Body 字节流**计算 HMAC（不要先 `JSON.parse` 再 `JSON.stringify`，键顺序与空格变化会导致验签失败！），同时校验签名头中的时间戳防止攻击者重放历史支付成功回调。

---

## 三、现代 CSRF 防护体系与 CSRF Token 工程原理

### 1. 什么场景会遭遇 CSRF？什么场景免疫？

| 认证凭证传输方式 | 是否受 CSRF 威胁？ | 原因剖析 |
| :--- | :---: | :--- |
| **Session ID 存于 Cookie** | ✅ **高危** | 恶意站点发起跨站表单/请求时，浏览器会自动附带目标域 Cookie |
| **JWT 存于 Cookie** | ✅ **同样高危！** | **常见误区**：“用了 JWT 就不怕 CSRF”是错的！只要 JWT 放在浏览器自动发送的 Cookie 里，CSRF 风险与 Session 完全相同 |
| **JWT / Token 仅通过 `Authorization: Bearer` 头发送** | ❌ **天然免疫** | 浏览器绝不会在跨站请求中自动注入 `Authorization` 头，且自定义头会触发 CORS 预检拦截 |

### 2. 现代 Web 四层纵深 CSRF 防御矩阵

#### 第 1 层：Cookie `SameSite` 基线（详见 [[04-http-message-elements|04-HTTP报文要素]]）
- 为认证 Cookie 设置 **`SameSite=Lax`**（兼顾外链 GET 跳转体验，拦截跨站 POST/AJAX 附带 Cookie）或金融后台使用 **`SameSite=Strict`**。
- 配合 **`__Host-` Cookie 前缀**（`__Host-sid=...; Secure; HttpOnly; Path=/; SameSite=Lax`），彻底防止恶意子域（`evil.example.com`）向父域（`.example.com`）投毒覆盖 Cookie。

#### 第 2 层：现代浏览器 Fetch Metadata 校验（零状态极简防线）
所有现代主流浏览器会自动附带不可由网页 JS 伪造的 **`Sec-Fetch-Site`**、**`Sec-Fetch-Mode`** 头：
- 对于状态变更接口（`POST / PUT / PATCH / DELETE`），若 `Sec-Fetch-Site` 为 `cross-site`，直接返回 `403 Forbidden`！
- 对未发送 `Sec-Fetch-Site` 的老旧客户端，回退校验 `Origin`（优先）或 `Referer` 严格属于本站白名单。

#### 第 3 层：CSRF Token（服务端验证防线）
1. **Synchronizer Token Pattern（有状态 Session 推荐）**：
   - 登录时生成 256-bit 随机 `csrf_token` 绑定存入服务端 Session；
   - 前端将它渲染进隐藏表单或通过 API 获取，在写操作时放入自定义头 **`X-CSRF-Token`**；
   - 服务端使用 `timingSafeEqual` 比对请求头与 Session 中存储的值。
2. **Signed Double-Submit Cookie Pattern（无状态 SPA 推荐）**：
   - **为什么朴素版（无签名）Double-Submit Cookie 不够安全？** 如果攻击者控制了同一主域下的任意子域（如 `blog.example.com` 存在 XSS）或中间人（HTTP），可以通过 **Cookie Tossing** 强行往 `.example.com` 写入自己伪造的 `csrf_token=attacker123`，同时在表单里也提交 `attacker123`，即可轻松绕过朴素双重提交校验！
   - **加固版（Signed Double-Submit）**：Cookie 里的 CSRF Token 必须是服务端用私密密钥对 **`session_id + random_nonce`** 计算出的 **HMAC 签名值**（`nonce.HMAC(secret, sid + nonce)`）。即便恶意子域写入伪造 Cookie，因不知道服务端密钥且无法匹配受害者 `sid`，校验必然失败！

---

## 四、机器间（M2M）认证与发送方约束令牌（Sender-Constrained Tokens）

传统的 `Bearer` 令牌有一个本质短板：**“谁捡到谁就能用”**——一旦令牌经由 XSS、恶意浏览器插件、日志泄露或内网抓包落入攻击者手中，攻击者可以在世界任何角落直接重放。

现代零信任（Zero Trust）与金融级 API（FAPI 2.0）通过 **PoP（Proof-of-Possession，持有证明）** 彻底终结裸 Bearer 风险：

### 1. DPoP（Demonstrating Proof-of-Possession，RFC 9449）——浏览器与移动端的防盗令牌

DPoP 允许 SPA 或移动 App 在本地生成一对**不可导出的非对称密钥对**（浏览器存入 IndexedDB 的 `CryptoKey` with `extractable: false`，移动端存入 Keychain/Keystore），将令牌与该私钥强绑定：

```mermaid
sequenceDiagram
    autonumber
    participant C as Client (持有不可导出私钥 K_priv)
    participant AS as Auth Server
    participant RS as Resource Server

    Note left of C: 构造 DPoP Proof JWT (用 K_priv 签名)<br/>Header: { typ: "dpop+jwt", jwk: K_pub }<br/>Payload: { htm: "POST", htu: "/oauth/token", jti, iat }
    C->>AS: POST /oauth/token + Header: DPoP: <proof_1>
    Note right of AS: 校验 proof_1 签名<br/>签发绑定 K_pub 指纹的 Access Token:<br/>cnf: { jkt: SHA256(K_pub) }
    AS-->>C: { token_type: "DPoP", access_token: <bound_AT> }

    Note left of C: 调业务 API 时重新生成 DPoP Proof<br/>Payload 含 htm, htu, ath=SHA256(bound_AT), jti, iat
    C->>RS: GET /api/balance<br/>Authorization: DPoP <bound_AT><br/>DPoP: <proof_2>
    Note right of RS: 1. 验 bound_AT 签名<br/>2. 验 proof_2 签名、htm/htu/ath/jti<br/>3. 核对 proof_2 的公钥指纹 == bound_AT.cnf.jkt
    RS-->>C: 200 OK (即使 bound_AT 被盗，无 K_priv 绝对无法调用!)
```

### 2. mTLS 证书绑定访问令牌（RFC 8705）与 SPIFFE / SPIRE（微服务零信任）

- **mTLS Certificate-Bound Access Token（RFC 8705）**：在 TLS 双向握手（详见 [[ssl-tls-overview#3. mTLS（双向认证，Mutual TLS）|SSL/TLS协议详解]]）中，客户端出示 X.509 客户端证书，授权服务器把证书指纹 `x5t#S256` 写入 Access Token 的 `cnf` 声明中。资源服务器每次收到请求时，强制核对当前 TLS 连接上的客户端证书指纹是否与令牌内的 `cnf.x5t#S256` 一致！
- **SPIFFE / SPIRE（云原生工作负载身份标准）**：在 Kubernetes / Service Mesh（Istio / Envoy）中彻底消除静态 `client_secret` 和长期 API Key——SPIRE Agent 自动为每个 Pod 签发并高频轮换（如每小时）**X.509-SVID** 或 **JWT-SVID**（身份标识形如 `spiffe://prod.corp/ns/payments/sa/checkout`），实现全自动、零硬编码密钥的微服务双向零信任认证。

---

## 五、四类场景选型对照表

| 场景 | 首选方案 | 核心防御目标 |
| :--- | :--- | :--- |
| **SaaS 开发者调用 / CLI / SDK** | 结构化前缀 API Key + Scope + IP 白名单 | 防止误提交泄露、最小权限、随时吊销 |
| **支付网关 / 开放平台 / Webhook** | 规范化 HMAC 请求签名 + Timestamp + Nonce | 防报文篡改、防中间层重放 |
| **浏览器 Cookie 登录态保护** | `SameSite=Lax` + `__Host-` + `Sec-Fetch-Site` + Signed CSRF Token | 彻底封堵跨站请求伪造与子域 Cookie 投毒 |
| **高敏 Web / 金融 App 防令牌盗用** | **DPoP (RFC 9449)** 或 **BFF 模式** | 令牌绑定客户端私钥，窃取后异地重放直接失效 |
| **Kubernetes 微服务内部互调** | **mTLS + SPIFFE/SPIRE**（或 OAuth Client Credentials + RFC 8705） | 消除静态密钥分发与内网横向移动风险 |

---

## 六、导航与关联阅读

- **上一篇**：[[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]]
- **下一篇**：[[06-token-security-attacks-and-checklist|06-Token安全攻防全景]]
- **密码学与传输底层**：[[hmac-overview|HMAC详解]] | [[ssl-tls-overview|SSL/TLS协议详解]] | [[04-http-message-elements|04-HTTP报文要素]]
- **返回总览**：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | [[token-overview|Token全景速览]]
