---
title: 02 - JWT 与 JOSE 规范家族深度解析：JWS、JWE、JWK、JWKS 与 PASETO
aliases:
  - 02-JWT与JOSE规范家族深度解析：JWS、JWE、JWK、JWKS与PASETO
aliases:
  - JWT深度解析
  - JOSE规范家族
  - JWS与JWE详解
  - JWKS公钥轮换
  - PASETO令牌
tags:
  - jwt
  - jose
  - jws
  - jwe
  - jwk
  - jwks
  - paseto
  - cryptography
  - rfc7519
  - rfc8725
domain: networking-and-security
topic: token-auth
order: 2
status: completed
rfc:
  - RFC 7515
  - RFC 7516
  - RFC 7517
  - RFC 7518
  - RFC 7519
  - RFC 8725
  - RFC 9068
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
  - "[[token-overview]]"
  - "[[01-auth-fundamentals-and-token-paradigms]]"
  - "[[03-refresh-token-rotation-revocation-and-sessions]]"
  - "[[06-token-security-attacks-and-checklist]]"
  - "[[hmac-overview]]"
  - "[[01-encoding-fundamentals]]"
created: 2026-12-30
updated: 2026-12-31
---

# 02 - JWT 与 JOSE 规范家族深度解析：JWS、JWE、JWK、JWKS 与 PASETO

> [!abstract] 核心概要
> 日常口语中的 “JWT” 其实只是庞大 **JOSE（JSON Object Signing and Encryption）规范家族** 的冰山一角。本篇深入字节级拆解 **JWS（签名）与 JWE（加密）** 的编码格式、标准 Claims 与防混淆配置（RFC 9068）、主流对称/非对称签名算法选型、**JWKS 零停机密钥轮换机制**，并剖析新一代无算法陷阱令牌标准 **PASETO**。

所属模块：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | 上一篇：[[01-auth-fundamentals-and-token-paradigms|01-认证授权基础与令牌范式]] | 下一篇：[[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]]

---

## 一、JOSE 规范家族全景图

JWT 并不是孤立存在的，它建立在 IETF JOSE 工作组制定的 5 份核心 RFC 之上：

```mermaid
flowchart TD
    JWT["JWT (RFC 7519)<br/>抽象概念：用 JSON 表达安全声明 Claims"]
    JWS["JWS (RFC 7515)<br/>签名防篡改：3 段式<br/>Header.Payload.Signature"]
    JWE["JWE (RFC 7516)<br/>认证加密保密：5 段式<br/>Hdr.EncKey.IV.Cipher.Tag"]
    JWK["JWK / JWKS (RFC 7517)<br/>用 JSON 表达密码学密钥与公钥集合"]
    JWA["JWA (RFC 7518)<br/>签名与加密算法注册表 (HS256/RS256/ES256/A256GCM...)"]
    BCP["JWT BCP (RFC 8725) & Access Token Profile (RFC 9068)<br/>安全最佳实践与显式类型区分"]

    JWT -->|"最常见落地形态"| JWS
    JWT -->|"需要载荷保密时"| JWE
    JWS --> JWA
    JWE --> JWA
    JWS --> JWK
    JWE --> JWK
    BCP -.->|"约束安全使用"| JWT
```

| 规范 | RFC 编号 | 核心职责 | 常见误区纠偏 |
| :--- | :---: | :--- | :--- |
| **JWT** | RFC 7519 | 定义 JSON 声明集合（Claims）的语义与紧凑格式 | JWT 可以是 **JWS（签名）**，也可以是 **JWE（加密）**，甚至嵌套（先签后加密） |
| **JWS** | RFC 7515 | 为任意字节载荷附加数字签名或 MAC | **仅保证完整性与来源真实性，不提供保密性！** |
| **JWE** | RFC 7516 | 通过混合加密（密钥封装 + AEAD）保护载荷机密性 | 适合跨不可信通道传递敏感字段，但服务端验解密开销更高 |
| **JWK / JWKS** | RFC 7517 | 密钥的 JSON 表示格式与公钥集合端点 | 微服务与 OIDC 依赖 `/.well-known/jwks.json` 动态拉取公钥验签 |
| **JWA** | RFC 7518 | 规定 `alg`、`enc`、`kty`、`crv` 等算法标识符 | 严禁使用 `alg: none` 及老旧弱算法（如 `RSA1_5`） |
| **JWT BCP** | RFC 8725 | 总结实战漏洞后的强制安全规范 | 强制显式校验 `typ`、`alg` 白名单、独立密钥用途隔离 |

