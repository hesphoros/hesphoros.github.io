---
title: "获取字段名称"
aliases:
  - 获取字段名称
domain: languages
topic: cpp
status: seed
tags:
  - languages/cpp
created: 2026-09-25
updated: 2026-09-25
---

如果 **BOOST_PFR_USE_CPP26_REFLECTION == 1**，则使用 C++26 反射获取名称。否则

1. 在编译期
    
    - 在 `constexpr` 函数中获取类型为 `T` 的对象的成员引用
    - 将上一步中的引用作为模板参数传递给一个带有`template <auto member_ptr>` 的 `constexpr` 函数。该函数返回 `__PRETTY_FUNCTION__` 或其他特定于编译器的宏，用于打印完整的函数名以及模板参数。
    - 上一步返回的值包含成员名称（[godbolt 示例](https://godbolt.org/z/K4aWdcE9G)）。对该值进行一些特定于编译器的解析，并生成一个仅包含成员名称的 `std::string_view`。

```c
/// @file t4.cpp
/// Compile with: g++ -std=c++20  t4.cpp -o bin/t4
/// output: void print() [member_ptr = &s.the_member_name]

#include <iostream>

template <auto member_ptr>
void print() {
	// Print the name of the member pointer using __PRETTY_FUNCTION__
    std::cout << __PRETTY_FUNCTION__ << std::endl;
}

struct S {
    int the_member_name;
} s;

int main() {
    print<&s.the_member_name>();
}
```
1. 在运行期：返回包含成员名称的 `std::string_view`。
