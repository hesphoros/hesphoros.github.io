---
title: 04 - OAuth 2.0 与 OIDC 协议深度剖析：授权流、PKCE、联邦登录与 SSO
aliases:
  - 04-OAuth 2.0与OIDC协议深度剖析：授权流、PKCE、联邦登录与SSO
aliases:
  - OAuth2与OIDC深度解析
  - Authorization Code与PKCE
  - OIDC ID Token校验
  - 单点登录SSO与单点登出SLO
tags:
  - oauth2
  - oidc
  - pkce
  - sso
  - federation
  - authentication
  - authorization
  - rfc6749
  - rfc7636
  - rfc9700
domain: networking-and-security
topic: token-auth
order: 4
status: completed
rfc:
  - RFC 6749
  - RFC 6750
  - RFC 7636
  - RFC 8414
  - RFC 8628
  - RFC 8693
  - RFC 9126
  - RFC 9700
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
  - "[[token-overview]]"
  - "[[02-jwt-jose-spec-and-paseto]]"
  - "[[03-refresh-token-rotation-revocation-and-sessions]]"
  - "[[05-api-key-hmac-csrf-and-m2m]]"
  - "[[06-token-security-attacks-and-checklist]]"
created: 2026-12-30
updated: 2026-12-31
---

# 04 - OAuth 2.0 与 OIDC 协议深度剖析：授权流、PKCE、联邦登录与 SSO

> [!abstract] 核心概要
> **OAuth 2.0** 是互联网使用最广泛的**委托授权框架**，而构建在其之上的 **OpenID Connect (OIDC)** 则是现代联邦登录与单点登录（SSO）的事实标准。本篇彻底厘清 OAuth 2.0 与 OIDC 的边界，以报文级粒度拆解 **Authorization Code + PKCE**、**Client Credentials**、**Device Flow** 与 **Token Exchange**，详解 **ID Token 强制校验清单** 以及 **SSO / 单点登出（SLO）** 的工程实现。

所属模块：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | 上一篇：[[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]] | 下一篇：[[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]]

---

## 一、OAuth 2.0 vs OIDC vs SAML 2.0：定位边界彻底厘清

一个经典的反模式是“直接拿 OAuth 2.0 当登录认证协议用”（比如拿第三方 Access Token 能调通接口就认为用户登录成功），这曾导致大规模的**令牌注入（Access Token Injection）与跨应用冒充漏洞**。

| 协议 | 本质定位 | 令牌格式 | 传输机制 | 典型场景 |
| :--- | :--- | :--- | :--- | :--- |
| **OAuth 2.0 (RFC 6749)** | **授权框架（Authorization）**：“允许应用 A 读取我在 B 站的头像和仓库” | **Access Token**（格式协议不限，JWT 或 Opaque） | REST / JSON + HTTPS | 开放平台 API 委托访问、App 访问后端资源 |
| **OIDC (OpenID Connect 1.0)** | 构建在 OAuth 2.0 之上的**身份认证层（Authentication）**：“证明当前登录者是张三” | **ID Token（强制 JWT）** + Access Token | REST / JSON + Discovery + JWKS | 第三方“使用 Google / GitHub / Apple 登录”、企业现代 SSO |
| **SAML 2.0** | 传统企业级身份认证与授权联盟标准 | XML Assertion（XML 数字签名） | 浏览器表单 POST 重定向 | 政企/传统 SaaS 内部 ADFS / Okta 企业级 SSO |

> [!tip] 一句话记住 OAuth 2.0 与 OIDC 的区别
> - **酒店房卡 = OAuth 2.0 Access Token**：刷卡门就开，但门锁并不关心、也不证明持卡人身份证上叫什么名字（**只证明权限**）。
> - **身份证/护照 = OIDC ID Token**：由权威机构（IdP）签发并盖章，明确写明签发对象 `aud` 与主体 `sub`，专门用来向客户端**证明“你是谁”**。

---

## 二、OAuth 2.0 核心角色、客户端分类与标准端点

### 1. 四大核心角色
1. **Resource Owner（资源所有者）**：终端用户。
2. **Client（客户端应用）**：请求访问受保护资源的应用（Web 后端、SPA、手机 App、CLI）。
3. **Authorization Server（授权服务器 / IdP）**：验证用户身份并签发令牌（如 Auth0、Keycloak、Okta、Google Accounts、自建认证中心）。
4. **Resource Server（资源服务器）**：托管用户数据并校验 Access Token 的业务 API 服务。

### 2. 机密客户端 vs 公共客户端（决定安全边界！）

