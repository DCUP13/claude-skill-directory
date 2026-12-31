---
title: 提取组件 Props
impact: HIGH
impactDescription: 从 .vue 组件提取 props、emits、slots 类型
type: capability
tags: typescript, props, emits, slots, vue-component-type-helpers, wrapper, ComponentProps
---

# 提取组件 Props

**影响：高** - 从 .vue 组件提取 props、emits、slots 类型

使用 `vue-component-type-helpers` 从 `.vue` 组件提取类型：

```bash
npm install -D vue-component-type-helpers
```

```typescript
import type { ComponentProps, ComponentEmit, ComponentSlots, ComponentExposed } from 'vue-component-type-helpers'
import MyButton from './MyButton.vue'

type Props = ComponentProps<typeof MyButton>
type Emits = ComponentEmit<typeof MyButton>
type Slots = ComponentSlots<typeof MyButton>
type Exposed = ComponentExposed<typeof MyButton>
```

## 包装组件模式

```typescript
import type { ComponentProps } from 'vue-component-type-helpers'
import BaseButton from './BaseButton.vue'

type BaseProps = ComponentProps<typeof BaseButton>

interface Props extends BaseProps {
 size: 'sm' | 'md' | 'lg'
}

defineProps<Props>()
```

## 不要使用

```typescript
// ❌ 包含 Vue 内部属性（onUpdate:*、class、style 等）
type Props = InstanceType<typeof MyButton>['$props']
```

## 注意

Vue 内置的 `ExtractPropTypes` 用于运行时 props 对象（`props: { foo: String }`），不适用于 `.vue` 组件。

## 参考

- [vue-component-type-helpers](https://github.com/vuejs/language-tools/tree/master/packages/component-type-helpers)
