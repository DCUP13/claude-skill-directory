---
title: 引入前评估库体积
impact: MEDIUM
tags: bundle, library-size, dependencies
---

## 引入前评估库体积

新增依赖前用 [bundlephobia](https://bundlephobia.com/)、`npx size-limit` 等查体积与 tree-shake 情况，避免引入过重库。参考 `bundle-analyze-js` 做前后对比。
