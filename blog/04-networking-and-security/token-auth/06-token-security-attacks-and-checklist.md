---
title: 06 - Token 安全攻防全景：经典漏洞解剖、渗透测试与防御清单
aliases:
  - 06-Token安全攻防全景：经典漏洞解剖、渗透测试与防御清单
aliases:
  - Token安全攻防全景
  - JWT经典漏洞与防御
  - OAuth2安全漏洞剖析
  - Token安全审计清单
tags:
  - api-security
  - jwt-attacks
  - oauth2-security
  - owasp
  - penetration-testing
  - vulnerability
  - rfc8725
  - rfc9700
domain: networking-and-security
topic: token-auth
order: 6
status: completed
rfc:
  - RFC 8725
  - RFC 9700
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
  - "[[token-overview]]"
  - "[[02-jwt-jose-spec-and-paseto]]"
  - "[[04-oauth2-oidc-pkce-and-sso]]"
  - "[[05-api-key-hmac-csrf-and-m2m]]"
  - "[[07-production-architecture-and-troubleshooting]]"
  - "[[04-undo-recovery-reflog-and-bisect]]"
created: 2026-12-30
updated: 2026-12-31
---

# 06 - Token 安全攻防全景：经典漏洞解剖、渗透测试与防御清单

> [!abstract] 核心概要
> 身份认证失效（**OWASP API2:2023 Broken Authentication**）常年高居 Web 与 API 高危漏洞榜首。本篇站在安全审计与攻防对抗的双重视角，系统拆解 **JWT 密码学与 Header 注入漏洞、Claims 逻辑绕过、OAuth 2.0 协议级攻击、令牌泄露链路与 Git 密钥事故**，并给出一份可直接用于上线前评审的**生产级安全核查清单**。

所属模块：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | 上一篇：[[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]] | 下一篇：[[07-production-architecture-and-troubleshooting|07-生产级Token架构与排障实战]]

---

## 一、JWT 密码学与 Header 注入类漏洞（Top 7）

JWT 的设计允许未验签的 Header 携带算法与密钥定位指令，这成为最密集的漏洞爆发区。

### 1. `alg: none` 空算法绕过
- **攻击原理**：攻击者解码合法 JWT，将 Header 改为 `{"alg":"none","typ":"JWT"}`，将 Payload 改为 `{"sub":"admin","role":"superadmin"}`，删掉第三段签名（保留末尾点号 `hdr.payload.`）发往服务端。老旧验签库若未禁用 `none`，直接视为“无签名合法令牌”放行！
- **变体**：大小写绕过（`"alg": "NoNe"` / `"NONE"`）。
- **根治方案**：验签 API **强制显式传入算法白名单**（如 `algorithms: ['EdDSA']`），严禁将 Header 中的 `alg` 作为信任依据。

### 2. RS256 → HS256 非对称/对称算法混淆攻击（Key Confusion）
- **攻击原理**：
  1. 服务端原本用非对称 `RS256` 验签，验签函数原型是 `verify(token, verificationKey)`（其中 `verificationKey` 是公开的 RSA 公钥 PEM 字节）；
  2. 攻击者从 `/.well-known/jwks.json` 或 TLS 证书拿到服务器公钥；
  3. 攻击者将 Header 的 `alg` 篡改为 `HS256`，然后用**服务器的公钥字符串作为 HMAC 对称密钥**签发伪造管理员 JWT；
  4. 存在缺陷的验签库看到 `alg: HS256`，便把传入的 `verificationKey`（公钥字节）直接当成 HMAC Secret 去验签——**完全匹配通过！**
- **根治方案**：强制锁定单一算法白名单（绝不混用对称与非对称算法）；选用强类型密码库（如 `jose`），其在类型层面拒绝将非对称公钥对象用于 HMAC。

