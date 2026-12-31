---
title: 启用严格模板检查
impact: HIGH
impactDescription: 在编译时捕获未定义的组件和 props
type: capability
tags: vue-tsc, typescript, type-checking, templates, vueCompilerOptions
---

# 启用严格模板检查

**影响：高** - 在编译时捕获未定义的组件和 props

默认情况下，vue-tsc 不会报告模板中未定义组件的错误。启用 `strictTemplates` 可在类型检查期间捕获这些问题。

## 哪个 tsconfig？

在包含 Vue 源文件的 tsconfig 中添加 `vueCompilerOptions`。在具有多个 tsconfig 的项目中（如使用 `create-vue` 创建的项目），这通常是 `tsconfig.app.json`，而不是根 `tsconfig.json` 或 `tsconfig.node.json`。

**错误（缺少严格检查）：**

```json
{
 "compilerOptions": {
 "strict": true
 }
 // vueCompilerOptions 未配置 - 未定义的组件不会报错
}
```

**正确（启用严格模板检查）：**

```json
{
 "compilerOptions": {
 "strict": true
 },
 "vueCompilerOptions": {
 "strictTemplates": true
 }
}
```

## 可用选项

| 选项 | 默认值 | 效果 |
|--------|---------|--------|
| `strictTemplates` | `false` | 启用下面所有 checkUnknown* 选项 |
| `checkUnknownComponents` | `false` | 未定义/未注册组件报错 |
| `checkUnknownProps` | `false` | 组件定义中未声明的 props 报错 |
| `checkUnknownEvents` | `false` | 未通过 `defineEmits` 声明的事件报错 |
| `checkUnknownDirectives` | `false` | 未注册的自定义指令报错 |

## 细粒度控制

如果 `strictTemplates` 过于严格，可启用单独检查：

```json
{
 "vueCompilerOptions": {
 "checkUnknownComponents": true,
 "checkUnknownProps": false
 }
}
```

## 参考

- [Vue Compiler Options](https://github.com/vuejs/language-tools/wiki/Vue-Compiler-Options)
- [Vite Vue+TS Template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-vue-ts)