---

## 二、JWS（3 段式 JWT）字节级结构与 Claims 规范

### 1. Base64URL 编码细节（衔接 [[01-encoding-fundamentals|编码基础知识]]）

JWS 紧凑序列化格式为 `BASE64URL(UTF8(Header)) + "." + BASE64URL(Payload) + "." + BASE64URL(Signature)`。

与标准 Base64（RFC 4648 Section 4）相比，**Base64URL（RFC 4648 Section 5）** 做了三项 URL/HTTP 头安全改造：
1. 将 `+` 替换为 `-`；
2. 将 `/` 替换为 `_`；
3. **强制去掉末尾的填充符 `=`**（解码时按长度 `mod 4` 自动补回）。

### 2. JOSE Header 关键字段

```json
{
  "alg": "EdDSA",
  "typ": "at+jwt",
  "kid": "auth-ed25519-2026-q4"
}
```

| 字段 | 含义 | 安全工程要求 |
| :--- | :--- | :--- |
| **`alg`** | 签名算法 | **不可信任字段！** 仅作提示，验签时必须对照服务端硬编码的算法白名单 |
| **`typ`** | 媒体类型标识 | **强烈建议按 RFC 9068 区分令牌类型**：Access Token 设为 `at+jwt`，ID Token 设为 `JWT`，Logout Token 设为 `logout+jwt`，**杜绝“拿 ID Token 当 Access Token 混用”的跨类型混淆攻击** |
| **`kid`** | Key ID | 指定 JWKS 中的公钥 ID；**必须做白名单键查找**，绝不可拼接到文件路径或 SQL |
| **`crit`** | 关键扩展头 | 列出接收方必须理解的扩展字段名，不识别则必须拒绝整张令牌 |
| **`jku` / `x5u` / `jwk`** | 远程密钥 URL / 内嵌公钥 | **生产环境默认一律禁止直接信任！** 否则攻击者可伪造自己的公钥或引发 SSRF（详见 [[06-token-security-attacks-and-checklist|06-Token安全攻防全景]]） |

### 3. Payload Claims 三大分类与校验铁律

RFC 7519 将 Payload 中的声明分为 **注册声明（Registered）**、**公开声明（Public）** 与 **私有声明（Private）**。

#### 七大标准注册声明（Registered Claims）
| Claim | 类型 | 含义 | 服务端校验硬性要求 |
| :--- | :--- | :--- | :--- |
| **`iss`** | StringOrURI | 签发者（Issuer） | 必须与信任的认证中心精确全等匹配 |
| **`sub`** | StringOrURI | 主题（Subject，用户/客户端唯一不可变 ID） | **绝不要用可变邮箱或用户名作 `sub`**，应使用 UUID/雪花 ID |
| **`aud`** | String / String[] | 受众（Audience，目标资源服务标识） | **每个微服务必须校验自身标识在 `aud` 中**，防止 A 服务的 Token 被拿去重放调 B 服务 |
| **`exp`** | NumericDate (Unix 秒) | 过期时间 | 必须校验 `now < exp + clockSkew`；Access Token 推荐 **5–15 分钟** |
| **`nbf`** | NumericDate | 生效时间（Not Before） | 必须校验 `now + clockSkew >= nbf` |
| **`iat`** | NumericDate | 签发时间（Issued At） | 可配合用户 `password_changed_at` 实现改密全局作废 |
| **`jti`** | String | 令牌唯一 ID（JWT ID） | 用于一次性防重放（如 Logout Token / DPoP）或 Redis 黑名单撤销 |

