---
title: Token 认证与授权体系深度详解（JWT / Refresh / OAuth2 / API Key / CSRF）
aliases:
  - token
aliases:
  - Token详解
  - JWT与Token认证
  - Access Token与Refresh Token
tags:
  - api-security
  - authentication
  - authorization
  - token
  - jwt
  - oauth2
  - csrf
  - rfc7519
  - rfc6749
status: completed
domain: networking-and-security
topic: token-auth
rfc:
  - RFC 7519
  - RFC 6749
  - RFC 6750
  - RFC 7636
  - RFC 8725
  - RFC 9068
  - RFC 9449
  - RFC 9700
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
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
  - "[[07-https-tls-and-http-evolution]]"
  - "[[ssl-tls-overview]]"
  - "[[hmac-overview]]"
  - "[[01-encoding-fundamentals]]"
created: 2026-03-01
updated: 2026-12-31
---

# Token 认证与授权体系深度详解

> [!abstract] 核心概要
> 在无状态的 HTTP 协议之上（见 [[02-http-request-and-response|02-HTTP请求与响应结构]]），**Token（令牌）** 是用于**身份认证（Authentication）、权限授权（Authorization）与防篡改数据传递**的核心凭证。本文作为 `About token` 模块的**全景速览总纲**，集中梳理五大类 Token（JWT Access Token、Refresh Token、OAuth 2.0 / OIDC Token、API Key、CSRF Token）的核心结构、代码模型、安全攻防与架构选型。
>
> **系统化深度精读入口**：请前往 [[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]]（涵盖 01–07 全套深度专题：JOSE/JWE/PASETO、JWKS 无停机轮换、多标签页续期与吊销体系、OAuth 2.0/OIDC/SSO、DPoP/mTLS、红蓝攻防清单与幻影令牌网关实战）。

模块总览：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | 跨模块关联：[[04-networking-and-security/api-research/00-moc|HesAPIResearch总览MOC]] | [[04-http-message-elements|04-HTTP报文要素]] | [[ssl-tls-overview|SSL/TLS协议详解]] | [[hmac-overview|HMAC详解]]

---

## 一、Token 的基本概念与形态分类

**Token（令牌）** 本质上是服务端签发的一段凭证字符串，可以理解为：
- **数字门票**：证明持有者有权访问指定范围的资源（Scope）；
- **电子钥匙**：在有效期与权限边界内直接换取受保护数据；
- **防篡改身份声明**：在自包含令牌中携带可离线验签的身份信息。

从底层结构看，所有认证令牌可分为两大范式：

| 范式 | 典型代表 | 本质特点 | 优点 | 缺点 |
| :--- | :--- | :--- | :--- | :--- |
| **自包含令牌（Self-Contained）** | **JWT**（RFC 7519）、PASETO | 令牌本身携带元数据 + 数字签名，服务端无需查库即可离线验签 | 极易水平扩展、微服务零中心瓶颈、天然支持跨服务传递 | 体积较大、**无法在过期前天然强制吊销**、Payload 明文可见 |
| **不透明令牌（Opaque Token）** | 随机高熵字符串（`32 bytes hex/base64`）+ Redis/DB | 客户端看到的是无意义随机串，真实身份与权限存在服务端存储 | **可随时秒级吊销**、不泄露任何业务字段、体积极小 | 每次验签需查中心存储（Redis / Introspection 端点） |

---

## 二、五大核心 Token 类型与工程实践

### 1. 访问令牌（Access Token）与 JWT（RFC 7519）

**JWT（JSON Web Token）** 是最流行的自包含 Access Token，由三段 **Base64URL** 编码字符串以 `.` 拼接而成：

```text
Header.Payload.Signature
```

实际示例：
```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

#### (1) 三段结构解剖
```json
// 1. Header（算法与类型声明，Base64URL 编码）
{
  "alg": "RS256",          // 签名算法：HS256(对称) / RS256 / ES256 / EdDSA(非对称)
  "typ": "JWT",
  "kid": "key-2026-01"     // 密钥 ID，配合 JWKS 平滑轮换公钥
}

