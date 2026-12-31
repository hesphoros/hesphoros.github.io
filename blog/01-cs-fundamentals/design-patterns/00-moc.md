---
title: "00 - 设计模式知识体系总览 (MOC)"
aliases:
  - "设计模式知识体系MOC"
  - "Design Patterns MOC"
  - "GoF设计模式总览"
domain: cs-fundamentals
topic: design-patterns
order: 0
status: completed
tags:
  - cs-fundamentals/design-patterns
  - meta/moc
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-home-moc]]"
  - "[[05-architecture-and-plugins/clap-plugin-abi/00-moc]]"
  - "[[04-networking-and-security/muduo/00-moc]]"
---

# 00 - 设计模式知识体系总览 (MOC)

> [!abstract] 模块定位
> `01-cs-fundamentals/design-patterns/` 按 GoF 三大经典分类（**创建型 / 结构型 / 行为型**）梳理核心面向对象设计模式（现收录 **9 篇**），并与本库中 C++ / Muduo / CLAP 插件 ABI 等真实工程源码相互印证。

返回总导航：[[00-home-moc|Home MOC]]

---

## 设计模式分类图谱

```mermaid
flowchart TD
    DP["01-cs-fundamentals/design-patterns<br/>GoF 设计模式 (9 篇)"]

    CR["创建型 (Creational · 6 篇)<br/>Simple Factory · Factory Method · Abstract Factory<br/>Singleton · Builder · Prototype"]
    ST["结构型 (Structural · 2 篇)<br/>Adapter · Facade"]
    BH["行为型 (Behavioral · 1 篇)<br/>Observer"]

    DP --> CR & ST & BH
    CR -.工厂抽象实战.-> CLAP["05-architecture-and-plugins/clap-plugin-abi/00-moc"]
    BH -.多线程观察者实战.-> MUDUO["04-networking-and-security/muduo/00-moc"]
```

---

## 一、按分类模式索引

### 1. 创建型模式（Creational）
| 笔记文档 | 核心意图 | 典型工程案例 |
| :--- | :--- | :--- |
| [[simple-factory\|简单工厂模式（Simple Factory）]] | 封装对象创建分支逻辑 | 轻量配置/编解码器分发 |
| [[factory-method\|工厂方法模式（Factory Method）]] | 将实例化延迟到子类 | 扩展型插件与框架钩子 |
| [[abstract-factory\|抽象工厂模式（Abstract Factory）]] | 创建一整族相互关联的产品对象 | [[02-c-abi-and-microkernel-extensions\|CLAP Entry/Factory 多工厂体系]] |
| [[singleton\|单例模式（Singleton）]] | 保证全局唯一实例与线程安全初始化 | 日志器、全局配置中心 |
| [[builder\|建造者模式（Builder）]] | 分步构建复杂不可变对象 | HTTP 请求/响应构造器 |
| [[prototype\|原型模式（Prototype）]] | 通过克隆已有实例避免昂贵重建 | 预设模板复制、游戏对象原型 |

### 2. 结构型模式（Structural）
| 笔记文档 | 核心意图 | 典型工程案例 |
| :--- | :--- | :--- |
| [[adapter\|适配器模式（Adapter）]] | 将不兼容接口转换为期望接口 | `clap-wrapper` 桥接 CLAP → VST3/AU |
| [[facade\|外观模式（Facade）]] | 为复杂子系统提供统一简洁的高层入口 | SDK 门面封装、C++ Pimpl |

### 3. 行为型模式（Behavioral）
| 笔记文档 | 核心意图 | 典型工程案例 |
| :--- | :--- | :--- |
| [[observer\|观察者模式（Observer）]] | 一对多事件发布订阅解耦 | [[02-thread-safe-observer\|Muduo 线程安全的 Observer 与弱回调]] |

---

## 二、Dataview 动态索引

```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "模式名称",
  status AS "状态",
  updated AS "更新日期"
FROM "01-cs-fundamentals/design-patterns"
WHERE file.name != "00-moc"
SORT file.name ASC
```

---

## 三、跨模块知识关联

- **纯 C 工厂与微内核扩展架构**：[[05-architecture-and-plugins/clap-plugin-abi/00-moc|CLAP知识体系MOC]]
- **多线程下的 Observer 与对象生命周期**：[[04-networking-and-security/muduo/00-moc|Muduo学习笔记MOC]]
- **C++ Pimpl 与类型擦除封装**：[[02-languages/cpp/00-moc|C++知识体系MOC]]