> [!tip] 分布式时钟偏差（Clock Skew / Leeway）处理
> 即使集群部署了 NTP，认证节点与网关节点之间仍可能存在数百毫秒到数秒的时钟漂移，导致刚签发的 Token 立即触发 `nbf` 或 `iat` 未来时间报错。
> **工程规范**：验签库允许配置 **`clockTolerance: 30`（秒）** 以内（一般不超过 60 秒）的容差窗口，切忌设为数十分钟削弱过期边界。

---

## 三、JWE（JSON Web Encryption）5 段式结构与嵌套 JWT

当令牌需要经过不可信客户端或中间代理，且载荷中包含敏感业务信息（如手机号、内部租户路由、隐私属性）时，单纯 JWS 无法保密，必须使用 **JWE（RFC 7516）**。

### 1. JWE 紧凑格式（5 段以 `.` 分隔）

```text
BASE64URL(Protected Header) .
BASE64URL(Encrypted Key)    .
BASE64URL(Initialization Vector) .
BASE64URL(Ciphertext)       .
BASE64URL(Authentication Tag)
```

### 2. JWE 混合加密工作流
与 TLS 类似，JWE 采用**混合加密**兼顾密钥分发与大载荷性能：
1. 生成一次性的随机对称内容加密密钥 **CEK（Content Encryption Key）**；
2. 用接收方的公钥（如 `RSA-OAEP-256`、`ECDH-ES+A256KW`）加密 CEK，得到第 2 段 `Encrypted Key`（若采用共享密钥直连 `alg: "dir"`，第 2 段为空字符串）；
3. 生成随机 `IV`（如 96-bit Nonce），使用 **AEAD 对称算法**（如 `enc: "A256GCM"`）加密原始明文载荷，同时把第 1 段 `Protected Header` 作为 **AAD（Additional Authenticated Data）** 纳入认证计算；
4. 输出第 4 段密文 `Ciphertext` 与第 5 段防篡改认证标签 `Authentication Tag`。

> [!warning] 嵌套 JWT（Nested JWT）：先签名再加密（Sign-then-Encrypt）
> 若需要同时满足**“不可否认的来源签名”**与**“载荷保密”**，RFC 7519 规定采用**嵌套 JWT**：
> 1. 先用发送方私钥将 Payload 签成内层 JWS；
> 2. 再用接收方公钥将整串 JWS 作为明文加密为外层 JWE，并在外层 JWE Header 中设置 **`"cty": "JWT"`**（Content Type）；
> 3. 接收方先解密外层 JWE，看到 `cty: "JWT"` 后再对内层 JWS 执行验签。
> *切勿仅加密不签名（任何知道接收方公钥的人都能伪造 JWE），也避免颠倒顺序导致外层明文签名暴露元信息或遭遇转发替换攻击。*

---

## 四、密码学签名算法深度选型（JWA）

| 算法 | 底层原语 | 密钥类型 | 典型签名长度 | 验签相对速度 | 推荐等级与工程点评 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`EdDSA`** | **Ed25519** (RFC 8037) | 非对称（256-bit 曲线） | **64 字节** | ⚡ 极快 | ✅ **现代首选**：确定性签名（无随机数灾难）、体积极小、抗侧信道极强 |
| **`ES256`** | ECDSA + P-256 + SHA-256 | 非对称（256-bit 曲线） | **64 字节** | ⚡ 很快 | ✅ **云原生/OIDC 推荐**：生态覆盖极广、签名短、性能优于 RSA（注意签发端 CSPRNG 质量） |
| **`PS256`** | RSASSA-PSS + SHA-256 | 非对称（≥2048-bit） | 256 字节 | 中 | ✅ RSA 场景中比 `RS256` 具备更严格的可证明安全填充（部分金融 FAPI 标准强制） |
| **`RS256`** | RSASSA-PKCS1-v1_5 + SHA-256 | 非对称（≥2048-bit） | 256 字节 | 中（签名较慢、验签较快） | ✅ **兼容性之王**：几乎所有网关、IdP、老旧语言库 100% 支持 |
| **`HS256`** | [[hmac-overview|HMAC详解]]-SHA256 | 对称（≥256-bit 随机密钥） | **32 字节** | ⚡⚡ 最快 | ⚠️ **仅限单体或完全同构封闭系统**：任意验签节点均持有签发能力，密钥泄露即全盘沦陷 |
| **`none`** | 无签名 | 无 | 0 字节 | — | ❌ **严禁启用**：历史最臭名昭著的鉴权绕过根源 |

