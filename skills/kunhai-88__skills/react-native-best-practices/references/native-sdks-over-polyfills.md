---
title: 优先用原生 SDK 替代 Polyfill
impact: MEDIUM
tags: native, sdk, polyfill
---

## 优先用原生 SDK 替代 Polyfill

Hermes、新版 RN 已支持多数现代 API；能由原生实现的用 Turbo Modules 等封装，避免 JS polyfill 增加体积与运行时开销。参考 `bundle-analyze-js` 排查多余 polyfill。
