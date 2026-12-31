---
title: React 侧性能剖析
impact: MEDIUM
tags: js, react, profiling
---

## React 侧性能剖析

用 React DevTools Profiler 录制约会，查看组件渲染耗时与重复渲染；结合 `react-devtools`、Flipper 定位慢组件与重渲染链。优化手段包括 `memo`、`useMemo`、列表虚拟化等，参考 `js-lists-flatlist-flashlist`、`js-measure-fps`。
