---
title: withDefaults 联合类型默认值不正确
impact: MEDIUM
impactDescription: 修复联合类型 props 的虚假 "Missing required prop" 警告
type: capability
tags: withDefaults, defineProps, union-types, defaults, vue-3.5
---

# withDefaults 联合类型默认值不正确

**影响：中** - 修复联合类型 props 的虚假 "Missing required prop" 警告

将 `withDefaults` 与联合类型（如 `false | string`）一起使用可能会产生 Vue 运行时警告 "Missing required prop"，即使提供了默认值。运行时值确实正确应用，但警告可能令人困惑。

## 症状

- Vue 警告 "Missing required prop"，尽管设置了默认值
- 警告仅在联合类型（如 `false | string`）时出现
- TypeScript 类型正确
- 运行时值正确（默认值已应用）

## 问题模式

```typescript
// 这会产生虚假警告（但运行时工作正常）
interface Props {
  value: false | string // 联合类型
}

const props = withDefaults(defineProps<Props>(), {
  value: 'default' // 运行时值正确，但 Vue 警告缺少 prop
})
```

## 修复

**选项 1：使用响应式 Props 解构（Vue 3.5+）**
```vue
<script setup lang="ts">
interface Props {
  value: false | string
}

// Vue 3.5+ 中推荐
const { value = 'default' } = defineProps<Props>()
</script>
```

**选项 2：使用运行时声明**
```vue
<script setup lang="ts">
const props = defineProps({
  value: {
    type: [Boolean, String] as PropType<false | string>,
    default: 'default'
  }
})
</script>
```

**选项 3：拆分为单独的 props**
```typescript
interface Props {
  enabled: boolean
  customValue?: string
}

const props = withDefaults(defineProps<Props>(), {
  enabled: false,
  customValue: 'default'
})
```

## 为什么响应式 Props 解构有效

Vue 3.5 的响应式 Props 解构在解构级别处理默认值，绕过了 `withDefaults` 的类型推断问题。

```typescript
// 默认值在解构时应用，而不是类型推断
const { prop = 'default' } = defineProps<{ prop?: string }>()
```

## 启用响应式 Props 解构

这在 Vue 3.5+ 中默认启用。对于旧版本：
```javascript
// vite.config.js
export default {
  plugins: [
    vue({
      script: {
        propsDestructure: true
      }
    })
  ]
}
```

## 参考

- [vuejs/core#12897](https://github.com/vuejs/core/issues/12897)
- [Reactive Props Destructure RFC](https://github.com/vuejs/rfcs/discussions/502)