### 3. 弱 HMAC 密钥离线字典爆破
- **攻击原理**：对称 JWT（`HS256`）只要截获**任意一条普通用户令牌**，攻击者即可完全离线（不触发服务端任何限流与告警）用 `hashcat -m 16500` 或 `jwt_tool` 以每秒数亿次的速度爆破弱口令（如 `secret`、`123456`、公司名）。一旦爆破出密钥，即可任意伪造全站超级管理员令牌。
- **根治方案**：优先改用非对称 `EdDSA`/`ES256`/`RS256`；若用 `HS256`，密钥必须由 CSPRNG 生成且熵值 **≥ 256-bit（32 字节）**。

### 4. `kid`（Key ID）参数注入（路径遍历 / SQL 注入 / 命令注入）
- **攻击原理**：服务端直接读取未验签 Header 里的 `kid` 去拼装查密钥的逻辑：
  - **路径遍历空文件绕过**：`kid: "../../../../../../dev/null"` → 读取空文件得到空字节 `""` 作为 HMAC Secret → 攻击者直接用空密钥伪造任意令牌！
  - **SQL 注入控制密钥**：`kid: "nonexistent' UNION SELECT 'attacker_secret' -- "` → 让 SQL 查询返回攻击者指定的字符串作为验签密钥！
- **根治方案**：`kid` **只允许作为内存只读 Map / 预加载 JWKS 的精确 Key 查找**，并做严格字符集正则校验（如 `/^[a-zA-Z0-9_-]{1,64}$/`），绝不拼入文件路径、SQL 或 Shell。

### 5. `jku` / `x5u` 远程密钥劫持与 SSRF
- **攻击原理**：JWS 规范定义了 `jku`（JWK Set URL）和 `x5u`（X.509 Certificate URL）头。若服务端盲目向 Header 里指定的 URL 发 HTTP 请求拉取公钥：
  - 攻击者传入 `jku: "https://evil.com/jwks.json"`（放着攻击者自己生成的公钥），并用自己的私钥签发伪造管理员 JWT，服务端拉取后验签 100% 通过！
  - 同时构成 **SSRF**，可探测内网元数据（如 `http://169.254.169.254/...`）。
- **根治方案**：**完全忽略令牌 Header 中的 `jku` / `x5u`**！只从服务端自己静态配置的可信 Discovery / JWKS URL 拉取公钥。

### 6. 内嵌 `jwk` 公钥头信任滥用（CVE-2018-0114 类）
- **攻击原理**：攻击者自己生成 RSA 密钥对，把**自己的公钥**直接塞进 JWT Header 的 `"jwk": { ... }` 字段并用自己的私钥签名。若验签库错误地信任了内嵌 `jwk`，同样彻底沦陷。
- **根治方案**：验签逻辑绝不自动采用 Header 内嵌的 `jwk`（仅在 DPoP 等特定协议下按规范核对公钥指纹绑定）。

### 7. ECDSA 实现缺陷（如 Java CVE-2022-21449 “Psychic Signatures”）
- **攻击原理**：Java 15–18 的 ECDSA 验签实现未校验签名分量 $(r, s)$ 不为零，导致攻击者只需构造全零签名即可绕过任意 `ES256` JWT 与 TLS 认证。
- **根治方案**：保持运行时（JDK / OpenSSL / Go / Node.js）与底层密码库持续安全更新，优先考虑设计上更抗误用的 `Ed25519 (EdDSA)`。

---

## 二、Claims 校验缺失与业务逻辑绕过

即便签名验证无懈可击，业务层逻辑漏洞依然频发：