// 2. Payload（声明集合 Claims，Base64URL 编码 —— 注意：明文可解码！）
{
  "iss": "https://auth.example.com",  // Issuer：签发者
  "sub": "usr_1234567890",            // Subject：用户唯一主体 ID
  "aud": "https://api.example.com",   // Audience：目标接收服务（防跨服务重放）
  "iat": 1766131200,                  // Issued At：签发时间戳（秒）
  "nbf": 1766131200,                  // Not Before：生效时间
  "exp": 1766132100,                  // Expiration：过期时间（推荐短期 5~15 分钟）
  "jti": "9b1deb4d-3b7d-4bad-9bdd",   // JWT ID：全局唯一 ID，用于黑名单撤销/防重放
  "scope": "read:profile write:posts" // 自定义最小权限声明
}

// 3. Signature（防篡改签名）
Sign(base64UrlEncode(Header) + "." + base64UrlEncode(Payload), PrivateKey_or_Secret)
```

> [!warning] JWT 最核心的认知红线
> 1. **Base64URL 是编码不是加密！** 任何人拿到 JWT 都可以直接解码看到 Header 和 Payload 的全部 JSON 内容（详见 [[01-encoding-fundamentals#一、核心概念分层：字符集、字符编码与传输编码|编码基础知识]]）。**绝对禁止**在 Payload 中放密码、身份证号、银行卡号等敏感信息；若确需加密载荷，应使用 **JWE（JSON Web Encryption）**。
> 2. **签名的作用是防篡改，不是保密**：修改 Payload 中任意 1 bit（例如把 `role: "user"` 改为 `"admin"`），签名校验立刻失败。

#### (2) 对称签名（HS256）vs 非对称签名（RS256 / ES256）

| 签名方案 | 底层密码学 | 密钥分发模型 | 适用架构 |
| :--- | :--- | :--- | :--- |
| **`HS256` / `HS512`** | 对称 [[hmac-overview|HMAC详解]]-SHA256 | 签发方与所有验签方**共享同一把密钥** | 单体应用或极小内部可信闭环（一旦某业务节点泄露密钥，攻击者可伪造任意 Token） |
| **`RS256` / `ES256` / `EdDSA`** | 非对称 RSA / ECDSA / Ed25519 | **认证中心独持私钥签发**；所有 API 网关与微服务通过 **`/.well-known/jwks.json`（JWKS）** 拉取公钥离线验签 | **微服务、开放平台、第三方联邦认证（强烈推荐）**；其中 `ES256` / `EdDSA` 比 `RS256` 签名更短、验签更快 |

#### (3) JWT 高频安全攻击面与防御清单

> [!danger] 必须封堵的 4 类经典 JWT 漏洞
> 1. **`alg: none` 空算法绕过**：攻击者篡改 Header 为 `{"alg": "none"}` 并删去第三段签名。
>    - **防御**：验签时**强制传入算法白名单**（如 `algorithms: ['RS256']`），绝不盲信 Header 里的 `alg`！
> 2. **RS256 → HS256 算法混淆攻击**：服务端原本用 `RS256`（公钥验签），攻击者把 Header 改成 `HS256`，并用服务器**公开的公钥字节**作为 HMAC 密钥签发伪造 Token，若验签库未限定算法就会把公钥当成对称密钥验签通过！
>    - **防御**：强制绑定 `algorithms: ['RS256']`，分离公钥与对称密钥变量。
> 3. **弱密钥离线爆破**：`HS256` 使用短口令（如 `'secret123'`），攻击者拿到任意一条 JWT 即可离线字典爆破出密钥。
>    - **防御**：对称密钥至少 256-bit（32 字节）密码学随机熵。
> 4. **`kid` 参数注入**：若服务端直接拼接 Header 里的 `kid` 查 SQL 或读文件路径（如 `kid: "../../dev/null"`），会导致 SQL 注入或空文件密钥绕过。
>    - **防御**：`kid` 仅允许从预加载的合法白名单 Map/JWKS 中精确匹配。

#### (4) Node.js 规范化签发与验签示例

```javascript
const jwt = require('jsonwebtoken');
const crypto = require('crypto');

