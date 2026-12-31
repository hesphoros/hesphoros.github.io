---
title: 03 - Refresh Token 机制、无感续期、吊销体系与多端会话治理
aliases:
  - 03-Refresh Token机制、无感续期、吊销体系与多端会话治理
aliases:
  - Refresh Token轮换与复用检测
  - 无感刷新与单飞队列
  - JWT撤销与黑名单方案
  - 多端并发会话治理
tags:
  - refresh-token
  - token-rotation
  - token-revocation
  - session-management
  - oauth2
  - rfc9700
  - redis
domain: networking-and-security
topic: token-auth
order: 3
status: completed
rfc:
  - RFC 6749
  - RFC 7009
  - RFC 9700
related:
  - "[[04-networking-and-security/token-auth/00-moc]]"
  - "[[token-overview]]"
  - "[[01-auth-fundamentals-and-token-paradigms]]"
  - "[[02-jwt-jose-spec-and-paseto]]"
  - "[[04-oauth2-oidc-pkce-and-sso]]"
  - "[[07-production-architecture-and-troubleshooting]]"
created: 2026-12-30
updated: 2026-12-31
---

# 03 - Refresh Token 机制、无感续期、吊销体系与多端会话治理

> [!abstract] 核心概要
> **短期 Access Token + 长期 Refresh Token** 是现代前后端分离与移动端系统的标准双令牌架构。然而生产落地中真正的难点不在“发两张令牌”，而在：**如何通过 Rotation 与复用检测第一时间发现令牌被盗？如何在弱网并发与浏览器多标签页下避免误杀正常用户？如何在改密/封号时让无状态 JWT 毫秒级失效？如何设计“记住我”与多设备互踢？** 本篇逐一拆解这些核心工程难题。

所属模块：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | 上一篇：[[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]] | 下一篇：[[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]]

---

## 一、双令牌架构的本质权衡：风险窗口 vs 用户体验

如果系统只有一张 Token：
- TTL 设为 **15 分钟**：用户每 15 分钟就被踢回登录页，体验崩溃；
- TTL 设为 **30 天**：一旦泄露，攻击者整整 30 天畅行无阻，且无状态 JWT 难以立即失效。

双令牌架构通过**职责拆分**解决这一根本矛盾：

| 维度 | Access Token (AT) | Refresh Token (RT) |
| :--- | :--- | :--- |
| **核心职责** | 访问受保护业务 API | **仅用于向认证中心换取新的 AT（与新 RT）** |
| **形态推荐** | 短期 JWT（或 Opaque） | **高熵随机不透明串（32B CSPRNG）**，服务端仅存 `SHA-256` 哈希 |
| **有效期** | 极短：**5–15 分钟** | 较长：**7–30 天**（配合滑动+绝对过期上限） |
| **传输频率** | 高频（每个业务请求携带，暴露面大） | 极低频（每 15 分钟仅发往 `/auth/refresh` 一次） |
| **浏览器存储** | JS 内存变量（不落盘） | `HttpOnly + Secure + SameSite=Lax + Path=/auth/refresh` Cookie（精准限制 `Path` 进一步缩小暴露面！） |
| **服务端状态** | 尽量无状态（离线验签） | **强有状态（存入 Redis / DB，随时可吊销、可审计）** |

---

## 二、Refresh Token 轮换（Rotation）与复用检测（RFC 9700）

传统的静态 Refresh Token 在 30 天有效期内反复使用，一旦被窃取，攻击者与正常用户都能静默刷新长达一个月而无人察觉。

**RFC 9700（OAuth 2.0 Security Best Current Practice）** 针对公共客户端（SPA / 移动端）规定了现代核心防线：**Refresh Token Rotation + Automatic Reuse Detection**。

### 1. 令牌家族（Token Family）状态机

用户每次登录创建一条独立的 **Token Family（`family_id` / `sid`）**，家族内每次刷新都会作废旧 RT 并签发新 RT（构成单向链 `R1 → R2 → R3`）：

```mermaid
stateDiagram-v2
    [*] --> Active_R1: 登录成功，创建 Family F1 (当前有效: R1)
    Active_R1 --> Active_R2: 携带 R1 刷新 → R1 标记 USED，签发 R2
    Active_R2 --> Active_R3: 携带 R2 刷新 → R2 标记 USED，签发 R3
    Active_R2 --> Family_Revoked: ⚠️ 检测到已 USED 的 R1 被再次提交！<br/>判定令牌泄露，立即吊销整个 F1（含 R2）
    Active_R3 --> Family_Revoked: 用户主动登出 / 达到绝对过期时间
    Family_Revoked --> [*]: 强制重新登录并触发安全告警
```

