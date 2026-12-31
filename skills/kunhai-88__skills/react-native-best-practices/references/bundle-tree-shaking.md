---
title: Tree Shaking 与死代码消除
impact: HIGH
tags: bundle, tree-shaking, dead-code
---

## Tree Shaking 与死代码消除

使用 ES modules、避免 barrel 整库导入；Expo 52+ 可开 `EXPO_UNSTABLE_TREE_SHAKING`。配合 `bundle-analyze-js` 验证未使用代码是否被剔除。参考 `bundle-barrel-exports`。