| 漏洞类型 | 典型错误代码 / 现象 | 危害后果 | 修复原则 |
| :--- | :--- | :--- | :--- |
| **误用 `decode` 代替 `verify`** | 网关外或某微服务仅调用 `jwt.decode(token)` 取 `sub` | 攻击者随便改 Payload 即可冒充任意用户（无需私钥） | 代码扫描规则**全面禁止业务鉴权链路出现 `jwt.decode()`** |
| **未校验 `aud`（跨服务重放）** | A 业务颁发的 JWT 被直接发往共享同一 IdP 的高危管理后台 B | 低权限边缘应用 Token 横向越权访问核心财务/后台服务 | 每个资源服务器**必须严格校验自身唯一标识存在于 `aud`** |
| **未校验 `typ`（跨令牌混淆）** | 把 OIDC `ID Token` 或重置密码邮件 JWT 塞进 `Authorization: Bearer` | 绕过 Access Token 权限边界，甚至拿普通 Token 当登出/改密令牌 | 按 RFC 9068 显式区分 `typ`（`at+jwt` / `logout+jwt`）并强制核验 |
| **未校验 `iss`（多租户/多 IdP 混淆）** | 仅验签名不核对签发者，或不同租户共享一套验签公钥 | A 租户管理员拿本租户令牌篡改租户头访问 B 租户数据 | 严格校验 `iss` 与租户边界 `tenant_id` 一致性 |
| **客户端角色/权限膨胀** | 信任前端传的 `user_id` 参数，未强制与 `req.user.sub` 比对 | **BOLA / IDOR 越权**（OWASP API1）：拿自己合法 Token 查/改他人订单 | 所有资源归属校验**只认验签后的 `req.user.sub`**，绝不信请求体/路径中的越权字段 |

---

## 三、OAuth 2.0 与联邦登录高频协议漏洞

### 1. `redirect_uri` 宽松匹配 + 开放重定向窃取授权码
- **攻击链**：IdP 允许前缀匹配 `https://app.com/*`，而 `app.com` 存在一处开放重定向接口 `/go?url=https://evil.com`。攻击者诱导用户点击 `redirect_uri=https://app.com/go?url=https://evil.com` → IdP 合法签发 `code` 并 302 跳转 → 浏览器二次跳转时把 `code`（或经由 `Referer`）直接送给 `evil.com`！
- **防御**：IdP 强制 `redirect_uri` **精确全等匹配** + 客户端强制启用 **PKCE**（即便 `code` 泄露，无 `code_verifier` 依然换不到 Token）。

### 2. 缺失 `state` 导致的 OAuth Login CSRF（账号绑定劫持）
- **攻击链**：攻击者在 GitHub 完成授权拿到指向**攻击者自己账号**的 `/callback?code=ATTACKER_CODE`，截停不消费，将链接发给受害者点击 → 若客户端不校验 `state`，受害者浏览器被强行登录进了攻击者账号（或在“绑定第三方账号”场景下把攻击者的 GitHub 静默绑定到了受害者本地账号，随后攻击者用自己 GitHub 一键接管受害者账号！）。
- **防御**：强制绑定高熵 `state` 到当前浏览器会话（或使用与会话绑定的 PKCE `code_verifier`），回调时严格比对并一次性销毁。

### 3. OAuth Mix-Up 攻击（多 IdP 客户端场景）
- **攻击链**：若客户端同时支持多个 IdP 且共用同一个 `/callback` URL，恶意或被劫持的 IdP 可在跳转中诱导客户端将 Honest IdP 颁发的 `code` 错误发往 Evil IdP 的 `/token` 端点。
- **防御**：为每个 IdP 配置独立的回调路径（如 `/callback/google`、`/callback/github`），并校验 RFC 9207 回调中的 **`iss` 授权响应参数**。

---

## 四、令牌泄露的五大隐蔽工程通道

1. **XSS + `localStorage`**：单处第三方统计/富文本 XSS 即可一行代码把全站活跃用户的长期 Token 打包发往攻击者服务器。
2. **URL Query 参数与日志明文打印**：
   - `GET /ws?token=eyJ...` 导致 Token 永久躺在 Nginx Access Log、ELK、APM（Sentry/Datadog）与浏览器历史中。
   - **WebSocket 鉴权替代方案**：优先通过同源 `HttpOnly` Cookie 握手，或先用正常 HTTP POST 换取一张 **一次性、10 秒过期、单用途的短 Ticket** 用于 WS 握手，或在连接建立后的首条加密应用帧发送 Token。
