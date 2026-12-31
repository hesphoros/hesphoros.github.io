---
title: "00 - C++ 知识体系总览 (MOC)"
aliases:
  - "C++知识体系MOC"
  - "CPP MOC"
  - "C++学习总览"
domain: languages
topic: cpp
order: 0
status: completed
tags:
  - languages/cpp
  - meta/moc
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-home-moc]]"
  - "[[01-cs-fundamentals/character-encoding/00-moc]]"
  - "[[01-cs-fundamentals/binary-diff/00-moc]]"
  - "[[04-networking-and-security/muduo/00-moc]]"
  - "[[05-architecture-and-plugins/clap-plugin-abi/00-moc]]"
---

# 00 - C++ 知识体系总览 (MOC)

> [!abstract] 模块定位
> `02-languages/cpp/` 是本知识库体量最大的核心语言专题（现收录 **74 篇**系统沉淀），全面覆盖 **现代 C++ 语言特性、模板元编程与 `type_traits`、编译期/运行期反射（Boost.PFR / RTTR / Glaze / C++26）、内存分配器、无锁原子与内存序、ABI 调用约定与 Windows Lazy Importer 底层机制**。

返回总导航：[[00-home-moc|Home MOC]]

---

## 知识板块图谱

```mermaid
flowchart TD
    CPP["02-languages/cpp<br/>C++ 核心知识体系 (74 篇)"]

    C1["一、现代 C++ 核心语法与语义<br/>值类别 · RAII · Pimpl · ADL · 类型擦除"]
    C2["二、模板、类型萃取与元编程<br/>SFINAE · Detection Idiom · type_traits · 结构化绑定"]
    C3["三、C++ 反射全景专题<br/>Boost.PFR / Loophole · Glaze · RTTR · C++26"]
    C4["四、内存分配器与性能优化<br/>Arena / Recycling Allocator · 分支预测 · __builtin_"]
    C5["五、并发、原子操作与内存序<br/>std::atomic · Memory Order · ABA · lock_guard"]
    C6["六、ABI、编译器与底层机制<br/>Calling Convention · MSVC CRT · GCC Attributes · Lazy Importer"]

    CPP --> C1 & C2 & C3 & C4 & C5 & C6
    C2 --> C3
    C5 -.实战落地.-> MUDUO["04-networking-and-security/muduo/00-moc"]
    C6 -.插件ABI实战.-> CLAP["05-architecture-and-plugins/clap-plugin-abi/00-moc"]
```

---

## 一、现代 C++ 核心语法、关键字与惯用法

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[value-categories-lvalue-rvalue-xvalue\|值类别（lvalue / rvalue / xvalue）]] | 表达式值类别与移动语义底座 |
| [[raii\|RAII 资源获取即初始化]] | C++ 确定性资源管理基石 |
| [[pimpl-idiom\|Pimpl 惯用法]] | 二进制兼容与编译防火墙封装技术 |
| [[type-erasure\|类型擦除（Type Erasure）]] | `std::function` / `std::any` 背后的动态多态抽象 |
| [[type-decay\|类型退化（Type Decay）]] | 数组/函数向指针退化及 `std::decay` 机制 |
| [[adl\|ADL 实参依赖查找]] · [[friend-injection\|Friend Injection]] | 命名空间查找规则与友元注入机制 |
| [[constexpr-keyword\|constexpr / consteval]] · [[decltype-keyword\|decltype]] · [[declval-keyword\|std::declval]] | 编译期求值与未求值上下文类型推导 |
| [[final-keyword\|final]] · [[mutable-keyword\|mutable]] · [[trailing-return-type-cpp11\|尾随返回类型]] | 常用关键字与 C++11 语法特性 |
| [[ellipsis-variadic-parameters\|省略号变长参数（ellipsis）]] · [[basic-string\|std::basic_string]] · [[tuple\|std::tuple]] | 变参机制与标准库核心容器剖析 |
| [[cpp-glossary\|C++ 核心术语词汇表]] | 规范英文术语速查 |

---

## 二、模板、类型萃取与元编程（TMP）

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[learning-roadmap\|模板元编程学习路线]] | TMP 体系化进阶路线（附 `assets/` 经典教材参考） |
| [[template-specialization\|模板特化]] · [[template-parameter-pack\|模板参数包]] | 全特化/偏特化与变参模板展开 |
| [[sfinae\|SFINAE 替换失败并非错误]] · [[detection-idiom\|Detection Idiom]] | 编译期约束与接口存在性探测 |
| [[type-traits\|C++ type_traits 知识点体系]] | 标准库类型萃取分类与实现原理 |
| [[structured-binding\|结构化绑定（Structured Binding）]] | C++17 结构化绑定原理与聚合体解包 |

