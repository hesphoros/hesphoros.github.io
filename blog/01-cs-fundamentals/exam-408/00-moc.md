---
title: "00 - 计算机 408 考研知识体系总览 (MOC)"
aliases:
  - "408考研知识体系MOC"
  - "Exam 408 MOC"
  - "408四科复习总览"
domain: cs-fundamentals
topic: exam-408
order: 0
status: completed
tags:
  - cs-fundamentals/exam-408
  - meta/moc
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-home-moc]]"
  - "[[03-systems-and-os/os-build-system/00-moc]]"
  - "[[04-networking-and-security/api-research/00-moc]]"
---

# 00 - 计算机 408 考研知识体系总览 (MOC)

> [!abstract] 模块定位
> `01-cs-fundamentals/exam-408/` 按 **数据结构、计算机组成原理、操作系统、计算机网络** 四大核心科目 × **知识精讲 / 基础题型 / 强化题型** 三阶段矩阵组织（共 **12 篇**系统笔记与配套图解 `assets/`），是夯实计算机学科底座的核心复习库。

返回总导航：[[00-home-moc|Home MOC]]

---

## 408 四科 × 三阶段复习矩阵

```mermaid
flowchart LR
    S1["第一轮：核心知识体系<br/>01 数据结构 · 02 计组<br/>03 操作系统 · 04 计算机网络"]
    S2["第二轮：基础题型巩固<br/>05 数据结构基础 · 06 计组基础<br/>07 操作系统基础 · 08 计网基础"]
    S3["第三轮：强化综合拔高<br/>09 数据结构强化 · 10 计组强化<br/>11 操作系统强化 · 12 计网强化"]

    S1 --> S2 --> S3
```

---

## 一、四科三阶段笔记索引表

| 科目 | 知识体系精讲 | 基础题型突破 | 强化综合拔高 |
| :--- | :--- | :--- | :--- |
| **数据结构（DS）** | [[01-data-structures\|01 - 数据结构]] | [[05-data-structures-basics\|05 - 数据结构基础题型]] | [[09-data-structures-intensive\|09 - 数据结构强化题型]] |
| **计算机组成原理（CO）** | [[02-computer-organization\|02 - 计算机组成原理]] | [[06-computer-organization-basics\|06 - 计组基础题型]] | [[10-computer-organization-intensive\|10 - 计组强化题型]] |
| **操作系统（OS）** | [[03-operating-systems\|03 - 操作系统]] | [[07-operating-systems-basics\|07 - 操作系统基础题型]] | [[11-operating-systems-intensive\|11 - 操作系统强化题型]] |
| **计算机网络（CN）** | [[04-computer-networks\|04 - 计算机网络]] | [[08-computer-networks-basics\|08 - 计网基础题型]] | [[12-computer-networks-intensive\|12 - 计网强化题型]] |

---

## 二、Dataview 动态索引

```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  status AS "状态",
  updated AS "更新日期"
FROM "01-cs-fundamentals/exam-408"
WHERE file.name != "00-moc"
SORT file.name ASC
```

---

## 三、跨模块工程实践联动

- **数据结构与编码实战**：[[01-cs-fundamentals/character-encoding/00-moc|字符编码知识体系MOC]] | [[01-cs-fundamentals/binary-diff/00-moc|二进制差分更新知识体系MOC]]
- **操作系统底层内核实践**：[[03-systems-and-os/os-build-system/00-moc|自制OS知识体系MOC]] | [[03-systems-and-os/windows-internals/00-moc|Windows底层知识体系MOC]]
- **计算机网络与 HTTP/Socket 实践**：[[04-networking-and-security/api-research/01-http-fundamentals/00-moc|HTTP基础学习路线MOC]] | [[04-networking-and-security/brpc/00-moc|bRPC与Socket知识体系MOC]]
