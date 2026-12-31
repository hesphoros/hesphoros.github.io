---
title: 07 - HTTPS、TLS、HTTP/2、HTTP/3 的基本原理
aliases:
  - 07-HTTPS-TLS与HTTP协议演进
aliases:
  - HTTPS TLS HTTP2 HTTP3
  - HTTPS与TLS原理
  - HTTP协议演进
tags:
  - api-research
  - http-fundamentals
  - https
  - tls
  - http2
  - http3
  - quic
  - rfc8446
  - rfc9113
  - rfc9114
domain: networking-and-security
topic: api-research
order: 7
status: completed
rfc:
  - RFC 8446
  - RFC 9000
  - RFC 9113
  - RFC 9114
related:
  - "[[04-networking-and-security/api-research/01-http-fundamentals/00-moc]]"
  - "[[02-http-request-and-response]]"
  - "[[04-http-message-elements]]"
  - "[[08-http-specs-and-rfc9110-guide]]"
  - "[[09-http-debugging-httpie-httpbin]]"
  - "[[ssl-tls-overview]]"
created: 2026-12-15
updated: 2026-12-31
---

# 07 - HTTPS、TLS、HTTP/2、HTTP/3 的基本原理

> [!abstract] 核心概要
> HTTP 协议的演进围绕两条主线展开：**安全性**（从明文 HTTP 到 **HTTPS / TLS 1.3**）与 **传输性能**（从串行文本 **HTTP/1.1**，演进到基于 TCP 多路复用的 **HTTP/2**，再到基于 UDP/QUIC 彻底消除队头阻塞的 **HTTP/3**）。值得注意的是，无论底层传输如何巨变，上层的 **HTTP 语义（URL、方法、首部、状态码）始终保持一致**（RFC 9110）。

所属模块：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线与MOC]] | 上一篇：[[06-data-formats-json-form-multipart|06-数据格式与编码]] | 下一篇：[[08-http-specs-and-rfc9110-guide|08-HTTP规范体系与RFC9110导读]]

---

## 一、协议栈演进全景图

```mermaid
flowchart LR
    subgraph H1["HTTP/1.1 (明文 / HTTPS)"]
        A1["HTTP/1.1 (文本报文)"] --> B1["TLS 1.2 / 1.3 (可选)"] --> C1["TCP"] --> D1["IP"]
    end

    subgraph H2["HTTP/2 (RFC 9113)"]
        A2["HTTP/2 (二进制分帧 + HPACK)"] --> B2["TLS 1.2 / 1.3 (浏览器强制)"] --> C2["TCP"] --> D2["IP"]
    end

    subgraph H3["HTTP/3 (RFC 9114)"]
        A3["HTTP/3 (帧 + QPACK)"] --> B3["QUIC (内置 TLS 1.3 + 可靠流复用)"] --> C3["UDP"] --> D3["IP"]
    end
```

---

## 二、HTTPS 与 TLS 核心原理

**HTTPS 并不是一种全新的应用层协议，而是 `HTTP over TLS`**：在 HTTP 与传输层（TCP）之间插入了 **TLS（Transport Layer Security）** 安全层（底层基础概念可交叉参阅站内笔记 [[ssl-tls-overview|SSL/TLS协议详解]]）。

### 1. HTTPS 解决的三大明文风险
1. **防窃听（机密性 Confidentiality）**：使用高强度**对称加密**（如 `AES-256-GCM`、`ChaCha20-Poly1305`）加密所有应用数据（URL 路径、Headers、Cookies、Body 全部加密，但 TCP IP/端口与明文 SNI 域名仍可见，除非启用 ECH）。
2. **防篡改（完整性 Integrity）**：现代 TLS 1.3 强制使用 **AEAD（带关联数据的认证加密）** 算法，任何 1 bit 篡改都会导致认证标签校验失败并断开连接。
3. **防冒充 / 中间人攻击（真实性 Authenticity）**：通过 **X.509 数字证书** 与 **PKI / CA 信任链** 证明“对方真的是 `api.example.com`”。

