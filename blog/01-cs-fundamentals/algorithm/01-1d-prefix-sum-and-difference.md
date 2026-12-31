---
title: "前缀和定义"
aliases:
  - 1- One-dimensional prefix sum and difference
domain: cs-fundamentals
topic: algorithm
status: seed
tags:
  - cs-fundamentals/algorithm
created: 2025-05-13
updated: 2025-07-22
---

# 前缀和定义

对于一个长度为n的数组a，定义：
$$
\text{prefix}_i = \sum_{j=1}^{i} a_j
$$
递推关系为：

$$
\text{prefix}_i = \text{prefix}_{i-1} + a_i
$$


**异或**也满足前缀和性质，即我们可以定义前缀异或prexor为：

设异或前缀和为：
$$
\text{prexor}_i = \bigoplus_{j=1}^{i} a_j
$$

递推关系为：

$$
\text{prexor}_i = \text{prexor}_{i-1} \oplus a_i
$$
📌 **区间和计算公式（闭区间 [l, r]）**

如果已经有前缀和数组 \( s \)，则数组区间 \([l, r]\) 的和为：

- 当 \( l > 0 \) 时：
  
  $$
  \text{sum}_{l,r} = s[r] - s[l-1]
  $$

- 当 \( l = 0 \) 时：

  $$
  \text{sum}_{0,r} = s[r]
  $$



example:

![image-20250513161303420](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20250513161303420.png)





# 差分数组

## 差分数组的定义

设原数组为 
$$
( a = [a_1, a_2, \dots, a_n] \
$$
则其差分数组 \( d \) 定义为：
$$
d_1 = a_1 \\
d_i = a_i - a_{i-1} \quad (2 \leq i \leq n)
$$

即：

$$
d_i = a_i - a_{i-1}
$$

---

### ✅ 差分数组的两个性质

1. **原数组还原公式（通过差分前缀和恢复原数组）**：

   $$
   a_i = \sum_{j=1}^{i} d_j = a_1 + \sum_{j=2}^{i} d_j
   $$

   或递推形式：

   $$
   a_i = a_{i-1} + d_i
   $$

2. **区间加法的等效操作（用于区间更新）**：

   若将区间 \([l, r]\) 内的所有元素加上某个数 \(x\)，只需对差分数组进行如下操作：

   $$
   d_l += x \\
   d_{r+1} -= x \quad (\text{若 } r + 1 \leq n)
   $$

   最后对差分数组求前缀和即可恢复更新后的原数组。





# 关系

## 🔗 差分数组、原数组、前缀和数组之间的关系

设：

- 原数组为：\( a = [a_1, a_2, \dots, a_n] \)
- 差分数组为：\( d \)
- 前缀和数组为：\( s \)

---

### ✅ 差分数组与原数组的关系

差分数组定义为：

$$
d_1 = a_1 \\
d_i = a_i - a_{i-1} \quad (2 \leq i \leq n)
$$

由此恢复原数组（对差分数组求前缀和）：

$$
a_i = \sum_{j=1}^{i} d_j
$$

---

### ✅ 原数组与前缀和数组的关系

前缀和数组定义为：

$$
s_i = \sum_{j=1}^{i} a_j
$$

即递推形式：

$$
s_i = s_{i-1} + a_i
$$

---

### ✅ 差分数组与前缀和数组的关系（间接）

由：

$$
a_i = \sum_{j=1}^{i} d_j
$$

再代入前缀和公式：

$$
s_i = \sum_{k=1}^{i} a_k = \sum_{k=1}^{i} \left( \sum_{j=1}^{k} d_j \right)
$$

因此：

$$
s_i = \sum_{j=1}^{i} (i - j + 1) \cdot d_j
$$

这个关系更复杂，一般不直接使用，但在某些数学题中有用。

---

