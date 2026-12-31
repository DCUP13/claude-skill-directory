---
title: 原生侧内存模式与最佳实践
impact: MEDIUM
tags: native, memory, patterns
---

## 原生侧内存模式与最佳实践

合理使用 JSI、Turbo Modules、Native UI 组件；大块数据用 `ArrayBuffer`/`SharedArrayBuffer` 等，避免不必要的跨桥复制。注意 iOS/Android 的引用与生命周期。参考 `native-turbo-modules`、`native-memory-leaks`。
