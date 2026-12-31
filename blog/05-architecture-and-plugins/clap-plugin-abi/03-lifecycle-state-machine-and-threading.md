---
title: 03 - 插件生命周期、状态机与严格线程安全模型
aliases:
  - 03-插件生命周期、状态机与严格线程安全模型
aliases:
  - CLAP插件生命周期与状态机
  - CLAP线程安全模型
  - CLAP主线程与音频线程契约
  - CLAP休眠与唤醒机制
tags:
  - clap
  - lifecycle
  - state-machine
  - thread-safety
  - realtime-audio
  - lock-free
  - concurrency
domain: architecture-and-plugins
topic: clap-plugin-abi
order: 3
status: completed
related:
  - "[[05-architecture-and-plugins/clap-plugin-abi/00-moc]]"
  - "[[02-c-abi-and-microkernel-extensions]]"
  - "[[04-realtime-audio-events-and-polyphonic-mod]]"
  - "[[05-core-extensions-deep-dive]]"
  - "[[atomic-overview]]"
  - "[[memory-order]]"
created: 2026-12-31
updated: 2026-12-31
---

# 03 - 插件生命周期、状态机与严格线程安全模型

> [!abstract] 核心概要
> 实时音频软件运行在严格的截止时间（Deadline）之下：在 48 kHz 采样率、64 样本缓冲下，音频线程每 **1.33 毫秒**就必须交出下一帧无卡顿的音频数据。CLAP 之所以比传统标准稳定得多，核心在于它把**插件状态机**与**线程调用边界**写成了铁律般的显式契约，彻底分离“非实时内存分配/配置”与“硬实时 DSP 运算”。

所属模块：[[05-architecture-and-plugins/clap-plugin-abi/00-moc|CLAP知识体系MOC]] | 上一篇：[[02-c-abi-and-microkernel-extensions|02-纯C稳定ABI与微内核扩展机制]] | 下一篇：[[04-realtime-audio-events-and-polyphonic-mod|04-实时音频流水线与复音调制]]

---

## 一、CLAP 插件全生命周期状态机

CLAP 将插件运行状态严格划分为 **已销毁（未创建）→ 未激活（Inactive）→ 已激活未处理（Active & !Processing）→ 实时处理中（Active & Processing）** 四个互斥阶段，每一次状态迁移都严格限定了合法调用线程：

```mermaid
stateDiagram-v2
    [*] --> LibLoaded: OS dlopen / LoadLibrary
    LibLoaded --> EntryInited: clap_entry.init(plugin_path) [thread-safe]
    EntryInited --> Created: factory->create_plugin(host, id) [main-thread]
    Created --> Inactive: plugin->init() [main-thread]<br/>(查询 host->get_extension)

    Inactive --> Active_Idle: plugin->activate(sr, minF, maxF)<br/>[main-thread] 分配 DSP 缓冲/查找表
    Active_Idle --> Inactive: plugin->deactivate()<br/>[main-thread] 释放 DSP 运行时内存

    Active_Idle --> Active_Processing: plugin->start_processing()<br/>[audio-thread] 进入硬实时态
    Active_Processing --> Active_Processing: plugin->process(proc)<br/>[audio-thread] 持续音频块处理
    Active_Processing --> Active_Processing: plugin->reset()<br/>[audio-thread] 清空延迟线/尾音
    Active_Processing --> Active_Idle: plugin->stop_processing()<br/>[audio-thread] 退出实时态/进入休眠

    Inactive --> Destroyed: plugin->destroy() [main-thread]
    Destroyed --> EntryDeinited: clap_entry.deinit() [thread-safe]
    EntryDeinited --> [*]: OS dlclose / FreeLibrary
```

### 各阶段核心职责与工程边界（为什么拆得这么细？）

