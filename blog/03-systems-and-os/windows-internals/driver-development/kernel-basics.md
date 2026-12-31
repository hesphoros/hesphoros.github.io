---
title: "Kernel"
aliases:
  - Kernel
domain: systems-and-os
topic: windows-internals
status: seed
tags:
  - systems-and-os/windows-internals
created: 2026-09-08
updated: 2026-09-08
---

https://github.com/wesmar/KernelResearchKit/releases/tag/bypass-code-integrity

msinfo32


```
sc.exe create WindowsDriver type= kernel start= demand binPath= "D:\Download\QQDownload\HWIDSpoofer\Release\WindowsDriver.sys"

sc.exe start WindowsDriver

sc.exe query WindowsDriver

sc.exe stop WindowsDriver
sc.exe delete WindowsDriver
```


```
bcdedit /enum {current}
```
