---
title: "替代方案"
aliases:
  - 7. 实现线程安全的对象回调和析构
domain: networking-and-security
topic: muduo
status: seed
tags:
  - networking-and-security/muduo
created: 2025-12-09
updated: 2025-12-09
---

# 替代方案

1. 使用全局的`facade`来代理Foo类型对象访问,所有的Foo对象都通过这个facade来做,也就是把指针替换为`objId/handle`,每次要调用对象的成员函数都先`check-out`,用完之后再`check-in`. 这样理论上可以避免`race condition`

​	example见代码: [Facade](blog\About muduo\线程安全的对象声明周期管理\ch1\Facade.cpp)

2. "只创建不销毁"
3. 智能指针



# 小结

- 原址指针暴露给多个线程往往会造成`race condition`或额外的负担
- 统一使用`shared_ptr/unique_ptr`来管理对象的生命周期,在多线程及其重要
- `shared_ptr`是值语义,当心意外延长对象的生命周期,比如`std::bind lamada` 以及容器都可能拷贝`shared_ptr`
- `weak_ptr` 是`shared_ptr`的好搭档,可以用作弱回调 对象池
