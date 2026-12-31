---
title: "第一站：Boost.PFR"
aliases:
  - 阅读顺序
domain: languages
topic: cpp
status: seed
tags:
  - languages/cpp
created: 2026-08-25
updated: 2026-08-25
---



> **Boost.PFR → Boost.MP11 → refl-cpp → C++26 Reflection → RTTR/Qt 做架构参考**

而且第一阶段甚至可以**只读 Boost.PFR**。

---

# 第一站：Boost.PFR

这是你现在最应该打开的代码。

不要先看完整项目，先盯住这几个东西：

```text
boost/pfr/
├── core.hpp
├── core17.hpp
├── detail/
│   ├── fields_count.hpp
│   ├── sequence_tuple.hpp
│   ├── tie_from_structure.hpp
│   ├── for_each_field.hpp
│   └── ...
└── ...
```

不同版本目录可能略有变化，但你重点寻找的就是：

```text
fields_count
tie_from_structure
sequence_tuple
for_each_field
get
```

---

# 第一目标：搞懂“它怎么知道一个 struct 有几个字段”

这是最值得你研究的地方。

例如：

```cpp
struct User
{
    int id;
    float score;
    std::string name;
};
```

PFR 要回答：

```cpp
field_count<User>()
```

为什么是：

```text
3
```

C++23 并没有：

```cpp
std::reflection::field_count<T>()
```

所以它必须“骗”编译器。

核心思路和：

```cpp
T{anything, anything, anything}
```

的 aggregate initialization 有关。

你读代码的时候一直追：

```text
field_count
    ↓
is_initializable
    ↓
aggregate initialization
    ↓
N 个参数
    ↓
确定字段数量
```

**这个过程建议你自己画一遍。**

---

# 第二目标：搞懂 `tie_from_structure`

这是第二个重点。

最终 PFR 要做到：

```cpp
User user;

auto tuple =
    boost::pfr::structure_to_tuple(user);
```

得到：

```text
tuple
 ├── user.id
 ├── user.score
 └── user.name
```

然后：

```cpp
std::get<0>(tuple)
```

实际上访问：

```cpp
user.id
```

所以你要搞清楚：

> **它到底是如何把一个 struct 拆成 structured bindings 的。**

这是你以后自己实现：

```cpp
meta::fields<T>()
```

的基础。

---

# 第三目标：理解 `for_each_field`

当你已经知道：

```text
User
 ↓
field_count = 3
 ↓
field tuple
```

再看：

```cpp
boost::pfr::for_each_field(
    user,
    [](auto& field)
    {
        ...
    }
);
```

它实际上就是：

```text
User
 ↓
field tuple
 ↓
tuple iteration
 ↓
compile-time index
 ↓
lambda
```

这部分应该比较容易。

---

# 然后才看 Boost.MP11

PFR 看懂之后，再进入：

> **“如何组织这些 Meta Information？”**

这就是 MP11。

重点不是读 MP11 所有代码。

你只需要理解：

```cpp
mp_list
mp_transform
mp_for_each
mp_at_c
mp_size
mp_contains
mp_filter
```

例如最终你可能设计：

```cpp
using Members = hes::meta::members<User>;
```

得到：

```cpp
mp_list<
    Member<0, int>,
    Member<1, float>,
    Member<2, std::string>
>
```

然后：

```cpp
mp_for_each<Members>([](auto member)
{
});
```

这就是你的：

```text
Compile-time Meta Graph
```

---

# 第三站：refl-cpp

这时候再读 refl-cpp，你会突然容易很多。

因为你已经知道：

```text
字段怎么发现
       ↓
字段怎么变成 compile-time entity
       ↓
tuple / type list 怎么遍历
```

这时候看 refl-cpp：

```text
reflect<T>()
    ↓
member
    ↓
property
    ↓
method
    ↓
enum
    ↓
metadata
```

重点研究：

### 1. Reflection API

```cpp
refl::reflect<T>()
```

### 2. Member

```cpp
refl::member_pointer
```

### 3. Compile-time iteration

```cpp
refl::util::for_each
```

### 4. Metadata

```cpp
refl::attr
```

### 5. Type information

