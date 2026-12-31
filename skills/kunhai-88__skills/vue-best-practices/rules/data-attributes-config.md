---
title: 在严格模板中允许 Data 属性
impact: MEDIUM
impactDescription: 修复严格模式下的 data-testid 和 data-* 属性错误
type: capability
tags: dataAttributes, vueCompilerOptions, strictTemplates, data-testid, testing
---

# 在严格模板中允许 Data 属性

**影响：中** - 修复严格模式下的 data-testid 和 data-* 属性错误

启用 `strictTemplates` 后，组件上的 `data-*` 属性会导致类型错误。使用 `dataAttributes` 选项允许特定模式。

## 问题

```vue
<template>
  <MyComponent data-testid="my-component" />
</template>
```

## 解决方案

配置 `dataAttributes` 以允许特定模式：

```json
// tsconfig.json 或 tsconfig.app.json
{
 "vueCompilerOptions": {
 "strictTemplates": true,
 "dataAttributes": ["data-*"]
 }
}
```

现在所有 `data-*` 属性在任何组件上都允许。

## 特定模式

可以更具体：

```json
{
 "vueCompilerOptions": {
 "dataAttributes": [
 "data-testid",
 "data-cy",
 "data-test-*"
 ]
 }
}
```

这仅允许指定的模式，而不是所有 data 属性。

## 常见测试属性

对于测试库，允许其特定属性：

| 库 | 属性 | 模式 |
|---------|-----------|---------|
| Testing Library | `data-testid` | `"data-testid"` |
| Cypress | `data-cy` | `"data-cy"` |
| Playwright | `data-testid` | `"data-testid"` |
| 通用 | 所有 data 属性 | `"data-*"` |

## 参考

- [Vue Language Tools Wiki - Vue Compiler Options](https://github.com/vuejs/language-tools/wiki/Vue-Compiler-Options)
