---
title: 启用透传属性类型检查
impact: MEDIUM
impactDescription: 在包装组件中为透传属性启用 IDE 自动完成
type: capability
tags: fallthroughAttributes, vueCompilerOptions, component-library, wrapper-components
---

# 启用透传属性类型检查

**影响：中** - 在组件库中启用类型感知的属性转发

构建带有包装组件的组件库时，启用 `fallthroughAttributes` 可为转发到子元素的属性获得 IDE 自动完成。

## 作用

将属性传递给子元素的包装组件可从类型感知的自动完成中受益：

```vue
<template>
  <div>
    <button v-bind="$attrs">Click</button>
  </div>
</template>
```

## 解决方案

在 tsconfig 中启用 `fallthroughAttributes`：

```json
// tsconfig.json 或 tsconfig.app.json
{
 "vueCompilerOptions": {
 "fallthroughAttributes": true
 }
}
```

## 工作原理

当 `fallthroughAttributes: true` 时：
- Vue Language Server 分析哪个元素接收 `$attrs`
- IDE 自动完成建议目标元素的有效属性
- 帮助开发者发现可用属性

> **注意：** 这主要启用 IDE 对有效透传属性的自动完成。它不会将无效属性拒绝为类型错误 - 仍允许任意属性。

## 相关选项

与 `strictTemplates` 结合使用以进行全面检查：

```json
{
 "vueCompilerOptions": {
 "strictTemplates": true,
 "fallthroughAttributes": true
 }
}
```

## 参考

- [Vue Language Tools Wiki - Vue Compiler Options](https://github.com/vuejs/language-tools/wiki/Vue-Compiler-Options)