```cpp
refl::type
```

你会发现它其实已经很接近：

```text
HesMeta
```

---

# 然后才轮到 RTTR

这时候再看 RTTR，你的目的已经不是：

> “RTTR 怎么实现？”

而是：

> **“一个完整 Reflection Framework 应该提供什么 API？”**

重点看：

```text
rttr::type
rttr::property
rttr::method
rttr::enumeration
rttr::variant
rttr::instance
rttr::registration
```

你可以把它整理成：

```text
Type
├── Properties
├── Methods
├── Constructors
├── Enums
├── Metadata
└── Base Classes
```

然后问自己：

> 哪些东西应该留在 compile-time？

例如：

```text
TypeInfo<T>                 constexpr
PropertyInfo<T, I>          constexpr
FieldType<T, I>             constexpr
FieldName<T, I>             constexpr
Getter<T, I>                constexpr
Setter<T, I>                constexpr
```

而不是 RTTR 那种：

```text
Type
 ↓
Runtime Registry
 ↓
Runtime lookup
```

---

# Qt MetaObject 放最后

你本身就在做 HesWidgets，所以 Qt 很值得看。

但现在不要研究：

```text
moc 是怎么生成 cpp 的
```

而是研究：

```text
QMetaObject
QMetaProperty
QMetaMethod
QMetaEnum
```

重点理解：

> **Qt 是怎么把“类型 → 属性 → 方法 → 信号”组织起来的。**

你会发现：

```text
RTTR
Qt
Unreal
```

虽然实现完全不同，但是：

```text
Type
Property
Method
Enum
Metadata
Inheritance
```

这些概念高度一致。

这就是你自己的 Meta Model 应该吸收的东西。

---

# 你现在甚至可以暂时不看 C++26 Reflection

这个我反而建议你：

**先不要读。**

原因是你现在最缺的不是：

```text
C++26 Reflection API
```

而是：

> **理解“Reflection 系统究竟是什么”。**

先自己尝试解决：

```text
struct
 ↓
fields
 ↓
field type
 ↓
field value
 ↓
field name
 ↓
compile-time metadata
```

等你做到这里以后，再去看 C++26 Reflection，你会非常容易理解它为什么这么设计。

---

# 我建议你今天就做这个实验

不要一开始就写完整库。

先创建：

```text
HesMeta/
├── include/
│   └── hes/
│       └── meta/
│           ├── type.hpp
│           ├── field.hpp
│           └── reflect.hpp
│
└── tests/
    └── reflection_test.cpp
```

然后只挑战一个问题：

```cpp
struct Person
{
    int age;
    float height;
};
```

最终希望做到：

```cpp
constexpr auto meta =
    hes::meta::reflect<Person>();
```

然后：

```cpp
static_assert(meta.field_count() == 2);
```

然后：

```cpp
constexpr auto field0 =
    meta.field<0>();

static_assert(
    field0.type() == hes::meta::type<int>()
);
```

最后：

```cpp
Person p{18, 180.0f};

field0.set(p, 20);

assert(p.age == 20);
```

**只做到这里就够了。**

不要马上做：

```text
Method
Enum
Attribute
Variant
Serialization
RPC
Qt
```

---

## 你的第一阶段路线

```text
                 现在
                   │
                   ▼
             Boost.PFR
                   │
          ┌────────┴────────┐
          ▼                 ▼
    field_count       tie/tuple
          │                 │
          └────────┬────────┘
                   ▼
             field iteration
                   │
                   ▼
              Boost.MP11
                   │
                   ▼
            Compile-time Meta
                   │
                   ▼
              refl-cpp
                   │
                   ▼
          完整 Reflection Model
                   │
                   ▼
              你自己的 HesMeta
                   │
                   ▼
           C++26 Reflection
             Backend 接入
```

**所以你现在第一件事就是去读 Boost.PFR 的 `fields_count` 和 `tie_from_structure` 相关实现。**

如果你愿意，我下一步可以直接带你**从 Boost.PFR 源码开始，一层一层追 `field_count<T>()` 到底是怎么实现的**，这会是理解 C++ 编译期反射最有价值的一次源码阅读。