---

## 五、JWKS 公钥分发与零停机密钥轮换（Key Rotation）

在微服务架构中，绝不能把公钥硬编码在代码仓库里——一旦需要定期轮换（如每 90 天）或私钥疑似泄露，逐个发版所有微服务会酿成灾难。标准解法是 **JWKS（JSON Web Key Set，RFC 7517）**。

### 1. JWKS 端点标准格式（`GET /.well-known/jwks.json`）

```json
{
  "keys": [
    {
      "kty": "OKP",
      "crv": "Ed25519",
      "use": "sig",
      "alg": "EdDSA",
      "kid": "key-2026-12",
      "x": "11qYAYKxCrfVS_7TyWQHOg7hcvPapiMlrwIaaPcHURo"
    },
    {
      "kty": "RSA",
      "use": "sig",
      "alg": "RS256",
      "kid": "key-2026-09",
      "n": "0vx7agoebGcQSuuPiLJXZptN9nndrQmbXEps2aiAFbWhM78LhWx4...",
      "e": "AQAB"
    }
  ]
}
```
- `use: "sig"` 表示该密钥**仅用于签名验证**（加密密钥应标为 `use: "enc"`，严格做到“一钥一用”）。
- JWKS 仅暴露**公钥参数**（如 RSA 的 `n, e` 或 OKP 的 `x`），私钥参数（`d, p, q`）永远严格封存在认证中心 HSM / KMS 中。

### 2. 三阶段零停机平滑轮换协议

假设 Access Token 最长 TTL 为 `15 分钟`，微服务本地 JWKS 缓存为 `10 分钟`：

```mermaid
flowchart LR
    S1["阶段 1：预发布公钥<br/>JWKS = [K_old, K_new]<br/>签发仍使用 K_old<br/>等待 ≥ 缓存时间 (如 15m)"] --> S2["阶段 2：切换签发密钥<br/>JWKS = [K_old, K_new]<br/>新签 Token 全切 K_new<br/>等待 ≥ 最大 Token TTL (如 30m)"]
    S2 --> S3["阶段 3：下线旧公钥<br/>JWKS = [K_new]<br/>彻底销毁 K_old 私钥<br/>完成无感轮换"]
```

> [!danger] 防范 JWKS 缓存击穿 DoS（未知 `kid` 洪泛攻击）
> 许多验签客户端的逻辑是：“本地缓存找不到 Header 里的 `kid` → 立刻回源请求 `/.well-known/jwks.json`”。
> 如果攻击者用脚本每秒发 10,000 个携带随机假 `kid` 的请求，就会把认证中心的 JWKS 端点打挂！
> **防御规范**：对回源刷新 JWKS 实施**冷却限流（Cooldown，如 30–60 秒内最多触发一次强制回源）+ 单飞合并（Single-Flight）**。

---

## 六、Node.js 现代工程实践（基于官方标准库 `jose`）

相比老旧的 `jsonwebtoken` 库，现代 Node.js / Edge Runtime 推荐使用零依赖、完整支持 Web Crypto API、JWS、JWE、JWKS 缓存与冷却限流的 **`jose`** 库：