3. **CORS 危险配置（反射 Origin + `Credentials: true`）**：
   - 服务端盲目回显请求头里的 `Origin` 到 `Access-Control-Allow-Origin`，同时返回 `Access-Control-Allow-Credentials: true` → 任意恶意网站都能跨域带着受害者 Cookie 直接读取 `/api/me` 和 `/auth/refresh` 响应里的 Access Token！
4. **错误日志 / 链路追踪脱敏缺失**：全局异常中间件把完整 `req.headers` 打印进日志，直接暴露 `Authorization` 与 `Cookie`。
   - **防御**：日志框架（Pino / Winston / Zap）全局配置 `redact` 白名单，强制掩码 `authorization`、`cookie`、`set-cookie`、`x-api-key`、`refresh_token`、`client_secret`。
5. **私钥 / API Key 误提交进 Git 仓库**：
   - 一旦推送到远端（哪怕立刻新建一个 Commit 删掉，历史对象依然存在！），**首要动作不是改 Git，而是立刻在平台吊销并轮换泄露密钥**，随后再使用 `git filter-repo` 彻底重写历史清理（详见 [[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]）。

---

## 五、生产级 Token 安全上线核查清单（Checklist）

> [!tip] 每次发布认证系统或接入新微服务前逐项勾选

### 签发与密码学层
- [ ] 全链路强制 HTTPS（TLS 1.2+ / 推荐 TLS 1.3 + HSTS），禁止明文 HTTP 传输任何凭证
- [ ] 优先使用非对称签名（`EdDSA` / `ES256` / `RS256`），JWKS 支持三阶段平滑轮换与回源冷却限流
- [ ] 验签强制传入**固定算法白名单**，显式校验 `typ`、`iss`、`aud`、`exp`、`nbf`
- [ ] 彻底禁用 `alg: none`，忽略不可信的 `jku` / `x5u` / `jwk` Header，严格校验 `kid` 白名单
- [ ] JWT Payload 中**零敏感隐私数据**（无密码、手机号、身份证、内部密钥）
- [ ] API Key 与 Refresh Token 服务端**仅存哈希摘要**，比对一律使用 `timingSafeEqual`

### 生命周期与会话层
- [ ] Access Token 有效期控制在 **5–15 分钟**；Refresh Token 启用 **Rotation + 复用检测 + 绝对过期上限**
- [ ] 修改密码、禁用账号、权限降级时，通过 `valid_after` / `jti` 黑名单 / 吊销 Family 确保**立即生效**
- [ ] 登录成功与权限提升时，重新生成 Session ID 防御会话固定；敏感操作校验 `auth_time` 触发 Step-Up 认证

### Web / OAuth / 运维层
- [ ] 浏览器 Refresh Token / Session Cookie 必须配置 `HttpOnly; Secure; SameSite=Lax`（并尽量使用 `__Host-` 前缀）
- [ ] Cookie 认证端点叠加 `Sec-Fetch-Site` / `Origin` + Signed CSRF Token 防护
- [ ] OAuth 2.0 全面采用 **Authorization Code + PKCE (`S256`) + `state` + `nonce`**，禁用 Implicit 与 Password 模式，`redirect_uri` 精确匹配
- [ ] 网关、应用日志、APM 与报错响应已配置全量敏感 Header 与 Token 字段自动脱敏，仓库已开启 Pre-commit / Secret Scanning 密钥防泄露门禁

---

## 六、导航与关联阅读

- **上一篇**：[[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]]
- **下一篇**：[[07-production-architecture-and-troubleshooting|07-生产级Token架构与排障实战]]
- **Git 泄露密钥救援**：[[04-undo-recovery-reflog-and-bisect|04-Git撤销回退与数据救援]]
- **返回总览**：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | [[token-overview|Token全景速览]]