| 客户端类型 | 能否安全保管 `client_secret`？ | 典型形态 | 安全要求 |
| :--- | :---: | :--- | :--- |
| **机密客户端（Confidential Client）** | ✅ 可以（代码运行在受控后端） | 传统 SSR Web、BFF 服务端、后端微服务 | 必须校验客户端身份（`client_secret` / `private_key_jwt` / mTLS）+ 依然推荐开启 PKCE |
| **公共客户端（Public Client）** | ❌ **绝对不能**（前端 JS / APK / IPA 均可被反编译提取） | 纯前端 SPA、原生 iOS/Android App、桌面 Electron、CLI | **严禁内置 `client_secret`！必须强制使用 PKCE + Refresh Token Rotation** |

### 3. OIDC / OAuth 自动发现端点（Discovery）
现代客户端无需手动硬编码一堆 URL，只需请求一次 **`GET https://idp.example.com/.well-known/openid-configuration`**（RFC 8414），即可自动获取全部标准端点：
- `authorization_endpoint`（`/authorize`）：浏览器前端通道，用户登录与授权确认；
- `token_endpoint`（`/oauth/token`）：后端/安全通道，换取与刷新令牌；
- `jwks_uri`（`/.well-known/jwks.json`）：拉取验签公钥；
- `userinfo_endpoint`（`/userinfo`）：用 Access Token 拉取扩展用户资料；
- `introspection_endpoint`（`/introspect`，RFC 7662）与 `revocation_endpoint`（`/revoke`，RFC 7009）。

---

## 三、核心授权流深度拆解：Authorization Code + PKCE（RFC 7636）

这是 **OAuth 2.1 与 RFC 9700 唯一推荐用于所有有终端用户参与场景（Web / SPA / Mobile）的标准流程**。

### 1. 为什么必须叠加 `state`、`PKCE` 与 `nonce` 三道护城河？

| 参数 | 生成位置 | 校验位置 | 核心防御的攻击 |
| :--- | :--- | :--- | :--- |
| **`state`** | 客户端随机高熵值（存 Session/Cookie） | 客户端回调 `/callback` 时核对一致 | **防 OAuth CSRF / 登录劫持**（阻止攻击者把自己的授权码 `code` 塞给受害者浏览器，诱使受害者登录进攻击者账号） |
| **`PKCE` (`code_verifier` & `code_challenge`)** | 客户端生成 43–128 字符高熵 `code_verifier`，算 `BASE64URL(SHA256(code_verifier))` 得 `code_challenge` | IdP 在 `/oauth/token` 校验 `SHA256(code_verifier) == 原 code_challenge` | **防授权码拦截（Authorization Code Interception）与注入**：即使恶意 App 劫持了自定义 URL Scheme 里的 `code`，没有原始 `code_verifier` 也换不到 Token！ |
| **`nonce`**（OIDC 专属） | 客户端随机高熵值 | 客户端收到 ID Token 后校验 Payload 里的 `nonce` 与发出时一致 | **防 ID Token 重放攻击**，将前端浏览器请求与最终签发的 ID Token 强绑定 |

### 2. 完整报文级交互时序

```mermaid
sequenceDiagram
    autonumber
    participant U as User / Browser
    participant C as Client App (SPA / BFF / Mobile)
    participant IdP as Authorization Server (IdP)

    Note left of C: 1. 生成随机 state、nonce<br/>2. 生成随机 code_verifier (32B)<br/>3. code_challenge = BASE64URL(SHA256(verifier))
    U->>C: 点击登录
    C-->>U: 302 重定向到 IdP /authorize
    U->>IdP: GET /authorize?response_type=code&client_id=app_1<br/>&redirect_uri=https://app.com/cb&scope=openid+profile+email<br/>&state=st_9a8b&nonce=nc_7x6y<br/>&code_challenge=E9Melhoa2Owv...&code_challenge_method=S256

    Note right of IdP: 用户完成密码/Passkey/MFA 登录并授权<br/>IdP 绑定存储 (code ↔ client_id, redirect_uri, code_challenge, nonce)
    IdP-->>U: 302 Location: https://app.com/cb?code=SplxlOBeZQQYbYS6WxSbIA&state=st_9a8b
    U->>C: GET /cb?code=SplxlOBeZQQYbYS6WxSbIA&state=st_9a8b

    Note left of C: 严格比对回调 state == 本地 state（不一致立即中止！）
    C->>IdP: POST /oauth/token (application/x-www-form-urlencoded)<br/>grant_type=authorization_code&code=SplxlOBeZQQYbYS6WxSbIA<br/>&redirect_uri=https://app.com/cb&client_id=app_1<br/>&code_verifier=dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk<br/>(+ 机密客户端附带 client_secret 或 client_assertion)

    Note right of IdP: 1. 校验 code 未过期且仅一次性使用（立即销毁 code）<br/>2. 校验 redirect_uri & client_id 完全匹配<br/>3. 校验 BASE64URL(SHA256(code_verifier)) == code_challenge
    IdP-->>C: 200 OK { access_token, refresh_token, id_token, expires_in: 900, token_type: "Bearer" }
    Note left of C: 校验 ID Token 签名、iss、aud、exp、nonce 后建立本地会话！
```

