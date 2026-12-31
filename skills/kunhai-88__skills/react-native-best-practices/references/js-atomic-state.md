---
title: 原子状态与更新批量化
impact: MEDIUM
tags: js, state, atomic, batching
---

## 原子状态与更新批量化

将相关状态合并为单一对象或使用 `useReducer`，减少多次 `setState` 导致的多轮渲染；React 18 自动批处理异步更新，注意 `flushSync` 等打破批处理的场景。