const JWT_SECRET = process.env.JWT_SECRET; // 至少 32 字节随机高熵密钥（生产微服务推荐改用 RS256/ES256 公私钥）
const JWT_ISSUER = 'https://auth.example.com';
const JWT_AUDIENCE = 'https://api.example.com';

// 1. 生成短期 Access Token（含标准注册声明 + jti）
const generateAccessToken = (user) => {
  return jwt.sign(
    {
      sub: user.id,
      role: user.role,
      scope: user.scope,
      jti: crypto.randomUUID(),
    },
    JWT_SECRET,
    {
      algorithm: 'HS256',
      issuer: JWT_ISSUER,
      audience: JWT_AUDIENCE,
      expiresIn: '15m',
    }
  );
};

// 2. Express 认证中间件（严格算法白名单 + 区分 401/403）
const authenticateToken = (req, res, next) => {
  const authHeader = req.headers['authorization'];
  const token = authHeader?.startsWith('Bearer ') ? authHeader.slice(7) : null;

  if (!token) {
    res.set('WWW-Authenticate', 'Bearer realm="api"');
    return res.status(401).json({ error: 'missing_token', message: '缺少访问令牌' });
  }

  try {
    // 强制校验 algorithms / issuer / audience，杜绝 alg:none 与算法混淆
    const decoded = jwt.verify(token, JWT_SECRET, {
      algorithms: ['HS256'],
      issuer: JWT_ISSUER,
      audience: JWT_AUDIENCE,
    });
    req.user = decoded;
    next();
  } catch (err) {
    // 注意：Token 过期或签名无效属于“未认证”，按 RFC 9110 应返回 401 而非 403！
    res.set('WWW-Authenticate', 'Bearer error="invalid_token"');
    return res.status(401).json({ error: 'invalid_token', message: '令牌无效或已过期' });
  }
};
```

> [!info] 状态码辨析（衔接 [[05-http-status-codes#1. 401 Unauthorized vs 403 Forbidden|05-HTTP状态码体系]]）
> - 缺少 Token、Token 过期、签名校验失败 → 返回 **`401 Unauthorized`** + `WWW-Authenticate: Bearer`，前端拦截器据此触发自动刷新或跳转登录。
> - Token 合法有效，但当前用户的 `role` / `scope` 无权操作目标接口 → 返回 **`403 Forbidden`**。

---

### 2. 刷新令牌（Refresh Token）与轮换机制（Rotation）

由于 Access Token 必须保持**短有效期（如 5–15 分钟）**以缩小泄露窗口，系统引入长有效期（如 7–30 天）的 **Refresh Token** 实现无感续期。

#### 现代安全标准：Refresh Token Rotation + 复用检测（RFC 9700）

```mermaid
sequenceDiagram
    autonumber
    participant C as Client (SPA / App)
    participant API as Resource API
    participant Auth as Auth Server + Redis

    C->>Auth: POST /login (账号密码)
    Auth-->>C: Access Token (15m, 内存) + Set-Cookie: Refresh Token R1 (7d, HttpOnly+Secure+SameSite)
    C->>API: GET /orders (Authorization: Bearer AT1)
    API-->>C: 401 Unauthorized (AT1 已过期)

    C->>Auth: POST /auth/refresh (自动携带 Cookie: R1)
    Note right of Auth: 1. 校验 R1 是否在库中有效<br/>2. 立即标记 R1 已使用/作废<br/>3. 签发新 AT2 + 新 Refresh Token R2（同属一个 Token Family）
    Auth-->>C: 返回 AT2 + Set-Cookie: R2

    Note over C,Auth: ⚠️ 若攻击者事后重放已被消耗的旧 R1：
    C->>Auth: POST /auth/refresh (重放旧 R1!)
    Note right of Auth: 触发 Reuse Detection!<br/>立即吊销整个 Family (含 R2)，强制用户重新登录
    Auth-->>C: 401 Unauthorized (会话已强制终止)
```

#### 前端并发 401 刷新：避免“刷新雪崩”的单飞队列（Single-Flight）

当页面同时发出 5 个接口请求且 Access Token 刚好过期，如果 5 个请求各自触发 `/refresh`，在开启 Rotation 后第 2~5 个请求会因为携带旧 Refresh Token 触发误报吊销！正确做法是加**单飞锁 + 等待队列**：

```javascript
import axios from 'axios';