| 状态迁移函数 | 调用线程与前提 | 核心职责 | 严禁事项 |
| :--- | :--- | :--- | :--- |
| **`create_plugin()`** | `[main-thread]` | 仅分配 `clap_plugin_t` 与轻量内部结构体，保存 `host` 指针 | ❌ 禁止调用 `host->get_extension()`；禁止加载庞大音色库 |
| **`init()`** | `[main-thread]` | 查询并缓存宿主扩展指针、初始化默认参数表与基础元信息 | ❌ 此时尚不知采样率，不要按采样率分配 DSP 缓冲 |
| **`activate(sr, minF, maxF)`** | `[main-thread & !active]` | **唯一合法的 DSP 内存预分配窗口！** 根据 `sample_rate` 与最大帧长 `max_frames_count` 一次性分配所有延迟线、FFT 缓冲、滤波器状态与复音池 | ❌ 不可在 `active` 状态下重复调用 |
| **`start_processing()`** | `[audio-thread & active & !processing]` | 硬实时处理开始前的轻量准备（如置位运行标志） | ❌ **严禁 `malloc`/`new`、加阻塞锁、文件/网络 I/O** |
| **`process()`** | `[audio-thread & active & processing]` | 消费输入事件与音频，计算输出音频与输出事件 | ❌ 同上，必须做到 **Wait-Free / Lock-Free** |
| **`reset()`** | `[audio-thread & active]` | 清空内部状态（混响尾音、延迟缓冲、挂起发声体、滤波器历史）以消除切歌/跳播时的残留杂音 | ❌ 严禁重新分配内存 |
| **`stop_processing()`** | `[audio-thread & active & processing]` | 通知插件音频流暂停或进入节能休眠 | ❌ 严禁释放 `activate()` 分配的堆内存 |
| **`deactivate()`** | `[main-thread & active & !processing]` | 安全释放 `activate()` 分配的 DSP 大内存；或准备应对采样率/端口变更重启 | — |
| **`destroy()`** | `[main-thread & !active]` | 彻底析构插件实例并释放其自身内存 | ❌ 若仍处于 `active`，宿主必须先 `deactivate()` |

> [!tip] 为什么要把 `activate()` 与 `start_processing()` 拆成两步？
> 这是 CLAP 对实时音频工程最深刻的理解之一：
> - **`activate()` 跑在主线程（非实时）**：允许安全做堆内存分配、预计算重采样系数、初始化大型卷积核；
> - **`start_processing()` / `stop_processing()` 跑在音频线程（硬实时）**：当 DAW 里某条音轨暂时静音、用户按空格暂停/恢复播放，或者插件进入休眠又被新音符瞬间唤醒时，宿主只需在音频线程里微秒级调用 `stop_processing()` / `start_processing()`，**无需回到主线程重新销毁和重建整个 DSP 内存池**，实现零延迟、零爆音启停！

---

## 二、智能节能：`process()` 返回状态与插件休眠（Sleep）机制

一首大型编曲工程往往挂载 200+ 个音频插件，但在任意时刻可能只有 30 个轨道在发声。如果其余 170 个闲置插件仍每毫秒空转计算大量 `0.0` 静音采样，CPU 将被白白烧干。

CLAP 通过 **`clap_process_status`** 枚举让插件精确告知宿主自己的活跃状态：

| 返回值 | 语义 | 宿主的调度行为 |
| :--- | :--- | :--- |
| **`CLAP_PROCESS_ERROR`** | 发生不可恢复的严重处理错误 | 停止对该插件的继续调用并向用户告警 |
| **`CLAP_PROCESS_CONTINUE`** | 插件持续有输出（如自由振荡的模拟噪声源/LFO），即使输入静音也不能睡 | 保持持续调用 `process()` |
| **`CLAP_PROCESS_CONTINUE_IF_NOT_QUIET`** | 插件依赖输入信号产生输出（绝大多数纯效果器如 EQ / 压缩器） | 若输入全静音且尾音已结束，宿主可安全让插件进入休眠（调用 `stop_processing()`） |
| **`CLAP_PROCESS_TAIL`** | 输入虽已静音，但内部仍有混响/延迟尾音正在衰减 | 宿主继续调用 `process()`，直到超过 `CLAP_EXT_TAIL` 声明的尾音长度或插件返回 `SLEEP` |
| **`CLAP_PROCESS_SLEEP`** | 插件明确宣告：“我当前所有发声体和尾音都已彻底结束，请让我休眠！” | 宿主立即停止调用 `process()`，直到有新音频输入、新事件到达，或插件自己主动调用 **`host->request_process()`** 唤醒 |

---

## 三、CLAP 显式线程安全模型与三大线程域

在 C/C++ 插件生态中，最难排查的 Bug 永远是“宿主在音频线程调了本该在主线程跑的函数，或者插件在音频线程直接更新了 UI”。CLAP 通过三项机制把线程安全制度化：

### 1. 三类严格线程标注（Thread Annotations）
CLAP 头文件中的**每一个函数指针**上方都强制写明了调用域标签：
- **`[main-thread]`**：仅允许在宿主主线程（GUI / 应用事件循环线程）调用。典型代表：`init`、`destroy`、`activate`、`deactivate`、`gui->*`、`state->save/load`、`params->get_info`、`on_main_thread`。
- **`[audio-thread]`**：仅允许在实时音频处理线程（且同一实例同一时刻绝不重入）调用。典型代表：`start_processing`、`stop_processing`、`reset`、`process`、`thread_pool->request_exec`。
- **`[thread-safe]`**：可在任意线程并发调用（要求内部无锁或安全同步）。典型代表：`clap_entry.init/deinit/get_factory`、`host->get_extension`、`host->request_callback`、`host->request_restart`、`host->request_process`、`log->log`。
- **特例状态约束**：例如 `params->flush()` 标注为 **`[active ? audio-thread : main-thread]`**——插件激活时由音频线程同步刷入参数，未激活时由主线程同步刷入参数，逻辑无懈可击！

