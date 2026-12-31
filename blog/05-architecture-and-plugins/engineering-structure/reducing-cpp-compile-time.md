---
title: "如何减少项目的编译时间"
aliases:
  - 如何减少项目的编译时间
domain: architecture-and-plugins
topic: engineering-structure
status: seed
tags:
  - architecture-and-plugins/engineering-structure
created: 2025-07-22
updated: 2025-07-22
---

### 1. 头文件优化

- **减少头文件包含**：只包含必要的头文件，避免在头文件中包含不需要的内容。
- **使用前向声明**：能用前向声明解决的，不要包含完整头文件。
- **采用PIMPL（Pointer to Implementation）模式**：减少头文件依赖变化导致的重复编译。
	- PIMPL 见 [[pimpl-idiom|C++ Pimpl惯用法]]

### 2. 源文件结构调整

- **避免头文件中定义实现**：将实现放到cpp文件，头文件只写声明。
- **减少头文件之间的相互依赖**。
- **把模板代码放到单独的文件**，只在必要地方include。

### 3. 使用预编译头文件（PCH, Precompiled Headers）

- 将不经常改动的大型头文件（如 STL、第三方库）放进预编译头文件，提升编译效率。

### 4. 启用并行编译

- 利用多核CPU，设置编译参数如 `-jN`（如 `make -j8`），或在IDE中启用并行构建。

### 5. 利用增量编译

- 使用构建系统（如CMake、Ninja、MSBuild等）只编译有变动的源文件。

### 6. 合理拆分模块

- 项目较大时，模块化拆分，把不常变的部分单独编译成库。

### 7. 编译器优化参数

- 只在最终发布时使用高优化（如 `-O2`, `-O3`），开发调试时可用 `-O0` 或 `-Og`。
- 关闭不必要的警告和分析工具。

### 8. 使用更快的编译器或工具链

- 如Clang通常比GCC编译快，MSVC的最新版本也有改进。
- 可尝试分布式编译工具（如ccache、distcc、icecc、IncrediBuild等）。

### 9. 避免使用重度宏

- 宏和模板会增加编译器负担，能用inline函数或constexpr替代时尽量替代。

### 10. 代码生成工具

- 自动生成大量代码时，尽量合并到较少的源文件，减少头文件扩散。
