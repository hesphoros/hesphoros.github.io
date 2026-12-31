---
title: "NTFS 重解析点"
aliases:
  - NTFS重解析点
domain: systems-and-os
topic: windows-internals
status: seed
tags:
  - systems-and-os/windows-internals
created: 2026-01-02
updated: 2026-01-02
---

# NTFS 重解析点

**NTFS重解析点**（英语：**NTFS reparse point**），是NTFS文件系统中的一种对象类型。它自Windows 2000起的NTFS v3.0版本以上开始受支持。

重解析点提供一种扩展NTFS文件系统的方法。一个重解析点包含一个重解析标签和数据，文件系统过滤器（file system filter）可以按标签解读它。微软提供了几个默认标签，包括**NTFS符号链接**、**NTFS目录交接点**和**NTFS卷挂载点**。另外，在Windows 2000的分层存储系统中，重解析点被用作已移动文件的占位符。此外，它也可以被用作硬链接，并且不仅限于指向同分卷中的文件，还可以指向任何本地分卷中的目录。

# 链接

## 软链接

链接到文件名（文件路径）

## 硬链接

链接到一个文件（[MFT](https://zh.wikipedia.org/wiki/NTFS#主文件表（MFT）)记录）。只要存在至少一个指向它的链接，数据会保持可用。