```javascript
import {
  SignJWT,
  jwtVerify,
  createRemoteJWKSet,
  EncryptJWT,
  jwtDecrypt,
  generateKeyPair,
} from 'jose';

// ==================== 1. 认证中心：使用 EdDSA (Ed25519) 签发 Access Token ====================
const { privateKey, publicKey } = await generateKeyPair('EdDSA', { crv: 'Ed25519' });

const accessToken = await new SignJWT({
  scope: 'orders:read orders:write',
  tenant_id: 't_8848',
})
  .setProtectedHeader({
    alg: 'EdDSA',
    typ: 'at+jwt',              // RFC 9068 显式区分 Access Token
    kid: 'key-2026-12',
  })
  .setIssuer('https://auth.example.com')
  .setSubject('usr_9f8a7b6c')
  .setAudience('https://api.example.com')
  .setJti(crypto.randomUUID())
  .setIssuedAt()
  .setExpirationTime('15m')
  .sign(privateKey);

// ==================== 2. 业务微服务：通过远程 JWKS 离线验签（内置缓存与冷却防 DoS） ====================
const JWKS = createRemoteJWKSet(
  new URL('https://auth.example.com/.well-known/jwks.json'),
  {
    cooldownDuration: 30_000,   // 30 秒内最多强制回源 1 次，防假 kid 击穿
    cacheMaxAge: 600_000,       // 本地公钥缓存 10 分钟
    timeoutDuration: 5_000,
  }
);

async function verifyAccessToken(token) {
  const { payload, protectedHeader } = await jwtVerify(token, JWKS, {
    algorithms: ['EdDSA'],      // 严格算法白名单！
    typ: 'at+jwt',              // 严格类型校验，拒绝 ID Token 冒充
    issuer: 'https://auth.example.com',
    audience: 'https://api.example.com',
    clockTolerance: 30,         // 允许 30 秒集群时钟偏差
  });
  return { payload, protectedHeader };
}

// ==================== 3. JWE 示例：对敏感声明做对称 AEAD 加密 (dir + A256GCM) ====================
const secretKey = crypto.getRandomValues(new Uint8Array(32)); // 256-bit

const jwe = await new EncryptJWT({ ssn_last4: '4321', internal_route: 'shard-03' })
  .setProtectedHeader({ alg: 'dir', enc: 'A256GCM' })
  .setIssuedAt()
  .setExpirationTime('5m')
  .encrypt(secretKey);

const { payload: decrypted } = await jwtDecrypt(jwe, secretKey, {
  keyManagementAlgorithms: ['dir'],
  contentEncryptionAlgorithms: ['A256GCM'],
});
```

---

## 七、下一代替代标准：PASETO（消除算法协商陷阱）

为什么密码学界常批评 JOSE/JWT 过于危险？根源在于 **密码学敏捷性陷阱（Algorithm Agility）**——JWT 允许攻击者在未验签的 Header 中自由指定 `alg`，将巨大的解析与分支决策暴露给攻击者。

**PASETO（Platform-Agnostic Security Tokens）** 给出了极其克制的解法：**没有 `alg` 字段，只通过“版本号 + 用途”锁死唯一经过审计的现代密码学套件！**

| 形态 | 格式示例 | 底层固定密码套件（v4 现代推荐） | 定位 |
| :--- | :--- | :--- | :--- |
| **`v4.local`** | `v4.local.<Base64URL密文>[.<Footer>]` | **XChaCha20-Poly1305**（对称认证加密）+ BLAKE2b | 替代对称 JWT/JWE：**默认全加密**，客户端完全看不到载荷明文 |
| **`v4.public`** | `v4.public.<Base64URL载荷+签名>[.<Footer>]` | **Ed25519**（非对称数字签名） | 替代 `RS256`/`ES256` JWT：微服务离线验签，天生免疫 `alg: none` 与算法混淆 |

### PASETO vs JWT 选型建议
- 需要对接 **OIDC / OAuth 2.0 第三方生态、API 网关原生插件（Kong / Envoy / APISIX）**：选择 **JWT (`EdDSA` / `ES256` / `RS256`)**，并严格执行 RFC 8725 / 9068 防御清单。
- 完全**内部闭环的新建系统**、追求开箱即用的高安全下限（不担心开发者写错验签参数）：优先评估 **PASETO v4**。

---

## 八、导航与关联阅读

- **上一篇**：[[01-auth-fundamentals-and-token-paradigms|01-认证授权基础与令牌范式]]
- **下一篇**：[[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]]
- **安全攻防专题**：[[06-token-security-attacks-and-checklist|06-Token安全攻防全景]]
- **密码学与编码底层**：[[hmac-overview|HMAC详解]] | [[01-encoding-fundamentals|编码基础知识]]