### 2. 混合加密与 CA 证书链验证
- **为什么既用非对称又用对称？**
  - 非对称加密（RSA / ECDHE）适合在不安全信道上**验证身份与协商密钥**，但计算开销大。
  - 对称加密加解密速度极快（硬件 AES-NI 加速），用于握手后的**海量业务数据传输**。
- **数字证书校验核心四步**：
  1. **信任链验证**：沿站点证书 → 中间 CA 证书 → 客户端操作系统/浏览器内置的**根 CA（Root CA）** 逐级验证数字签名。
  2. **域名匹配**：检查证书的 **SAN（Subject Alternative Name）** 是否匹配访问的 Host。
  3. **有效期验证**：检查 `Not Before` 与 `Not After`（这也是客户端系统时间错乱会导致 HTTPS 报错的原因）。
  4. **吊销状态检查**：CRL / OCSP / OCSP Stapling。
- **两个必须知道的 TLS 扩展**：
  - **SNI（Server Name Indication）**：客户端在 `ClientHello` 中明文告知想访问哪个域名，使**同一 IP:443** 能托管多个不同域名的 HTTPS 证书。
  - **ALPN（Application-Layer Protocol Negotiation）**：客户端在 `ClientHello` 中声明支持 `h2, http/1.1`，服务端在 `ServerHello` 直接选定协议，**省去额外的协议升级往返**。

### 3. TLS 1.2 vs TLS 1.3（RFC 8446）握手对比

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server

    Note over C,S: TLS 1.3 完整握手 (仅 1-RTT 即可开始发加密 HTTP!)
    C->>S: ClientHello (支持套件 + KeyShare 公钥参数 + SNI + ALPN)
    S-->>C: ServerHello (选定套件 + KeyShare 公钥) + {EncryptedExtensions + Certificate + CertificateVerify + Finished}
    Note over C,S: 双方基于 ECDHE 独立算出相同会话密钥，此时服务端可立刻发加密数据
    C->>S: {Finished} + {加密的 HTTP Request}
    S-->>C: {加密的 HTTP Response}
```

| 特性 | TLS 1.2 (RFC 5246) | TLS 1.3 (RFC 8446) |
| :--- | :--- | :--- |
| **首次握手延迟** | **2-RTT**（先协商算法，再交换密钥参数） | **1-RTT**（`ClientHello` 直接带 KeyShare 猜中常用曲线） |
| **会话恢复延迟** | 1-RTT | **0-RTT**（PSK 早期数据，但需注意**重放攻击风险**，仅限幂等请求） |
| **前向保密（PFS）** | 可选（RSA 密钥交换不具备 PFS） | **强制开启**（只保留临时 ECDHE，即使服务器私钥日后泄露，历史抓包流量依然无法解密） |
| **密码套件** | 杂乱且包含弱算法（CBC、RC4、SHA-1） | 极度精简，仅保留 5 种现代 **AEAD** 套件 |
| **握手消息加密** | 证书明文传输 | `ServerHello` 之后包括证书在内**全部加密** |

> [!tip] 抓包与逆向视角关联
> 在后续 `07-APITrafficAnalysis` 与 `09-MobileDynamicAnalysis` 中，Charles/mitmproxy 解密 HTTPS 的本质是**自签根 CA 充当受控中间人**；而开启了 **SSL Pinning（证书锁定）** 的 App 会绕过系统根证书库、硬编码校验服务端公钥哈希，从而拒绝抓包代理。

---

## 三、HTTP/1.1 性能瓶颈与 HTTP/2（RFC 9113）

### 1. HTTP/1.1 的三大痛点
1. **应用层队头阻塞（HTTP HOL Blocking）**：同一 TCP 连接上必须按顺序一问一答，一个慢查询卡死整条连接（回顾 [[02-http-request-and-response#六、连接管理：短连接、Keep-Alive 与 Pipelining|02-HTTP请求与响应结构]]）。浏览器被迫对同一域名开 **6 条并发 TCP 连接**，甚至催生了“域名分片（Domain Sharding）”这种黑魔法。
2. **头部明文且高度冗余**：每个请求反复发送几百字节到几 KB 的重复 `User-Agent`、`Cookie`、`Accept`。
3. **纯文本解析低效且易出歧义**：换行、空白与大小写变体多，解析复杂且引发请求走私安全漏洞。

### 2. HTTP/2 的四大核心突破

HTTP/2 在语义层与 TCP 之间引入了 **二进制分帧层（Binary Framing Layer）**：

```mermaid
flowchart TD
    Conn["单条 TCP 连接 (Connection)"] --> S1["Stream 1 (请求/响应 A)"]
    Conn --> S3["Stream 3 (请求/响应 B)"]
    Conn --> S5["Stream 5 (请求/响应 C)"]
    S1 --> F1["HEADERS Frame + DATA Frame"]
    S3 --> F3["HEADERS Frame + DATA Frame"]
    S5 --> F5["HEADERS Frame + DATA Frame"]
