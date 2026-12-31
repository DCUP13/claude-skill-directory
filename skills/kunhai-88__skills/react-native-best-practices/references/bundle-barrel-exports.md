---
title: 避免 Barrel 导出
impact: CRITICAL
tags: bundle, imports, barrel, tree-shaking
---

# 避免 Barrel 导出

用直接导入替代 barrel（index 再导出），减小包体积、加快启动。

## 错误

```tsx
import { Button } from './components';
// 会加载 components/index 的全部导出
```

## 正确

```tsx
import Button from './components/Button';
```

## 何时用

- 包内含大量未用代码
- Metro 报循环依赖
- HMR 经常失效
- TTI 慢、模块求值耗时

## 问题简述

Barrel 让 Metro 打包**全部**导出，即使用到的只有一个；且所有模块会先求值再返回，容易形成循环依赖，影响 HMR。

## 做法

1. **直接导入**：`import Button from './components/Button'`，必要时用 `eslint-plugin-no-barrel-files` 约束。
2. **Tree shaking**：Expo 52+ 可开 `EXPO_UNSTABLE_METRO_OPTIMIZE_GRAPH`、`EXPO_UNSTABLE_TREE_SHAKING`；或使用 `@rnx-kit/metro-serializer-esbuild`、Re.Pack。
3. **库**：如 `date-fns` 用 `date-fns/format` 等子路径；`react-native-paper` 用官方 Babel 插件做导入转换。

## 注意

- 对外发包时，可保留 barrel 作公共 API，内部仍用直连导入。
- 用 [bundle-analyze-js](./bundle-analyze-js.md) 验证效果。
