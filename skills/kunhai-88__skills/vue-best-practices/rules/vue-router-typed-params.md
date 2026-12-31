---
title: Vue Router useRoute Params 联合类型收窄
impact: MEDIUM
impactDescription: 修复类型化路由参数的 "Property does not exist" 错误
type: capability
tags: vue-router, useRoute, unplugin-vue-router, typed-routes, params
---

# Vue Router useRoute Params 联合类型收窄

**影响：中** - 修复类型化路由参数的 "Property does not exist" 错误

使用 `unplugin-vue-router` 类型化路由时，`route.params` 变为所有页面参数类型的联合。TypeScript 无法正确收窄 `Record<string, string> | { id: string }`，即使在正确的页面上也会导致 "Property 'id' does not exist" 错误。

## 症状

- "Property 'id' does not exist on type 'RouteParams'"
- `route.params.id` 在所有地方显示为 `string | undefined`
- 所有路由参数的联合类型而不是特定路由
- 使用 `if (route.name === 'users-id')` 的类型收窄不起作用

## 根本原因

`unplugin-vue-router` 生成所有可能路由参数的联合类型。TypeScript 的控制流分析无法基于路由名称检查收窄此联合。

## 修复

**选项 1：将路由名称传递给 useRoute（推荐）**
```typescript
// pages/users/[id].vue
import { useRoute } from 'vue-router/auto'

// 指定路由路径以获得正确的类型
const route = useRoute('/users/[id]')

// 现在正确类型化为 { id: string }
console.log(route.params.id) // string，不是 string | undefined
```

**选项 2：使用特定路由的类型断言**
```typescript
import { useRoute } from 'vue-router'
import type { RouteLocationNormalized } from 'vue-router/auto-routes'

const route = useRoute() as RouteLocationNormalized<'/users/[id]'>
route.params.id // 正确类型化
```

**选项 3：定义路由特定参数类型**
```typescript
// 在你的页面组件中
interface UserRouteParams {
  id: string
}

const route = useRoute()
const { id } = route.params as UserRouteParams
```

## 必需的 tsconfig 设置

确保 `moduleResolution: "bundler"` 用于 unplugin-vue-router：
```json
{
  "compilerOptions": {
    "moduleResolution": "bundler"
  }
}
```

## 注意事项：路由名称格式

路由名称匹配文件路径模式：
- `pages/users/[id].vue` → `/users/[id]`
- `pages/posts/[slug]/comments.vue` → `/posts/[slug]/comments`

## 参考

- [unplugin-vue-router#337](https://github.com/posva/unplugin-vue-router/issues/337)
- [unplugin-vue-router#176](https://github.com/posva/unplugin-vue-router/discussions/176)
- [unplugin-vue-router TypeScript 文档](https://uvr.esm.is/guide/typescript.html)
