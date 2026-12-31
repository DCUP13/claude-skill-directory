---
title: 原生资源与资源优化
impact: MEDIUM
tags: bundle, assets, images, native
---

## 原生资源与资源优化

图片、字体等放 `android/app/src/main/res`、`ios/.../Images.xcassets` 等原生资源目录，按密度切图；大图用 WebP、压缩，避免打进 JS bundle。参考 Metro `assetPlugins`。
