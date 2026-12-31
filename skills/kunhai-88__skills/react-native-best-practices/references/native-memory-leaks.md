---
title: 原生侧内存泄漏
impact: HIGH
tags: native, memory, leaks
---

## 原生侧内存泄漏

Turbo Modules、Native UI 等需在 `invalidate` 或组件卸载时释放资源、取消任务；Android `CoroutineScope` 要 `cancel()`，iOS 避免循环引用。用 Xcode/Android Profiler 抓 Leaks、Allocations。参考 `js-memory-leaks`、`native-memory-patterns`。