> [!warning] `redirect_uri` 校验黄金铁律（RFC 9700）
> 授权服务器**必须执行精确字符串全等匹配（Exact String Matching）**校验 `redirect_uri`！**绝对禁止**使用前缀匹配、正则通配符（如 `https://*.example.com/*`）或允许开放重定向路径，否则攻击者可把 `code` 重定向窃取到自己的域名下。

---

## 四、其他现代标准授权模式与废弃模式盘点

### 1. Client Credentials Grant（客户端凭证模式：纯 M2M）
用于**无终端用户参与的后端服务间调用**（如定时账单服务调支付对账 API）：
```http
POST /oauth/token HTTP/1.1
Host: auth.example.com
Content-Type: application/x-www-form-urlencoded
Authorization: Basic <base64(client_id:client_secret)>

grant_type=client_credentials&scope=billing:read+ledger:sync
```
- 不签发 Refresh Token（过期直接再次用凭证换新 Access Token 即可）。
- 高安全场景可用 **`private_key_jwt`（RFC 7523）** 或 **mTLS（RFC 8705）** 替代静态 `client_secret`。

### 2. Device Authorization Grant（设备授权模式，RFC 8628）
用于**没有浏览器或输入极度不便的设备**（CLI 工具如 `gh auth login`、智能电视、IoT 终端）：
1. 设备请求 `POST /oauth/device/code`，拿到 `device_code`（设备私密轮询用）、`user_code`（如 `WDJB-MJHT`）与 `verification_uri`（如 `https://github.com/login/device`）；
2. 屏幕提示用户在手机/电脑上打开该网址并输入 `user_code` 完成登录授权；
3. 设备按服务端返回的 `interval`（如每 5 秒）后台轮询 `POST /oauth/token`（收到 `authorization_pending` 继续等，收到 `slow_down` 则加大间隔），直到用户确认后拿到 Access Token。

### 3. Token Exchange（令牌交换，RFC 8693）
微服务链路 `Client → Service A → Service B` 中的安全令牌传播机制：
- **反模式**：Service A 把客户端发来的广权限 Access Token 原封不动透传给 Service B（一旦 B 被攻破，攻击者可冒充用户调任何服务）。
- **RFC 8693 标准解法**：Service A 带着用户 Token 去授权中心申请 **Token Exchange**，换取一张 **`aud` 仅限 Service B、`scope` 衰减为最小必要权限、并带有 `act`（Actor）链声明** 的短期委派 Token。

### 4. 已正式废弃的两种老旧模式（OAuth 2.1 / RFC 9700 已移除）
- ❌ **Implicit Grant（隐式模式，`response_type=token`）**：直接把 Access Token 拼在浏览器回调 URL `#access_token=...` 中返回，极易经由浏览器历史、恶意扩展、开放重定向泄露，且无法实施 Refresh Token Rotation。**全面由 Authorization Code + PKCE 取代**。
- ❌ **Resource Owner Password Credentials（密码模式，`grant_type=password`）**：让第三方客户端直接收集用户的明文账号密码去换 Token，彻底违背 OAuth 委托授权初衷，且完全无法支持 MFA / Passkey / SSO 联邦登录。

---

## 五、OIDC ID Token 深度解析与强制校验清单

当你实现“使用 Google / GitHub / 企业 OIDC 登录”时，收到 `id_token` 后绝不能简单 `base64` 解开就信！

### ID Token 典型 Payload 结构
```json
{
  "iss": "https://accounts.google.com",
  "sub": "110169484474386276334",       // 该 IdP 内全局唯一且不可变的用户 ID
  "aud": "your-client-id.apps.googleusercontent.com",
  "azp": "your-client-id.apps.googleusercontent.com",
  "exp": 1766134800,
  "iat": 1766131200,
  "auth_time": 1766131195,              // 用户最近一次真实交互认证时间（用于 Step-Up 校验）
  "nonce": "nc_7x6y5z",                 // 防重放随机数
  "amr": ["pwd", "hwk"],                // Authentication Methods References（如密码 + 硬件安全密钥）
  "acr": "urn:mace:incommon:iap:silver",// 认证保证等级
  "email": "alice@example.com",
  "email_verified": true                // ⚠️ 关联本地账号前必须检查 email_verified === true！
}
```

> [!danger] OIDC 账号关联高危漏洞：千万别只靠 `email` 绑定本地用户！
> 1. 必须以 **`(iss, sub)` 二元组** 作为第三方用户的唯一主键（不同 IdP 的 `sub` 可能重复，而同一用户的 `email` 可能会修改）。
> 2. 若需按邮箱自动合并历史本地账号，**必须同时确认 `email_verified === true` 且该 IdP 是可信邮箱域名权威方**，否则攻击者在某允许未验证邮箱的 IdP 上注册受害者邮箱即可接管账号（Account Takeover）！

