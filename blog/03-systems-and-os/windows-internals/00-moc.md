---
title: "00 - Windows 底层、NTFS 与驱动开发知识体系总览 (MOC)"
aliases:
  - "Windows底层知识体系MOC"
  - "Windows Internals MOC"
  - "NTFS与Windows驱动MOC"
domain: systems-and-os
topic: windows-internals
order: 0
status: completed
tags:
  - systems-and-os/windows-internals
  - os/windows
  - meta/moc
created: 2026-12-31
updated: 2026-12-31
related:
  - "[[00-home-moc]]"
  - "[[03-systems-and-os/os-build-system/00-moc]]"
  - "[[02-languages/cpp/00-moc]]"
---

# 00 - Windows 底层、NTFS 与驱动开发知识体系总览 (MOC)

> [!abstract] 模块定位
> `03-systems-and-os/windows-internals/` 聚焦 **Windows 操作系统内核机制、NTFS 文件系统与主文件表（MFT）磁盘布局、Windows 内核驱动签名与开发，以及 Windows Server 2003 (srv03rtm) 源码编译与 IOCP I/O 模型研究**（共收录 **22 篇**专题笔记与 MFT Canvas 架构图）。

返回总导航：[[00-home-moc|Home MOC]]

---

## 知识演进图谱

```mermaid
flowchart TD
    WIN["03-systems-and-os/windows-internals<br/>Windows 底层知识体系 (22 篇)"]

    N["一、NTFS 文件系统与 MFT 深度解析 (17 篇)<br/>VBR/BPB · MFT记录头 · 重解析点 · Win32 底层 I/O"]
    D["二、Windows 内核驱动与签名机制 (3 篇)<br/>Kernel 基础 · Test Signing · 证书签名"]
    S["三、srv03rtm 源码与 IOCP 研究 (2 篇)<br/>Win11 编译 srv03rtm · Windows I/O 与 IOCP"]

    WIN --> N & D & S
    N -.相关链接机制.-> L["ntfs-links-hard-symbolic-junction"]
    S -.PEB/TEB/IAT 联动.-> C["02-languages/cpp/00-moc"]
```

---

## 一、NTFS 文件系统与 Win32 底层磁盘 I/O

| 分类 | 笔记文档 |
| :--- | :--- |
| **总览与基础概念** | [[ntfs-overview\|NTFS 总览]] · [[ntfs-terminology\|NTFS 相关系统术语（簇/扇区）]] · [[ntfs-links-hard-symbolic-junction\|NTFS 链接（硬链接/符号链接/联接点）]] |
| **卷布局与引导结构** | [[ntfs-layout\|NTFS 磁盘布局与 VBR]] · [[bpb\|BPB（BIOS 参数块）]] · [[ntldr\|NTLDR 引导相关]] · [[ntfs-structure\|NTFS 内部结构]] |
| **MFT 主文件表剖析** | [[master-file-table\|Master File Table（MFT）]] · [[mft-mindmap\|MFT 思维导图]] · [[file-record-segment-header\|FILE_RECORD_SEGMENT_HEADER]] · [[multi-sector-header-fixup\|多扇区头部修复（Fixup）]] |
| **文件数据与属性机制** | [[file-system-data\|File System Data]] · [[locate\|NTFS 文件定位机制]] · [[ntfs-reparse-points\|NTFS 重解析点（Reparse Points）]] |
| **Win32 卷读取 API** | [[create-file\|CreateFileW]] · [[device-io-control\|DeviceIoControl]] · [[create-event-w\|CreateEventW]] |

---

## 二、Windows 内核驱动开发与签名体系

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[kernel-basics\|Windows 内核驱动基础]] | 驱动模型与内核态运行基础 |
| [[test-signing\|测试签名（Test Signing）]] | 测试证书生成、信任导入与开启测试模式 |
| [[driver-signing\|驱动签名流程与工具]] | 签名命令与证书工具配置 |

---

## 三、Windows 内核源码（srv03rtm）与异步 I/O（IOCP）

| 笔记文档 | 核心主题 |
| :--- | :--- |
| [[compile-srv03rtm-on-win11\|在 Windows 11 上编译 srv03rtm]] | 构建环境搭建、排错与完整编译记录 |
| [[windows-iocp-study\|Windows I/O 系统组件与 IOCP 研究]] | I/O 管理器、IRP 与完成端口底层架构 |

---

## 四、Dataview 动态索引

```dataview
TABLE WITHOUT ID
  link(file.link, title) AS "文档标题",
  status AS "状态",
  updated AS "更新日期"
FROM "03-systems-and-os/windows-internals"
WHERE file.name != "00-moc"
SORT file.path ASC
```

---

## 五、跨模块知识关联

- **自制操作系统底层与引导**：[[03-systems-and-os/os-build-system/00-moc|自制 OS 与系统引导 MOC]]
- **Windows PEB / TEB / IAT 与调用约定**：[[02-languages/cpp/00-moc|C++ 知识体系 MOC]]
- **Windows vs Linux 网络 I/O 模型对比**：[[windows-linux-io-models|Windows 与 Linux IO 模型]]
