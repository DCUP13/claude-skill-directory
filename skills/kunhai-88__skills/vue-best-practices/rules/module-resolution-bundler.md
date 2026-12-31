---
title: moduleResolution Bundler 迁移问题
impact: HIGH
impactDescription: 修复 @vue/tsconfig 升级后的 "Cannot find module" 错误
type: capability
tags: moduleResolution, bundler, tsconfig, vue-tsconfig, node, esm
---

# moduleResolution Bundler 迁移问题

**影响：高** - 修复 @vue/tsconfig 升级后的 "Cannot find module" 错误

`@vue/tsconfig` 的最新版本将 `moduleResolution` 从 `"node"` 更改为 `"bundler"`。这可能会破坏现有项目，出现 "Cannot find module 'vue'" 或 `resolveJsonModule` 问题。

## 症状

- `Cannot find module 'vue'` 或其他包
- `Option '--resolveJsonModule' cannot be specified without 'node' module resolution`
- 更新 `@vue/tsconfig` 后出现错误
- 某些第三方包不再解析

## 根本原因

`moduleResolution: "bundler"` 要求：
1. TypeScript 5.0+
2. 包在 package.json 中有正确的 `exports` 字段
3. 与 Node.js 经典解析不同的解析规则

## 修复

**选项 1：确保所有地方都是 TypeScript 5.0+**
```bash
npm install -D typescript@^5.0.0
```

在 monorepo 中，所有包必须使用 TypeScript 5.0+。

**选项 2：添加兼容性变通方案**
```json
{
 "compilerOptions": {
 "module": "ESNext",
 "moduleResolution": "bundler",
 "resolvePackageJsonExports": false
 }
}
```

设置 `resolvePackageJsonExports: false` 可恢复与没有正确 exports 的包的兼容性。

**选项 3：恢复到 Node 解析**
```json
{
 "compilerOptions": {
 "moduleResolution": "node"
 }
}
```

## 哪些包会中断？

如果包满足以下条件会中断：
- package.json 中缺少 `exports` 字段
- `exports` 配置不正确
- 依赖 Node.js 特定的解析行为

## 诊断

```bash
# 检查正在使用的解析方式
cat tsconfig.json | grep moduleResolution

# 测试特定模块是否解析
npx tsc --traceResolution 2>&1 | grep "module-name"
```

## 参考

- [vuejs/tsconfig#8](https://github.com/vuejs/tsconfig/issues/8)
- [TypeScript moduleResolution 文档](https://www.typescriptlang.org/tsconfig#moduleResolution)
- [Vite discussion#14001](https://github.com/vitejs/vite/discussions/14001)
