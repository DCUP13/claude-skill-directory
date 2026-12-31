---
title: 非受控组件与 TextInput 性能
impact: HIGH
tags: js, uncontrolled, textinput
---

## 非受控组件与 TextInput 性能

对高频输入的 `TextInput` 等，用 `defaultValue` + ref 等非受控方式可减少重渲染，改善输入延迟。若需校验，在提交时再读 ref 或配合 `useDeferredValue`。
