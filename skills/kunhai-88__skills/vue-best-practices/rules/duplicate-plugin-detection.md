---
title: 重复 Vue 插件检测
impact: MEDIUM
impactDescription: 修复 Vue 插件注册两次导致的隐晦构建错误
type: capability
tags: vite, plugin, vue, duplicate, config, inline
---

# 重复 Vue 插件检测

**影响：中** - 修复 Vue 插件注册两次导致的隐晦构建错误

使用 Vite 的 JavaScript API 时，如果 Vue 插件在 `vite.config.js` 中加载并在 `inlineConfig` 中再次指定，它会被注册两次，导致隐晦的构建错误。

## 症状

- 构建产生意外输出或静默失败
- 构建期间 "Cannot read property of undefined"
- CLI 和 JavaScript API 之间的构建行为不同
- 构建后 Vue 组件渲染不正确

## 根本原因

Vite 在合并配置时不会按名称去重插件。当注册两次时，Vue 插件的内部状态会损坏。

## 修复

**选项 1：使用 configFile: false 和内联插件**
```typescript
import { build } from 'vite'
import vue from '@vitejs/plugin-vue'

await build({
  configFile: false, // 不加载 vite.config.js
  plugins: [vue()],
  // ... 其余配置
})
```

**选项 2：不要在 inlineConfig 中指定插件**
```typescript
// vite.config.js 已经有 vue 插件
import { build } from 'vite'

await build({
  // 不要在这里添加 vue 插件 - 它在 vite.config.js 中
  root: './src',
  build: { outDir: '../dist' }
})
```

**选项 3：在合并前过滤 Vue 插件**
```typescript
import { build, loadConfigFromFile } from 'vite'
import vue from '@vitejs/plugin-vue'

const { config } = await loadConfigFromFile({ command: 'build', mode: 'production' })

// 移除现有的 Vue 插件
const filteredPlugins = config.plugins?.filter(
  p => !p || (Array.isArray(p) ? false : p.name !== 'vite:vue')
) || []

await build({
  ...config,
  plugins: [...filteredPlugins, vue({ /* 你的选项 */ })]
})
```

## 检测脚本

添加此脚本以调试插件注册：
```typescript
// vite.config.ts
export default defineConfig({
  plugins: [
    vue(),
    {
      name: 'debug-plugins',
      configResolved(config) {
        const vuePlugins = config.plugins.filter(p => p.name?.includes('vue'))
        if (vuePlugins.length > 1) {
          console.warn('WARNING: Multiple Vue plugins detected:', vuePlugins.map(p => p.name))
        }
      }
    }
  ]
})
```

## 常见场景

| 场景 | 解决方案 |
|----------|----------|
| 使用 `vite.createServer()` | 使用 `configFile: false` |
| 带有自定义配置的构建脚本 | 不要重复插件 |
| 具有共享配置的 Monorepo | 检查插件继承 |

## 参考

- [Vite Issue #5335](https://github.com/vitejs/vite/issues/5335)
- [Vite JavaScript API](https://vite.dev/guide/api-javascript.html)
