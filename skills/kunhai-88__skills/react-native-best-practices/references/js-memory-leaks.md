---
title: JS 侧内存泄漏
impact: MEDIUM
tags: js, memory, leaks
---

## JS 侧内存泄漏

避免在 `useEffect` 中注册监听、订阅、定时器却未在 cleanup 中移除；闭包长期引用大对象。使用 `useRef` 存订阅/定时器并在 `useEffect` 返回函数里清理。参考 `native-memory-leaks` 区分 JS 与原生泄漏。
