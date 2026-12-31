---
title: Vue SSR 的 HMR 调试
impact: MEDIUM
impactDescription: 修复 Vue SSR 应用中热模块替换中断
type: efficiency
tags: vite, hmr, ssr, vue, hot-reload, server-side-rendering
---

# Vue SSR 的 HMR 调试

**影响：中** - 修复 Vue SSR 应用中热模块替换中断

在 SSR 应用中修改 Vue 组件的 `<script>` 部分时，热模块替换会中断。更改会导致错误而不是平滑更新，需要完全重新加载页面。

## 症状

- HMR 对 `<template>` 更改有效，但对 `<script>` 中断
- 保存后出现 "Cannot read property of undefined"
- 脚本更改后需要完全重新加载页面
- HMR 在 dev:client 中有效，但在 dev:ssr 中无效

## 根本原因

SSR 模式具有不同的转换管道。Vue 插件的 HMR 边界检测处理 SSR 模块的方式与客户端模块不同。

## 修复

**步骤 1：确保正确的 SSR 插件配置**
```typescript
// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  ssr: {
    // 不要外部化这些以让 HMR 工作
    noExternal: ['vue', '@vue/runtime-core', '@vue/runtime-dom']
  }
})
```

**步骤 2：为 SSR HMR 配置开发服务器**
```typescript
// server.ts
import { createServer } from 'vite'

const vite = await createServer({
  server: { middlewareMode: true },
  appType: 'custom'
})

// 使用 vite.ssrLoadModule 进行服务端导入
const { render } = await vite.ssrLoadModule('/src/entry-server.ts')

// 处理 HMR
vite.watcher.on('change', async (file) => {
  if (file.endsWith('.vue')) {
    // 使模块失效
    const mod = vite.moduleGraph.getModuleById(file)
    if (mod) {
      vite.moduleGraph.invalidateModule(mod)
    }
  }
})
```

**步骤 3：在 entry-server 中添加 HMR 接受**
```typescript
// entry-server.ts
import { createApp } from './main'

export async function render(url: string) {
  const app = createApp()
  // ... 渲染逻辑
}

// 接受 HMR 更新
if (import.meta.hot) {
  import.meta.hot.accept()
}
```

## 框架特定解决方案

### Nuxt 3
HMR 应该开箱即用。如果不行：
```bash
rm -rf .nuxt node_modules/.vite
npm install
npm run dev
```

### Vite SSR 模板
确保使用最新的 `@vitejs/plugin-vue`：
```bash
npm install @vitejs/plugin-vue@latest
```

## 调试

启用详细 HMR 日志：
```typescript
// vite.config.ts
export default defineConfig({
  server: {
    hmr: {
      overlay: true
    }
  },
  logLevel: 'info' // 显示 HMR 更新
})
```

## 已知限制

- `<script setup>`（不是 `<script>`）的 HMR 可能需要完全重新加载
- 具有外部依赖的 SSR 组件可能不会热重载
- SSR 组件的状态不会保留（预期行为）

## 参考

- [vite-plugin-vue#525](https://github.com/vitejs/vite-plugin-vue/issues/525)
- [Vite SSR 指南](https://vite.dev/guide/ssr.html)
