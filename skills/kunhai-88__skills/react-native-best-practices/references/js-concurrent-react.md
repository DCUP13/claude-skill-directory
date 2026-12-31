---
title: Concurrent React 与 useTransition
impact: MEDIUM
tags: js, concurrent, useTransition
---

## Concurrent React 与 useTransition

用 `useTransition`、`useDeferredValue` 将非紧急更新标记为过渡，保持输入、滚动等流畅；配合 `InteractionManager.runAfterInteractions` 延后重逻辑。参考 `js-animations-reanimated`。
