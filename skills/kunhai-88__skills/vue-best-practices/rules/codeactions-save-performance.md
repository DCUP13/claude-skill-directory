---
title: 使用代码操作设置修复保存缓慢
impact: HIGH
impactDescription: 修复大型 Vue 项目中 30-60 秒的保存延迟
type: capability
tags: performance, save-time, vscode, code-actions, volar
---

# 使用代码操作设置修复保存缓慢

**影响：高** - 修复大型 Vue 项目中 30-60 秒的保存延迟

在大型 Vue 项目中，由于 VSCode 的代码操作触发昂贵的 TypeScript 状态同步，保存文件可能需要 30-60+ 秒。

## 问题

症状：
- 保存操作需要 30+ 秒
- 保存期间编辑器无响应
- 保存 Vue 文件时 CPU 峰值
- 在较大项目中更常见

## 根本原因

VSCode 在保存周期中多次发出文档更改事件。每个事件都会触发 Volar 与 TypeScript 同步，导致昂贵的重新计算。

## 解决方案

禁用代码操作或限制其超时：

**选项 1：禁用代码操作（最快）**
```json
// .vscode/settings.json
{
  "vue.codeActions.enabled": false
}
```

**选项 2：限制代码操作时间**
```json
// .vscode/settings.json
{
  "vue.codeActions.savingTimeLimit": 1000
}
```

**选项 3：禁用特定代码操作**
```json
// .vscode/settings.json
{
  "vue.codeActions.enabled": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": "never"
  }
}
```

## VSCode 版本要求

VSCode 1.81.0+ 包含减少保存时间问题的修复。如果使用旧版本，请升级。

## 其他优化

```json
// .vscode/settings.json
{
  "vue.codeActions.enabled": false,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {},
  "[vue]": {
    "editor.formatOnSave": true,
    "editor.defaultFormatter": "Vue.volar"
  }
}
```

## 参考

- [Vue Language Tools Discussion #2740](https://github.com/vuejs/language-tools/discussions/2740)
