---
title: "00 - 自制操作系统与底层引导开发知识体系总览 (MOC)"
aliases:
  - "自制OS知识体系MOC"
  - "OS Build System MOC"
  - "操作系统引导与驱动MOC"
domain: systems-and-os
topic: os-build-system
order: 0
status: completed
tags:
  - systems-and-os/os-build-system
  - os/kernel
  - meta/moc
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-home-moc]]"
  - "[[03-systems-and-os/windows-internals/00-moc]]"
  - "[[01-cs-fundamentals/exam-408/00-moc]]"
---

# 00 - 自制操作系统与底层引导开发知识体系总览 (MOC)

> [!abstract] 模块定位
> `03-systems-and-os/os-build-system/` 系统记录**从零构建 x86 操作系统内核**的完整底层实践链路（共 **16 篇**文档 + 参考 PDF），覆盖开发环境、BIOS/MBR/GRUB/Multiboot 引导、实模式切保护模式（A20 / GDT）、内联汇编与 PIC/PIE，以及 VGA 显示、中断控制器、键盘/鼠标与 PCI 总线驱动实现。

返回总导航：[[00-home-moc|Home MOC]]

---

## 操作系统启动与驱动构建路径

```mermaid
flowchart TD
    S1["1. 环境与磁盘镜像<br/>dev-environment · mount · grub-cfg"]
    S2["2. 启动与引导协议<br/>boot-process · multiboot · a20-gate"]
    S3["3. 汇编与保护模式<br/>assembly-basics · gcc-inline-assembly · gdt · pic-and-pie"]
    S4["4. 文本输出与中断<br/>vga-printf · interrupts"]
    S5["5. 外设与总线驱动<br/>keyboard-driver · mouse-driver · pci"]

    S1 --> S2 --> S3 --> S4 --> S5
```

---

## 一、开发环境、引导流程与 GRUB 配置

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[dev-environment\|OS 开发环境搭建]] | 交叉编译工具链与仿真调试环境 |
| [[mount\|虚拟硬盘格式化与挂载]] | 磁盘镜像制作与挂载流程 |
| [[boot-process\|操作系统启动流程（BIOS → MBR → GRUB）]] | 加电自检到内核接管控制权全景 |
| [[multiboot\|Multiboot 规范与头部布局]] | Multiboot Header 魔数与内存信息传递 |
| [[grub-cfg\|GRUB 配置（grub.cfg）指南]] | 引导菜单与内核加载配置 |

---

## 二、x86 汇编、保护模式与地址无关代码

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[assembly-basics\|汇编基础]] · [[gcc-inline-assembly\|GCC 扩展内联汇编指南]] | AT&T/Intel 语法与 C 内嵌汇编约束 |
| [[a20-gate\|A20 Gate（A20 门）详解]] | 突破 1MB 地址回绕的历史与开启方式 |
| [[gdt\|GDT 全局描述符表（实模式与保护模式）]] | 段描述符结构与保护模式切换 |
| [[gdt-flags-reference\|GDT 标志位快速参考]] | Access Byte 与 Flags 位域速查表 |
| [[pic-and-pie\|PIC 与 PIE 简明指南]] | 位置无关代码与内核链接重定位 |

---

## 三、中断体系与基础硬件驱动

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[vga-printf\|VGA 文本模式 printf 实现（0xB8000）]] | 显存直写与内核早期日志输出 |
| [[interrupts\|中断机制（IDT / PIC / IRQ）]] | 中断描述符表与硬件中断响应 |
| [[keyboard-driver\|键盘驱动实现]] | PS/2 键盘扫描码读取与转译 |
| [[mouse-driver\|鼠标驱动实现]] | PS/2 鼠标数据包解析与指针更新 |
| [[pci\|PCI 总线枚举与配置]] | 配置空间端口读写与设备扫描 |

---

## 四、Dataview 动态索引

```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  status AS "状态",
  updated AS "更新日期"
FROM "03-systems-and-os/os-build-system"
WHERE file.name != "00-moc"
SORT file.name ASC
```

---

## 五、跨模块知识关联

- **Windows 内核与 NTFS 底层**：[[03-systems-and-os/windows-internals/00-moc|Windows底层知识体系MOC]]
- **408 操作系统与组成原理理论**：[[01-cs-fundamentals/exam-408/00-moc|408考研知识体系MOC]]
- **调用约定与编译器内建属性**：[[02-languages/cpp/00-moc|C++知识体系MOC]]