```

1. **二进制分帧（Binary Framing）**：
   - 将报文切分为固定结构的二进制 **帧（Frame）**（如 `HEADERS`、`DATA`、`SETTINGS`、`PING`、`RST_STREAM`、`GOAWAY`）。
   - 解析高效无歧义；请求行/状态行由**伪首部（Pseudo-Headers）**表达：`:method`、`:scheme`、`:authority`、`:path`、`:status`。
2. **多路复用（Multiplexing）**：
   - **同一域名只需 1 条 TCP 连接**，多个并发请求被分配不同的奇偶数 **Stream ID**，其帧可以在同一条 TCP 连接上**乱序交错收发**，接收端按 Stream ID 重新组装。彻底消除 **HTTP 应用层队头阻塞**！
3. **头部压缩（HPACK，RFC 7541）**：
   - 客户端与服务端共同维护 **静态表**（61 个高频首部如 `:method: GET`）+ **动态表**（记录本次连接发过的自定义头和 Cookie）+ **霍夫曼编码**。重复首部只需发 1–2 字节索引号，体积骤降 80%+。
4. **流控制与优先级（Flow Control & Stream Priority）**：
   - 支持单 Stream 级与整条连接级的窗口流控（`WINDOW_UPDATE`），防止一个大下载淹没其他小接口。
   - *注：HTTP/2 早期提出的 **Server Push（服务端推送）** 因缓存难以协同、实用性差，已在 Chrome 等主流浏览器中移除，现多用 `103 Early Hints` 替代。*

---

## 四、HTTP/2 的残留痛点与 HTTP/3（RFC 9114 + QUIC）

### 为什么有了 HTTP/2 还需要 HTTP/3？
HTTP/2 虽然消灭了应用层队头阻塞，但它依然运行在 **单条 TCP 连接** 上：
- **TCP 传输层队头阻塞（TCP HOL Blocking）**：TCP 保证字节流严格有序到达。一旦网络丢了 **1 个 TCP 数据包**，哪怕该包只属于 Stream 1，操作系统内核也必须**卡住整条连接**等待重传，导致同一连接上毫不相干的 Stream 3、Stream 5 全部干等！在弱网/高丢包移动网络下，HTTP/2 甚至可能不如开了 6 条 TCP 的 HTTP/1.1。
- **握手延迟叠加**：TCP 3 次握手（1-RTT） + TLS 1.3 握手（1-RTT） = 至少 **2-RTT**。
- **无法平滑切换网络**：TCP 连接由四元组 `(源IP, 源端口, 目标IP, 目标端口)` 标识。手机从 Wi-Fi 切换到 5G 时，IP 变化导致 TCP 连接直接断掉，所有进行中的请求必须重连。

### HTTP/3 + QUIC（RFC 9000）的四大革命性设计

HTTP/3 直接抛弃 TCP，将应用层承载于 **基于 UDP 实现的可靠传输协议 QUIC** 之上：

1. **彻底消除队头阻塞**：
   - QUIC 在用户态原生实现多条**彼此独立的逻辑流（Stream）**。Stream 1 丢包时，只暂停重传 Stream 1，Stream 3 和 Stream 5 的数据照常交付给上层 HTTP/3！
2. **内置 TLS 1.3，极速建连**：
   - QUIC 将传输层握手与加密握手合二为一：首次连接仅需 **1-RTT**（相比 TCP+TLS 1.3 省 1-RTT），复用连接支持 **0-RTT** 建连同时发 HTTP 请求。
   - 且 QUIC 不仅加密应用数据，连**大部分传输层控制帧（如包号、ACK）也一并加密**，避免中间路由盒子僵化（Middlebox Ossification）。
3. **无感连接迁移（Connection Migration）**：
   - QUIC 不再用 IP+Port 标识连接，而是引入独立的 **64 位 Connection ID**。用户从家里 Wi-Fi 走出门切到 5G 时，IP 变了但 Connection ID 不变，正在看的视频或上传的文件**不断线**！
4. **QPACK 头部压缩（RFC 9204）**：
   - 适配 UDP/QUIC 乱序到达特性的 HPACK 进化版，避免因头部动态表更新顺序依赖引入新的阻塞。

> [!info] 客户端如何发现网站支持 HTTP/3？
> 首次访问通常走 HTTPS (TCP/HTTP2)，服务端在响应头中返回 **`Alt-Svc: h3=":443"; ma=86400`**（或通过 DNS HTTPS RR 记录直接宣告），客户端后续请求便自动尝试通过 UDP 443 升级到 HTTP/3；若企业防火墙封禁 UDP 443，则自动平滑回退至 HTTP/2。

---

## 五、HTTP/1.1 vs HTTP/2 vs HTTP/3 全景对比

| 对比维度 | HTTP/1.1 | HTTP/2 | HTTP/3 |
| :--- | :--- | :--- | :--- |
| **核心标准** | RFC 9112 | RFC 9113 | RFC 9114 + RFC 9000 (QUIC) |
| **底层传输协议** | TCP | TCP | **UDP (QUIC)** |
| **报文形态** | 纯文本（易读、易歧义） | 二进制分帧 | 二进制分帧（QUIC 流映射） |
| **多路复用** | ❌ 无（依赖多 TCP 连接） | ✅ 单连接多流并发 | ✅ 单连接独立流并发 |
| **应用层队头阻塞** | ❌ 严重存在 | ✅ 已解决 | ✅ 已解决 |
| **传输层队头阻塞** | ❌ 存在 | ❌ 仍受 TCP 制约 | ✅ **彻底解决** |
| **头部压缩** | ❌ 无 | ✅ HPACK | ✅ QPACK |
| **加密要求** | 可选 | 事实强制 TLS 1.2+ | **协议强制内置 TLS 1.3** |
| **首次建连 RTT** | TCP(1) + TLS(1~2) = 2~3 RTT | TCP(1) + TLS(1~2) = 2~3 RTT | **1-RTT**（复连 0-RTT） |
| **Wi-Fi / 5G 切换** | 断连重连 | 断连重连 | ✅ Connection ID 无感迁移 |

---

## 知识关联与动手实验

- **站内底层安全笔记**：[[ssl-tls-overview|SSL/TLS协议详解]]（SSL/TLS 历史与加解密入门）
- **标准原文对照**：[[08-http-specs-and-rfc9110-guide#延伸核心 RFC 索引|08-HTTP规范体系与RFC9110导读]]（RFC 9113 / RFC 9114 / RFC 8446）
- **立即动手验证**：[[09-http-debugging-httpie-httpbin#实验七：HTTPS 证书校验与协议版本观测|09-HTTP调试与实验手册]]

---

**导航**：[[06-data-formats-json-form-multipart|← 上一篇：JSON、Form、Multipart]] | [[04-networking-and-security/api-research/01-http-fundamentals/00-moc|返回目录]] | [[08-http-specs-and-rfc9110-guide|下一篇：HTTP 规范体系与 RFC 9110 导读 →]]