### 客户端校验 ID Token 的 7 步必检清单（OIDC Core Section 3.1.3.7）
1. **验签名**：通过 Discovery 获取 `jwks_uri`，以固定算法白名单校验 JWT 签名（绝不信任 `alg: none`）；
2. **验 `iss`**：精确全等于目标 IdP 的 Issuer URL；
3. **验 `aud`**：必须包含本应用的 `client_id`（若 `aud` 是多值数组，还必须校验 `azp` 等于本应用 `client_id`）；
4. **验 `exp` 与 `iat`**：确保未过期（允许 ≤30s 时钟偏差）；
5. **验 `nonce`**：严格等于发起 `/authorize` 时存在本地的 `nonce`（防止重放）；
6. **验 `auth_time`**（如配置了 `max_age`）：确认用户是近期刚主动认证而非陈旧 SSO 会话；
7. **绝不把 ID Token 发往业务资源 API**：ID Token 的 `aud` 是客户端应用本身，发给业务资源服务器属于协议误用，资源 API 只应接受 Access Token。

---

## 六、单点登录（SSO）与单点登出（SLO）架构剖析

### 1. 基于 OIDC 的跨域 SSO 工作原理
当企业旗下有 `mail.corp.com`（App A）和 `crm.corp.com`（App B），均接入统一认证中心 `sso.corp.com`（IdP）：
1. 用户首次访问 App A → 无局部会话 → 302 跳转至 `sso.corp.com` → 用户登录，IdP 在 `sso.corp.com` 域下种下 **全局 SSO Cookie** → 带授权码跳回 App A，建立 App A 局部会话；
2. 用户接着打开 App B → 无局部会话 → 302 跳转至 `sso.corp.com` → 浏览器自动携带 `sso.corp.com` 的全局 SSO Cookie → **IdP 识别已登录，跳过输入密码页面直接静默 302 带授权码回跳 App B** → App B 建立局部会话，完成无感单点登录！

### 2. SSO 真正的硬骨头：单点登出（SLO, Single Logout）

用户在 App A 点击退出登录时，仅仅删掉 App A 的 Cookie 是不够的——IdP 的全局 Cookie 和 App B 的局部会话依然存活！OIDC 提供两种标准 SLO 机制：

| 机制 | 通道 | 工作方式 | 优缺点 |
| :--- | :--- | :--- | :--- |
| **Front-Channel Logout** | 浏览器前端 | IdP 登出页渲染一堆隐藏 `<iframe src="https://appB/logout">` 通知各子应用清 Cookie | 实现简单，但极易被现代浏览器**第三方 Cookie 拦截（ITP / SameSite）**或用户提前关掉标签页导致登出失败 |
| **Back-Channel Logout**（✅ 生产推荐） | 服务端直连 HTTP POST | IdP 后端直接向各已登录子应用注册的 `backchannel_logout_uri` 发送 POST 请求，携带签名的 **`logout_token`**（JWT，含 `typ: logout+jwt`、`sub`、`sid`、`jti`，不含 `nonce`） | **彻底不依赖浏览器与第三方 Cookie！** 子应用收到后按 `sid`/`sub` 吊销本地 Redis 会话与 Refresh Token，可靠性极高 |

---

## 七、现代 OAuth 2.0 进阶安全扩展（金融 / 高安全 FAPI 2.0）

- **PAR（Pushed Authorization Requests，RFC 9126）**：不再把敏感授权参数暴露在浏览器地址栏 `/authorize?scope=...`，而是由后端先通过机密通道 `POST /par` 推送参数换取一个不透明 `request_uri`，浏览器仅携带极短的 `?client_id=...&request_uri=urn:ietf:params:oauth:request_uri:...` 跳转，彻底杜绝前端篡改授权参数。
- **RAR（Rich Authorization Requests，RFC 9396）**：当扁平字符串 `scope: "pay"` 不足以表达复杂细粒度授权（如“仅允许向账号 X 转账 ≤500 元”）时，使用结构化 JSON `authorization_details` 精确描述授权意图。
- **DPoP（RFC 9449）与 mTLS 证书绑定（RFC 8705）**：把签发的 Access Token / Refresh Token 与客户端密钥强绑定（详见下一篇）。

---

## 八、导航与关联阅读

- **上一篇**：[[03-refresh-token-rotation-revocation-and-sessions|03-Refresh Token与多端会话治理]]
- **下一篇**：[[05-api-key-hmac-csrf-and-m2m|05-API Key、HMAC、CSRF与M2M认证]]
- **安全攻防复盘**：[[06-token-security-attacks-and-checklist|06-Token安全攻防全景]]
- **返回总览**：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | [[token-overview|Token全景速览]]