### 2. 数据表 / Redis 核心结构设计

服务端**绝不存 Refresh Token 明文**，仅存其 `SHA-256` 哈希（`token_hash`）：

```sql
CREATE TABLE refresh_tokens (
  id              BIGINT PRIMARY KEY,
  token_hash      CHAR(64) NOT NULL UNIQUE,   -- SHA-256(raw_refresh_token)
  family_id       UUID NOT NULL,              -- 同一次登录会话共享同一 family_id
  user_id         BIGINT NOT NULL,
  device_id       VARCHAR(64) NOT NULL,
  status          ENUM('ACTIVE', 'USED', 'REVOKED') NOT NULL DEFAULT 'ACTIVE',
  used_at         TIMESTAMP NULL,             -- 记录被消耗时间，用于弱网宽限窗口判定
  replaced_by     CHAR(64) NULL,              -- 指向下一代 token_hash
  absolute_exp    TIMESTAMP NOT NULL,         -- 绝对过期上限（如首次登录 + 30 天，不可无限续命）
  expires_at      TIMESTAMP NOT NULL,         -- 本代 RT 滑动过期时间（如当前 + 7 天）
  ip_address      VARCHAR(45),
  user_agent      VARCHAR(255),
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_family (family_id),
  INDEX idx_user_active (user_id, status)
);
```

### 3. 生产必踩深坑：弱网重传与并发竞态的“宽限窗口（Grace Period）”

> [!warning] 现实网络不是理想状态机！
> 考虑移动 App 在地铁隧道中发起 `/auth/refresh(R1)`：
> 1. 服务端收到 `R1`，成功将其标记为 `USED` 并签发了 `R2`；
> 2. 响应包在回传手机途中丢包超时，客户端根本没收到 `R2`；
> 3. 客户端 2 秒后自动重试 `/auth/refresh(R1)`！
> 如果服务端采用“零容忍立即吊销整个 Family”，正常用户一进电梯就会被强制踢出登录！

**工业级解决方案（Leeway / Grace Window + 幂等缓存）**：
- 在 `R1` 被旋转为 `R2` 后的极短宽限期内（例如 **10–30 秒**，且仅允许同设备/同 IP 命中，并将结果短期加密缓存于 Redis）：
  - 若 `now - R1.used_at <= 15s` 且未超过宽限重试次数（如最多 1 次）：允许宽容处理（幂等返回或提示重试最新状态），**不立即判定为盗用**；
  - 若 `now - R1.used_at > 15s`（或 `R2` 已经被消耗到了 `R3` 却还收到 `R1`）：**100% 触发 Reuse Detection，原子吊销整个 `family_id`**，并向用户发送“异常登录会话已终止”安全提醒！

---

## 三、前端与多标签页无感续期工程实践

### 1. 主动预刷新（Proactive）vs 被动 401 刷新（Reactive）

| 策略 | 触发时机 | 优势 | 劣势 |
| :--- | :--- | :--- | :--- |
| **被动 401 刷新** | 业务接口返回 `401` 时拦截、刷新并重放原请求 | 实现简单、无需前端解析 JWT `exp` | 用户偶发感知多一次 RTT 延迟；上传大文件/非幂等请求中途 401 重放成本高 |
| **主动预刷新** | 定时器或请求拦截器检测到距离 `exp` 不足 60 秒时提前静默刷新 | 业务请求全程无 401 抖动、体验丝滑 | 需处理电脑休眠唤醒后定时器失准（仍需保留 401 兜底） |

**最佳实践**：**主动预刷新为主 + 被动 401 单飞队列兜底**。

### 2. 单标签页并发单飞锁（Single-Flight Queue）

页面首屏常并发发出 6–10 个 XHR/Fetch 请求，若 AT 刚好过期，必须用单飞 Promise 合并为**唯一一次** `/auth/refresh` 调用：

```javascript
let refreshPromise = null;

async function refreshAccessTokenSingleFlight() {
  if (!refreshPromise) {
    refreshPromise = fetch('/auth/refresh', {
      method: 'POST',
      credentials: 'include', // 自动携带 HttpOnly Refresh Cookie
    })
      .then(async (res) => {
        if (!res.ok) throw new Error('REFRESH_FAILED');
        const data = await res.json();
        setInMemoryAccessToken(data.accessToken);
        return data.accessToken;
      })
      .finally(() => {
        refreshPromise = null;
      });
  }
  return refreshPromise;
}
```

