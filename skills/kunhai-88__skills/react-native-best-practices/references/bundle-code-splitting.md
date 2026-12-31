---
title: 代码分割与按需加载
impact: HIGH
tags: bundle, code-splitting, dynamic-import
---

## 代码分割与按需加载

用 `import()` 动态加载非首屏模块（如设置页、富编辑器），配合 Metro 或 Re.Pack 的 code splitting，减小首包、加速 TTI。