let isRefreshing = false;
let pendingQueue = [];

const flushQueue = (error, newToken = null) => {
  pendingQueue.forEach(({ resolve, reject }) => (error ? reject(error) : resolve(newToken)));
  pendingQueue = [];
};

axios.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;

      if (isRefreshing) {
        // 已有刷新在进行，挂载到等待队列，刷新完成后统一复用新 Token 重放
        return new Promise((resolve, reject) => {
          pendingQueue.push({
            resolve: (token) => {
              original.headers.Authorization = `Bearer ${token}`;
              resolve(axios(original));
            },
            reject,
          });
        });
      }

      isRefreshing = true;
      try {
        // Refresh Token 存在 HttpOnly Cookie 中，withCredentials 自动附带
        const { data } = await axios.post('/api/refresh', null, { withCredentials: true });
        const newAccessToken = data.accessToken;
        setMemoryAccessToken(newAccessToken);
        flushQueue(null, newAccessToken);
        original.headers.Authorization = `Bearer ${newAccessToken}`;
        return axios(original);
      } catch (refreshErr) {
        flushQueue(refreshErr, null);
        window.location.href = '/login';
        return Promise.reject(refreshErr);
      } finally {
        isRefreshing = false;
      }
    }
    return Promise.reject(error);
  }
);
```

---

### 3. OAuth 2.0 与 OIDC Token（第三方授权与联邦登录）

**核心概念辨析**：
- **OAuth 2.0（RFC 6749）是授权协议（Authorization）**：签发 **Access Token**，代表“用户授权第三方应用 A 以指定 `scope` 访问资源服务器 B”，它不直接证明用户身份。
- **OIDC（OpenID Connect）构建在 OAuth 2.0 之上，是认证协议（Authentication）**：额外签发一个固定为 JWT 格式的 **ID Token**，用来向客户端可靠证明“当前登录的人是谁”。

#### 现代首选流程：Authorization Code + PKCE（RFC 7636）

```mermaid
sequenceDiagram
    autonumber
    participant U as User / Browser
    participant App as Client App (SPA / Backend)
    participant IdP as Authorization Server (GitHub / Google)

    Note left of App: 生成随机 state (防 CSRF)<br/>与 code_verifier → SHA256 得 code_challenge (PKCE)
    U->>App: 点击“使用 GitHub 登录”
    App-->>U: 302 重定向至 IdP /authorize?<br/>client_id=...&state=...&code_challenge=...&code_challenge_method=S256
    U->>IdP: 登录并点击同意授权
    IdP-->>U: 302 回调 /callback?code=AUTH_CODE&state=...
    U->>App: 携带 code 与 state 访问回调
    Note left of App: 严格校验 state 一致性!
    App->>IdP: POST /oauth/token<br/>(Content-Type: application/x-www-form-urlencoded)<br/>grant_type=authorization_code&code=...&code_verifier=...
    IdP-->>App: 返回 access_token (+ refresh_token + id_token)
```

#### 四大 OAuth 2.0 授权模式现状
| 模式 | 适用场景 | 现状（RFC 9700） |
| :--- | :--- | :--- |
| **Authorization Code + PKCE** | Web 后端应用、SPA、移动 App（所有有用户参与的场景） | ✅ **唯一推荐标准** |
| **Client Credentials** | 后端服务间 M2M 调用（无终端用户） | ✅ 推荐 |
| **Device Authorization Grant** | 智能电视、CLI 命令行工具（无浏览器输入） | ✅ 推荐 |
| ~~Implicit / Resource Owner Password~~ | 早期 SPA / 传明文密码换 Token | ❌ **已正式废弃**（Token 暴露在 URL Fragment 或泄露用户密码） |

---

### 4. API Token / API Key（程序间调用密钥）

用于 CLI、SDK、Webhook 或机器间（M2M）认证，常见高辨识度前缀格式如 `sk_live_...`、`ghp_...`（便于 GitHub Secret Scanning 自动拦截误提交泄露）。

#### 生产级安全设计三原则
1. **高熵随机生成 + 仅展示一次**：用 `crypto.randomBytes(32)` 生成，创建时向用户展示一次后，服务端数据库**只存 `SHA-256` 哈希值**（绝不明文入库，防止拖库导致全站 API Key 失守）。
2. **恒定时间比对（防时序攻击）**：校验哈希时使用 `crypto.timingSafeEqual`，避免普通 `===` 按字节提前返回暴露耗时差异。
3. **仅走 Header 传输 + 最小权限与轮换**：放进 `Authorization: Bearer <key>` 或 `X-API-Key: <key>`（绝不放 URL Query，见 [[04-http-message-elements#四、Query 参数详解|04-HTTP报文要素]]）。

```javascript
const crypto = require('crypto');

