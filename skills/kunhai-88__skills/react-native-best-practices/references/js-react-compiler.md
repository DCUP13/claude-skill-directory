---
title: React Compiler 与自动优化
impact: MEDIUM
tags: js, react-compiler, optimization
---

## React Compiler 与自动优化

启用 React Compiler 后可自动 memo 等优化，减少手写 `useMemo`/`useCallback`。需配合 RN 与 Babel 配置，注意与 Reanimated、部分库的兼容性。
