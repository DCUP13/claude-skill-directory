---
title: 原生线程模型
impact: MEDIUM
tags: native, threading, js-thread
---

## 原生线程模型

理解 JS 线程、原生主线程、布局线程等；重计算、IO 放后台，避免阻塞 JS 或 UI。Turbo Modules 异步方法在 native 线程执行，同步方法慎用。参考 `native-turbo-modules`、`native-profiling`。