---

## 三、C++ 反射专题（编译期 / 无注册聚合 / 运行期 / C++26）

### 1. 基础总览与方法论
- 入口导览：[[reading-order\|反射阅读顺序]] · [[about-reflection\|关于反射]] · [[purpose-of-reflection\|反射的作用]] · [[compile-time-reflection\|编译期反射]] · [[reflection-deep-tutorial\|反射精读教程]]
- 底座概念：[[aggregate-types\|Aggregate 聚合体]] · [[ast-abstract-syntax-tree\|AST 抽象语法树]] · [[references\|反射参考资料]]
- 自研设计：[[design\|HesMetaSystem 元系统设计]]

### 2. Boost.PFR 与 C++14 Loophole 深度剖析
- 总览与限制：[[pfr-overview\|Boost.PFR 总览]] · [[pfr-limitations\|PFR 限制]] · [[l1-notes\|PFR L1 核心解析]] · [[02-languages/cpp/reflection/boost-pfr/to-learn\|Boost.PFR 待学清单]]
- 技术细节：[[field-count-detection\|Field Count Detection 思想]] · [[field-reflection-and-count\|字段反射与字段计数]] · [[get-field-names\|获取字段名称]] · [[offset-based-getter\|offset_based_getter]]
- Loophole 机制：[[cwg-2118-loophole\|CWG 2118 Loophole]] · [[boost-pfr-use-loophole\|BOOST_PFR_USE_LOOPHOLE]] · [[cpp14-aggregate-reflection-details\|C++14 无注册聚合反射细节]] · [[manual-type-registering\|Manual Type Registering 讨论]]

### 3. 主流反射库对比与 C++26 标准前瞻
- 现代库调研：[[mp11\|Boost.MP11]] · [[glaze\|Glaze]] · [[iguana\|iguana]] · [[magic-enum-reflection\|magic_enum 原理]] · [[refl-cpp\|refl-cpp]] · [[reflect-cpp\|Reflect-CPP]]（[[02-languages/cpp/reflection/reflect-cpp/to-learn\|待学]]） · [[rttr\|RTTR 运行时反射]]（[[02-languages/cpp/reflection/rttr/to-learn\|待学]]）
- 标准演进：[[cpp26-reflection\|C++26 静态反射]] · [[variadic-structured-binding\|变参结构化绑定]]

---

## 四、内存分配器、无锁并发与性能优化

| 领域 | 笔记文档 |
| :--- | :--- |
| **自定义分配器** | [[arena-allocator\|ArenaAllocator]] · [[arena-allocator-source-study\|ArenaAllocator 源码学习]] · [[recycling-allocator\|RecyclingAllocator 设计哲学]] |
| **原子操作与并发** | [[atomic-overview\|std::atomic 详解]] · [[memory-order\|C++ 内存序（Memory Order）]] · [[aba-problem\|ABA 问题]] · [[lock-guard\|std::lock_guard]] |
| **微架构与编译优化** | [[branch-prediction\|分支预测优化]] · [[code-layout\|代码布局（Code Layout）]] · [[compiler-builtins\|编译器 __builtin_ 内建函数]] |

---

## 五、ABI、编译器特性与 Windows Lazy Importer 底层

| 领域 | 笔记文档 |
| :--- | :--- |
| **ABI 与工具链** | [[calling-convention\|Calling Convention 调用约定]] · [[msvc-crt-linkage\|MSVC CRT 链接（/MD /MDd /MT）]] · [[gcc-attributes\|GCC / Clang __attribute__]] |
| **Lazy Importer 底层剖析** | [[lazy-importer-overview\|Lazy Importer 总览]] · [[core-principle\|核心原理]] · [[import-address-table\|导入地址表（IAT）]] · [[peb\|Windows PEB]] · [[teb\|Windows TEB]] |

---

## 六、Dataview 演进进度看板（`seed` → `completed`）

```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  status AS "状态",
  updated AS "更新日期"
FROM "02-languages/cpp"
WHERE file.name != "00-moc"
SORT status ASC, file.path ASC
LIMIT 30
```

---

## 七、跨模块知识关联

- **字符编码与 C++ 字面量 / `iconv` 实战**：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]]
- **C++23 二进制差分引擎实战**：[[01-cs-fundamentals/binary-diff/00-moc|二进制差分更新知识体系MOC]]
- **C++ 多线程网络库精读**：[[04-networking-and-security/muduo/00-moc|Muduo学习笔记MOC]] | [[04-networking-and-security/brpc/00-moc|bRPC与Socket知识体系MOC]]
- **纯 C99 稳定插件 ABI 设计**：[[05-architecture-and-plugins/clap-plugin-abi/00-moc|CLAP知识体系MOC]]