### 3. 容易被忽略的杀手级 Bug：浏览器多标签页（Multi-Tab）并发轮换！

> [!danger] 同一浏览器开了 5 个标签页时会发生什么？
> 5 个标签页**共享同一份 `HttpOnly` Refresh Cookie (`R1`)**，但各自的 JS 内存变量 `refreshPromise` 是**完全隔离**的！
> 当电脑休眠 20 分钟后唤醒，5 个标签页几乎同时向服务端发出 `/auth/refresh(R1)`：
> - Tab 1 成功把 `R1` 旋转成 `R2`；
> - 50ms 后 Tab 2 带着已经被消费的 `R1` 到达服务端 → **直接触发 Reuse Detection，把 5 个标签页全部踢下线！**

**现代浏览器完美解法：Web Locks API + `BroadcastChannel`**

```javascript
const authChannel = new BroadcastChannel('app_auth_sync');

authChannel.onmessage = (event) => {
  if (event.data.type === 'TOKEN_UPDATED') {
    setInMemoryAccessToken(event.data.accessToken);
  } else if (event.data.type === 'LOGOUT') {
    clearInMemoryAccessToken();
    window.location.href = '/login';
  }
};

async function crossTabSafeRefresh(failedAccessToken) {
  // 利用浏览器原生跨标签页互斥锁，确保同一时刻全浏览器只有一个 Tab 在执行 Refresh
  return navigator.locks.request('auth_refresh_lock', async () => {
    // 拿到锁后先检查：是不是刚才别的 Tab 已经刷新成功并广播了新 AT？
    const currentToken = getInMemoryAccessToken();
    if (currentToken && currentToken !== failedAccessToken) {
      return currentToken; // 直接复用其他 Tab 刚换回来的新 AT！
    }

    const newAccessToken = await refreshAccessTokenSingleFlight();
    // 广播新 AT 给其他所有标签页
    authChannel.postMessage({ type: 'TOKEN_UPDATED', accessToken: newAccessToken });
    return newAccessToken;
  });
}
```

---

## 四、无状态 JWT 的终极难题：吊销（Revocation）与强制下线体系

“JWT 一旦签发在过期前无法撤销”是面试和生产架构的高频痛点。实际工程中**不存在绝对纯无状态又能秒级踢人的银弹**，而是根据业务安全等级采用**分层吊销策略**：

### 四大主流吊销方案全景对比

| 方案 | 核心机制 | 每次请求是否查存储 | 内存占用 | 生效延迟 | 适用场景 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **1. 极短 TTL（被动过期）** | Access Token 仅设 3–5 分钟，吊销只删 Refresh Token | ❌ 纯离线验签 | 零 | 最慢 3–5 分钟 | 对即时封禁容忍度高的普通 C 端读业务 |
| **2. `jti` 黑名单（Deny-List）** | 登出/封号时把 `jti` 写入 Redis，TTL = `exp - now` | ✅ 查 Redis（可前置本地布隆过滤器/PubSub 推送） | 极低（仅存已撤销且未过期的极少数 `jti`） | **毫秒级** | 大多数需要“主动登出即失效”的互联网产品 |
| **3. 用户级 `valid_after` / 版本号** | Redis 存 `user:{uid}:valid_after`（改密/全端下线时间戳）；验签判定 `jwt.iat >= valid_after` | ✅ 查 Redis / 本地短缓存 | 极低（每活跃用户 8 字节） | **毫秒级** | **修改密码、账号被盗封禁、角色降权**一键清空所有历史 Token |
| **4. 会话 `sid` 白名单 / 幻影令牌** | 令牌携带 `sid`，网关校验 Redis 中 `session:{sid}` 仍存活 | ✅ 查 Redis（可本地缓存几秒） | 中（所有在线会话） | **毫秒级** | 金融、政企、B 端后台（强管控、需查看所有在线设备并精准踢出） |

### 组合拳工程实现（Redis + 内存广播极致性能）

对于高并发网关，可以通过 **Redis Pub/Sub（或 Redis Streams）将极少量的吊销事件实时广播到所有网关节点的本地 LRU 缓存**，从而同时实现 **零网络 RTT 的本地查表** + **亚秒级全集群吊销生效**：

