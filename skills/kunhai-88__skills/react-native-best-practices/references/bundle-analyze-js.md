---
title: 分析 JS Bundle 体积
impact: CRITICAL
tags: bundle, analysis, source-map-explorer, expo-atlas
---

# 分析 JS Bundle 体积

用 source-map-explorer、Expo Atlas 等可视化 JS bundle 组成。

## 常用命令

**React Native CLI：**

```bash
npx react-native bundle \
  --entry-file index.js \
  --bundle-output output.js \
  --platform ios \
  --sourcemap-output output.js.map \
  --dev false --minify true && \
npx source-map-explorer output.js --no-border-checks
```

**Expo：**

```bash
EXPO_UNSTABLE_ATLAS=true npx expo export --platform ios && npx expo-atlas
```

## 何时用

- JS bundle 偏大
- 排查启动慢、TTI 高
- 优化前后对比

## 重点关注

| 现象 | 可能原因 | 处理 |
|------|----------|------|
| 整库被打进 bundle | Barrel 导出 | 直接导入（见 bundle-barrel-exports） |
| 重复依赖 | 多版本 | package.json 去重 |
| 开发依赖进 bundle | 条件导入不当 | 检查动态 import |
| Moment + 多语言 | 体积大 | 换 date-fns / dayjs |
| Lodash 全量 | 未按需 | lodash-es 或按函数导入 |

## Hermes Bytecode

RN 0.70+ 用 Hermes 字节码。包更小 → 下载更快；init 路径导入更少 → TTI 更短。分析时仍看 JS bundle 的模块组成。

参考：`bundle-barrel-exports`、`bundle-tree-shaking`、`bundle-library-size`。
