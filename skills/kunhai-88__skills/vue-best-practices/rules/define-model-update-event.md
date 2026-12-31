---
title: defineModel 触发带有 Undefined 的更新事件
impact: MEDIUM
impactDescription: 修复模型更新中意外 undefined 导致的运行时错误
type: capability
tags: defineModel, v-model, update-event, undefined, vue-3.5
---

# defineModel 触发带有 Undefined 的更新事件

**影响：中** - 修复模型更新中意外 undefined 导致的运行时错误

> **版本注意：** 此问题可能在 Vue 3.5+ 中已解决。使用 Vue 3.5.26 测试无法重现带有 `undefined` 的双重发射。如果你使用的是 Vue 3.5+，在应用变通方案之前，请验证问题是否在你的特定场景中存在。

使用 `defineModel` 的组件可能在某些边缘情况下触发带有 `undefined` 的 `@update:model-value` 事件。TypeScript 类型并不总是反映此行为，当父组件期望非空值时可能导致运行时错误。

## 症状

- 父组件意外收到 `undefined`
- 运行时错误："Cannot read property of undefined"
- 期望的 `T` 与接收的 `T | undefined` 之间的类型不匹配
- 清除/重置模型值时出现

## 根本原因

`defineModel` 默认返回 `Ref<T>`，即使 `T` 是非空的。更新事件可能在以下情况触发 `undefined`：
- 组件卸载
- 显式清除模型
- 内部状态重置

## 修复

**选项 1：使用 required 选项（Vue 3.5+）**
```typescript
// 返回 Ref<T> 而不是 Ref<T | undefined>
const model = defineModel<Item>({ required: true })
```

**选项 2：将父处理程序类型化为接受 undefined**
```vue
<template>
  <ChildComponent v-model="item" @update:model-value="handleUpdate" />
</template>

<script setup lang="ts">
// 处理值和 undefined
const handleUpdate = (value: Item | undefined) => {
  if (value !== undefined) {
    item.value = value
  }
}
</script>
```

**选项 3：在 defineModel 中使用默认值**
```typescript
const model = defineModel<string>({ default: '' })
```

## 类型声明模式

```typescript
// 在子组件中
interface Props {
  modelValue: Item
}
const model = defineModel<Item>({ required: true })

// Emits 将类型化为 (value: Item) 而不是 (value: Item | undefined)
```

## 参考

- [vuejs/core#12817](https://github.com/vuejs/core/issues/12817)
- [vuejs/core#10103](https://github.com/vuejs/core/issues/10103)
- [defineModel 文档](https://vuejs.org/api/sfc-script-setup.html#definemodel)
