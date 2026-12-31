---
title: Vue 3.5+ 深度监听数值深度
impact: MEDIUM
impactDescription: 使用数值 deep 选项实现高效的数组变更监听
type: capability
tags: watch, deep, vue-3.5, array, mutation, performance
---

# Vue 3.5+ 深度监听数值深度

**影响：中** - 使用数值 deep 选项实现高效的数组变更监听

Vue 3.5 引入了 `deep: number` 用于监听深度控制。这允许监听数组变更，而无需深度遍历的性能成本。

## 症状

- 数组变更未触发监听回调
- 深度监听在大型嵌套对象上导致性能问题
- 不知道新的 Vue 3.5 功能

> **注意：** TypeScript 错误 "Type 'number' is not assignable to type 'boolean'" 在 Vue 3.5+ 和当前 TypeScript 版本中不再出现。类型现在正确支持数值 `deep` 值。

## 功能

```typescript
// 仅 Vue 3.5+
watch(items, (newVal) => {
  // 在数组变更时触发（push、pop、splice 等）
}, { deep: 1 })
```

| deep 值 | 行为 |
|------------|----------|
| `true` | 完全递归遍历（原始行为） |
| `false` | 仅引用变更 |
| `1` | 一级深度 - 数组变更，不是嵌套对象 |
| `2` | 两级深度 |
| `n` | N 级深度 |

## 修复

**步骤 1：确保 Vue 3.5+**
```bash
npm install vue@^3.5.0
```

**步骤 2：使用数值深度**
```typescript
import { watch, ref } from 'vue'

const items = ref([{ id: 1, data: { nested: 'value' } }])

// 仅监听数组变更（push、pop 等）
watch(items, (newItems) => {
  console.log('Array mutated')
}, { deep: 1 })

// 不会触发：items.value[0].data.nested = 'new'
// 会触发：items.value.push(newItem)
```

## 性能对比

```typescript
const largeNestedData = ref({ /* 深度嵌套结构 */ })

// 慢 - 遍历整个结构
watch(largeNestedData, handler, { deep: true })

// 快 - 仅监听顶层变更
watch(largeNestedData, handler, { deep: 1 })

// 最快 - 仅引用变更
watch(largeNestedData, handler, { deep: false })
```

## 替代方案：watchEffect 用于选择性跟踪

```typescript
// 仅跟踪实际访问的属性
watchEffect(() => {
  // 仅在 items.value.length 或第一项变更时重新运行
  console.log(items.value.length, items.value[0]?.id)
})
```

## TypeScript 注意

如果 TypeScript 抱怨数值 deep，确保：
1. Vue 版本是 3.5+
2. TypeScript 版本是最新的（类型包含在 `vue` 包中）
3. tsconfig 目标正确的 node_modules 类型

## 参考

- [Vue Watchers 文档](https://vuejs.org/guide/essentials/watchers.html)
- [Vue 3.5 发布说明](https://blog.vuejs.org/posts/vue-3-5)