```javascript
// 1. 触发单令牌吊销（用户点退出）
async function revokeSingleToken(redis, payload) {
  const ttl = payload.exp - Math.floor(Date.now() / 1000);
  if (ttl > 0) {
    await redis.set(`revoked:jti:${payload.jti}`, '1', { EX: ttl });
    await redis.publish('auth:revocation', JSON.stringify({ type: 'jti', id: payload.jti, exp: payload.exp }));
  }
}

// 2. 触发用户全设备强制下线（用户修改密码 / 管理员封号）
async function revokeAllUserTokens(redis, userId) {
  const nowSec = Math.floor(Date.now() / 1000);
  await redis.set(`user:valid_after:${userId}`, String(nowSec));
  // 同时将该用户所有 refresh_tokens 家族全部标记为 REVOKED
  await db.query('UPDATE refresh_tokens SET status = "REVOKED" WHERE user_id = ?', [userId]);
  await redis.publish('auth:revocation', JSON.stringify({ type: 'user', userId, validAfter: nowSec }));
}

// 3. 网关验签中间件判定逻辑
async function isTokenRevoked(redis, payload) {
  // 检查单个 jti 黑名单
  if (await redis.exists(`revoked:jti:${payload.jti}`)) return true;
  // 检查用户级全局失效水位线
  const validAfter = await redis.get(`user:valid_after:${payload.sub}`);
  if (validAfter && payload.iat < Number(validAfter)) return true;
  return false;
}
```

---

## 五、多端并发登录、“记住我”与会话安全治理

### 1. “记住我（Remember Me）”的正确实现
- ❌ **错误做法**：把 Access Token 设为 30 天。
- ✅ **正确做法**：
  - Access Token 始终保持 **10–15 分钟**；
  - 未勾选“记住我”：Refresh Token Cookie 不设 `Max-Age`/`Expires`（浏览器关闭即清理的 **Session Cookie**），服务端 RT TTL 设为 12–24 小时；
  - 勾选“记住我”：Refresh Token Cookie 设为持久化 Cookie（如 30 天），服务端记录 `expires_at`（滑动 7 天）与 `absolute_exp`（绝对上限 30 天）。
  - **敏感操作二次认证（Step-Up Authentication）**：即使处于“记住我”状态，当用户执行**修改密码、绑定手机、大额支付、导出 API Key** 时，检查令牌中 `auth_time`（上次主动认证时间），若超过 15 分钟则强制要求重新输入密码或完成 MFA/Passkey 校验！

### 2. 多设备并发管控模型（按 `family_id` / `sid` 建模）

为每台登录设备维护一条独立的 `session` 记录（关联其 `family_id`、设备型号、操作系统、最近活跃 IP/地理位置、最后活跃时间）：

| 业务管控策略 | 实现方式 | 典型产品 |
| :--- | :--- | :--- |
| **同端互斥（单设备登录）** | 新设备在 `platform='ios'` 登录时，自动吊销该用户同一 `platform` 下所有旧 `family_id`，并下推 WebSocket 通知“您的账号已在另一台设备登录” | 微信、网银、游戏客户端 |
| **最大并发数上限（如最多 3 台）** | 按 `user_id` 查询活跃会话按 `last_active_at` 排序，超过 3 台时按 FIFO 淘汰最早设备（或拒绝新登录） | Netflix、视频会员、SaaS 席位制 |
| **自由多端 + 可视化管理** | 不限制数量，在“账号安全 → 已登录设备”列表展示所有活跃 `family_id`，支持用户**单台精准踢出**或**一键退出所有其他设备** | GitHub、Google、Notion |

### 3. 异常会话风险感知（Risk-Based Session Protection）
刷新 Refresh Token 时可结合风控信号动态决策：
- **轻度变化**（如手机从 Wi-Fi 切到 5G 导致 IP 变动、UA 微小版本升级）：**正常放行**，切勿简单粗暴强绑定 IP（会导致移动网络用户频繁掉线！）；
- **高危异常**（如 5 分钟内跨洲地理位置跳跃 + 完全不同的设备指纹 + TLS JA3 指纹突变）：拒绝静默刷新，要求 Step-Up MFA 验证并通知用户。

---

## 六、导航与关联阅读

- **上一篇**：[[02-jwt-jose-spec-and-paseto|02-JWT与JOSE规范家族及PASETO]]
- **下一篇**：[[04-oauth2-oidc-pkce-and-sso|04-OAuth 2.0与OIDC协议剖析]]
- **生产代码与排障**：[[07-production-architecture-and-troubleshooting|07-生产级Token架构与排障实战]]
- **返回总览**：[[04-networking-and-security/token-auth/00-moc|Token知识体系MOC]] | [[token-overview|Token全景速览]]
