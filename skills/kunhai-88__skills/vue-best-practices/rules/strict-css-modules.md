---
title: 启用严格 CSS 模块类型检查
impact: MEDIUM
impactDescription: 在编译时捕获 CSS 模块类名拼写错误
type: capability
tags: strictCssModules, vueCompilerOptions, css-modules, style-module
---

# 启用严格 CSS 模块类型检查

**影响：中** - 在编译时捕获 CSS 模块类名拼写错误

使用 `:class="$style.className"` 的 CSS 模块时，Vue 默认不验证类名。启用 `strictCssModules` 可捕获拼写错误和未定义的类。

## 问题

CSS 模块类名错误未被检测：

```vue
<template>
  <!-- 类名拼写错误不会报错 -->
  <button :class="$style.buttn">Click me</button>
</template>

<style module>
.button {
  background: blue;
}
</style>
```

拼写错误 `buttn` 而不是 `button` 在运行时静默失败。

## 解决方案

在 tsconfig 中启用 `strictCssModules`：

```json
// tsconfig.json 或 tsconfig.app.json
{
 "vueCompilerOptions": {
 "strictCssModules": true
 }
}
```

现在 `$style.buttn` 将显示类型错误，因为 `buttn` 在 CSS 模块中不存在。

## 检查内容

| 访问方式 | 使用 strictCssModules |
|--------|----------------------|
| `$style.validClass` | 正常 |
| `$style.typo` | 错误：Property 'typo' does not exist |
| `$style['dynamic']` | 正常（动态访问不检查） |

## 限制

- 仅检查静态属性访问（`$style.className`）
- 动态访问（`$style[variable]`）不验证
- 仅适用于 `<style module>`，不适用于外部 CSS 文件

## 参考

- [Vue Language Tools Wiki - Vue Compiler Options](https://github.com/vuejs/language-tools/wiki/Vue-Compiler-Options)
