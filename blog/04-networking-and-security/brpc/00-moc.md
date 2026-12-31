---
title: "00 - bRPC 与高性能 C++ Socket 知识体系总览 (MOC)"
aliases:
  - "bRPC与Socket知识体系MOC"
  - "bRPC MOC"
  - "RPC与C++网络编程MOC"
domain: networking-and-security
topic: brpc
order: 0
status: completed
tags:
  - networking-and-security/brpc
  - network/rpc
  - meta/moc
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-home-moc]]"
  - "[[04-networking-and-security/muduo/00-moc]]"
  - "[[04-networking-and-security/api-research/00-moc]]"
  - "[[02-languages/cpp/00-moc]]"
---

# 00 - bRPC 与高性能 C++ Socket 知识体系总览 (MOC)

> [!abstract] 模块定位
> `04-networking-and-security/brpc/` 串联 **RPC 分布式调用原理、工业级 C++ RPC 框架 Apache bRPC 的构建与源码研读路线，以及从 POSIX `socket()` 到 TCP 内核协议栈与 `brpc::Socket` 的深度底层剖析**（共 **7 篇**）。

返回总导航：[[00-home-moc|Home MOC]]

---

## 知识演进图谱

```mermaid
flowchart TD
    R1["01-rpc-fundamentals<br/>RPC 核心概念与调用模型"] --> R2["02-better-rpc-brpc-intro<br/>Apache bRPC 设计理念与架构"]
    R2 --> R3["03-build-brpc<br/>源码编译与环境搭建"]
    R3 --> R4["04-brpc-guide / 05-brpc-guide-part2<br/>bRPC 源码研究路线"]

    S1["socket/cpp-socket-tcp-kernel-deep-dive<br/>POSIX socket() 与 TCP 内核高性能网络模型"] --> S2["socket/from-socket-to-brpc-socket<br/>从 socket() 到 brpc::Socket 源码剖析"]
    R4 --> S2
```

---

## 一、RPC 与 Apache bRPC 源码研读

| 序号 | 笔记文档 | 核心主题 |
| :---: | :--- | :--- |
| 01 | [[01-rpc-fundamentals\|01 - Remote Procedure Call 基础]] | RPC 通信模型、序列化与服务调用原理 |
| 02 | [[02-better-rpc-brpc-intro\|02 - Better RPC 与 bRPC 简介]] | bRPC 多协议支持、bthread 协程与并发设计 |
| 03 | [[03-build-brpc\|03 - 构建与编译 bRPC]] | 依赖安装、CMake 编译与示例运行 |
| 04 | [[04-brpc-guide\|04 - bRPC 源码研究路线（上）]] | 模块分层与核心入口切入点 |
| 05 | [[05-brpc-guide-part2\|05 - bRPC 源码研究路线（下）]] | 进阶阅读路线与关键子系统拆解 |

---

## 二、底层 Socket 与 TCP 内核网络模型专题

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[cpp-socket-tcp-kernel-deep-dive\|C++ Socket 深度剖析：从 `socket()` 到 TCP 内核与高性能网络模型]] | `epoll`、TCP 收发缓冲区、零拷贝与高并发事件循环 |
| [[from-socket-to-brpc-socket\|从 `socket()` 到 `brpc::Socket` 源码剖析]] | bRPC 无锁 Socket 引用计数、读写合并与连接池实现 |

---

## 三、Dataview 动态索引

```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  status AS "状态",
  updated AS "更新日期"
FROM "04-networking-and-security/brpc"
WHERE file.name != "00-moc"
SORT file.path ASC
```

---

## 四、跨模块知识关联

- **另一套经典 C++ 网络库精读**：[[04-networking-and-security/muduo/00-moc|Muduo学习笔记MOC]]
- **HTTP 与 API 协议底层**：[[04-networking-and-security/api-research/00-moc|HesAPIResearch总览MOC]]
- **C++ 原子操作与无锁编程底座**：[[02-languages/cpp/00-moc|C++知识体系MOC]]
