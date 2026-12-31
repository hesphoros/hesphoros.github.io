---
title: "AST(Abstract Syntax Tree)"
aliases:
  - "AST(Abstract Syntax Tree)"
domain: languages
topic: cpp
status: seed
tags:
  - languages/cpp
created: 2026-08-25
updated: 2026-08-29
---

AST 是抽象语法树（Abstract Syntax Tree）的缩写。

它是编程语言处理中的一种数据结构，用于表示源代码的抽象语法结构。AST 是源代码经过解析器（parser）处理后的结果，它捕捉了代码中的语法结构，但不包含所有细节，比如空白字符或注释。在 AST 中，每个节点代表源代码中的一个语法结构，

例如变量声明、函数调用、循环等。这些节点之间通过父子关系和兄弟关系连接，形成了一棵树状结构，这样的结构更容易被计算机程序理解和处理。如果你的电脑里面装了 clang 编译器，可以使用下面这个命令查看一个源文件的语法树

```bash
clang -Xclang -ast-dump -fsyntax-only <your.cpp>
```