// 生成带前缀的高熵 API Key，并只返回哈希入库
function createApiKey() {
  const raw = `sk_live_${crypto.randomBytes(32).toString('base64url')}`;
  const hash = crypto.createHash('sha256').update(raw).digest('hex');
  return { plainKeyOnce: raw, storedHash: hash };
}

// 恒定时间校验 API Key
function verifyApiKey(incomingKey, storedHashHex) {
  const incomingHash = crypto.createHash('sha256').update(incomingKey).digest();
  const storedHash = Buffer.from(storedHashHex, 'hex');
  if (incomingHash.length !== storedHash.length) return false;
  return crypto.timingSafeEqual(incomingHash, storedHash);
}
```

---

### 5. CSRF Token（跨站请求伪造防护）

当 Web 应用使用 **Cookie** 维持登录态时，浏览器在跨站请求中会自动附带目标域 Cookie，攻击者可诱导用户点击隐藏表单执行转账/改密等写操作。

#### 三层现代防护体系
1. **Cookie 属性基线**：为会话 Cookie 设置 **`SameSite=Lax`** 或 **`SameSite=Strict`**（详见 [[04-http-message-elements#Cookie 核心属性与安全防线|04-HTTP报文要素]]），已能拦截绝大多数跨站 POST 攻击。
2. **CSRF Token（深度防御）**：
   - **Synchronizer Token Pattern**（服务端 Session 存随机 Token，表单/AJAX 通过自定义头 `X-CSRF-Token` 回传比对）；
   - **Double Submit Cookie**（无状态 SPA 常用：下发一个 JS 可读的 `csrf_token` Cookie，前端读取后写入自定义请求头 `X-CSRF-Token`，服务端核验头与 Cookie 一致；因同源策略限制，恶意第三方站点无法读取该 Cookie）。
   - *注：旧教程常用的 Node.js `csurf` 中间件已正式废弃（Archived），现代工程可选用 `csrf-csrf`（Double Submit）或框架内置 CSRF 防护（Django / Spring Security / Rails）。*
3. **Origin / Referer 校验**：对写操作（POST/PUT/PATCH/DELETE）校验请求头 `Origin` 属于本站白名单。

---

## 三、Token vs Session 架构选型对比

| 维度 | 无状态 JWT Token | 有状态 Session (Cookie + Redis) |
| :--- | :--- | :--- |
| **状态存储位置** | 客户端承载声明（签名防篡改） | 服务端（Redis 集群 / 数据库） |
| **水平扩展性** | ⭐⭐⭐⭐⭐ 无需中心查库（配合 JWKS） | ⭐⭐⭐⭐ 需共享 Redis（现代工程已非常成熟） |
| **即时强制踢人 / 撤销** | ⭐⭐ 较困难（需引入 `jti` 黑名单或版本号，退化为半有状态） | ⭐⭐⭐⭐⭐ **删除 Redis Key 即刻全网失效** |
| **跨端 / 跨域支持** | ⭐⭐⭐⭐⭐ Web / iOS / Android / 小程序 / 微服务通吃 | ⭐⭐ 强依赖浏览器 Cookie 与同源/CORS 配置 |
| **安全攻防侧重** | 防 XSS 窃取（忌明文存 `localStorage`）、防算法篡改 | 防 CSRF（`SameSite` + CSRF Token）、防会话固定 |
| **报文体积** | 较大（几百字节至数 KB，每次请求随头发送） | 极小（仅一个 32 字节 Session ID） |

> [!tip] 现代架构折中最佳实践（BFF / 混合方案）
> - **浏览器 Web（同域 / BFF 架构）**：Access Token 存 **JS 内存**（防持久化 XSS），Refresh Token 存 **`HttpOnly + Secure + SameSite=Lax` Cookie**；或直接使用 **BFF + Redis Session Cookie**。
> - **移动端 App（iOS / Android）**：Access Token + Refresh Token 存入系统安全存储（**iOS Keychain** / **Android Keystore + EncryptedSharedPreferences**），通信走 `Authorization: Bearer` + HTTPS（[[ssl-tls-overview|SSL/TLS协议详解]]）。
> - **微服务内部**：API 网关统一校验外部凭证，转换为短期、最小权限的内部非对称 JWT（或结合 **mTLS**，见 [[ssl-tls-overview#3. mTLS（双向认证，Mutual TLS）|SSL/TLS协议详解]]）透传下游。

---

## 四、高频实战问题与解决方案

### Q1：JWT 签发后，用户改密或被封号怎么立即撤销？
无状态 JWT 在 `exp` 到期前天然有效，生产中通常组合使用三种轻量机制：
1. **短过期时间**：把 Access Token `exp` 压到 **5–15 分钟**，将风险窗口最小化。
2. **基于 `jti` 的 Redis 黑名单**（仅存唯一 ID 而非整串长 JWT，TTL 设为剩余有效期）：
   ```javascript
   // 仅记录 jti，节省内存且自动过期清理
   const revokeToken = async (decoded) => {
     const ttl = decoded.exp - Math.floor(Date.now() / 1000);
     if (ttl > 0) {
       await redis.set(`revoked:jti:${decoded.jti}`, '1', { EX: ttl });
     }
   };
   ```
3. **用户级版本号 / 改密时间戳**：Redis 缓存 `user:{id}:valid_after`（用户修改密码或点击“全部设备下线”时更新为当前时间戳），验签时若 `decoded.iat < valid_after` 直接拒绝！

### Q2：如何实现“记住我”与多设备并发登录管控？
- **“记住我”**：控制 **Refresh Token** 的 TTL（如勾选 30 天、未勾选会话 Cookie 或 1 天），**切勿**把 Access Token 设为 30 天！
- **多设备管控**：为每台设备签发独立的 **Token Family（`sid` / `device_id`）** 记录在 Redis Hash 中，既能展示“已登录设备列表”并支持单台踢出，也能在超过上限（如最多 3 台）时精准淘汰最早设备。

---

## 五、模块深入专题与知识关联网络

### 本模块深度专题（01–07 完整体系）
- **知识体系地图与学习路线**：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]]
- **范式对比、客户端存储与 BFF 架构**：[[01-auth-fundamentals-and-token-paradigms|01-认证授权基础与令牌范式]]
- **JWS / JWE / JWKS 轮换与 PASETO**：[[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]]
- **Refresh 轮换、多标签页并发锁、吊销与多端管控**：[[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]]
- **OAuth 2.0 + PKCE、OIDC ID Token 校验与 SSO/SLO**：[[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]]
- **结构化 API Key、HMAC 请求签名、Signed CSRF 与 DPoP / mTLS**：[[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]]
- **红蓝安全攻防全景与上线前核查清单**：[[06-token-security-attacks-and-checklist|06-Token安全攻防全景]]
- **幻影令牌网关、多租户防膨胀与线上排障手册**：[[07-production-architecture-and-troubleshooting|07-生产级Token架构与排障实战]]

### 跨模块底层关联
- **HTTP 承载与 Cookie 安全属性**：[[04-http-message-elements|04-HTTP报文要素]]
- **401 vs 403 状态码规范**：[[05-http-status-codes|05-HTTP状态码体系]]
- **底层传输加密防窃听**：[[ssl-tls-overview|SSL/TLS协议详解]] | [[07-https-tls-and-http-evolution|07-HTTPS-TLS与HTTP协议演进]]
- **HS256 底层签名算法**：[[hmac-overview|HMAC详解]]
- **Base64URL 与字符编码基础**：[[01-encoding-fundamentals|编码基础知识]]
- **API 知识库总览**：[[04-networking-and-security/api-research/00-moc|HesAPIResearch总览MOC]]