### 2. 运行期契约防线：`CLAP_EXT_THREAD_CHECK`

光靠文档注释无法阻止粗心的开发者犯错。CLAP 设计了极轻量的诊断扩展 **`clap.thread-check`**：

```c
static const char CLAP_EXT_THREAD_CHECK[] = "clap.thread-check";

typedef struct clap_host_thread_check {
   // [thread-safe] 返回 true 表示当前正在主线程上执行
   bool (CLAP_ABI *is_main_thread)(const struct clap_host *host);

   // [thread-safe] 返回 true 表示当前正在音频线程上执行
   bool (CLAP_ABI *is_audio_thread)(const struct clap_host *host);
} clap_host_thread_check_t;
```

插件可以在每个入口函数第一行直接加上断言宏：
```c
#define ASSERT_MAIN_THREAD(plug) \
   assert(!(plug)->host_thread_check || (plug)->host_thread_check->is_main_thread((plug)->host))

#define ASSERT_AUDIO_THREAD(plug) \
   assert(!(plug)->host_thread_check || (plug)->host_thread_check->is_audio_thread((plug)->host))
```
在开发与 CI 自动化测试（如 `clap-validator`）中，任何线程越界调用都会在第一毫秒当场暴露！

---

## 四、跨线程通信架构：主线程 ↔ 音频线程的无锁桥梁

在 CLAP 插件内部，**主线程（GUI / 状态读写）** 与 **音频线程（DSP `process()`）** 绝对不能共用一把阻塞互斥锁（`std::mutex`）——如果主线程拿着锁做磁盘写入或界面绘制，音频线程一旦 `lock()` 就会发生**优先级反转（Priority Inversion）**，瞬间爆音！

### 1. 宿主提供的异步回调原语（Audio → Main）
当音频线程需要通知主线程做重活（如更新参数变更、请求重启改变延迟、刷新频谱图），只需调用完全线程安全且非阻塞的：
- **`host->request_callback(host)`** → 宿主在下一轮主线程事件循环中安全回调 **`plugin->on_main_thread(plugin)`**。
- **`host->request_restart(host)`** → 宿主在安全时机依次执行 `stop_processing()` → `deactivate()` →（重新查询端口/延迟）→ `activate()` → `start_processing()`。

### 2. 插件内部推荐的无锁数据同步模式（衔接 [[atomic-overview|C++ Atomic详解]] 与 [[memory-order|C++内存序]]）

```mermaid
flowchart LR
    subgraph MT["主线程 [main-thread]<br/>GUI / State / on_main_thread()"]
        UI["UI 旋钮拖动 / 状态加载"]
        METER["电平表 / 频谱绘制"]
    end

    subgraph LF["无锁同步原语 (Wait-Free)"]
        Q1["SPSC RingBuffer (UI → Audio)<br/>参数事件 / 音色切换指针"]
        Q2["SPSC RingBuffer (Audio → UI)<br/>参数回传 / 实时波形样本"]
        AT["std::atomic (Acquire/Release)<br/>轻量标量状态 / 双缓冲切换索引"]
    end

    subgraph RT["音频线程 [audio-thread]<br/>process()"]
        DSP["实时 DSP 引擎<br/>零锁 · 零 malloc · 零 I/O"]
    end

    UI -->|"push (memory_order_release)"| Q1
    Q1 -->|"try_pop (memory_order_acquire)"| DSP
    DSP -->|"try_push"| Q2
    Q2 -->|"pop"| METER
    DSP <--> AT
    MT <--> AT
    DSP -.->|"host->request_callback()"| MT
```

> [!warning] 音频线程释放大对象的经典陷阱（Garbage Collector 回收模式）
> 假设用户在主线程加载了一个新的 10MB 脉冲响应（IR）采样，通过原子指针交换给音频线程使用。**音频线程绝对不能直接 `delete` / `free` 旧的 10MB 对象！**（`free()` 内部可能获取堆分配器全局锁）。
> 正确做法：音频线程只需把旧对象指针推回 `Audio → Main` 的无锁队列，并调用 `host->request_callback()`，由主线程在 `on_main_thread()` 中安全执行内存析构！

---

## 五、导航与关联阅读

- **上一篇**：[[02-c-abi-and-microkernel-extensions|02-纯C稳定ABI与微内核扩展机制]]
- **下一篇**：[[04-realtime-audio-events-and-polyphonic-mod|04-实时音频流水线与复音调制]]
- **并发与无锁底层**：[[atomic-overview|C++ Atomic详解]] | [[memory-order|C++内存序]]
- **返回总览**：[[05-architecture-and-plugins/clap-plugin-abi/00-moc|CLAP知识体系MOC]]
