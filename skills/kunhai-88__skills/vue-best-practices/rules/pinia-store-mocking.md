---
title: 使用 Vitest 模拟 Pinia Stores
impact: HIGH
impactDescription: 在组件测试中正确模拟 Pinia stores
type: efficiency
tags: pinia, vitest, testing, mock, createTestingPinia, store
---

# 使用 Vitest 模拟 Pinia Stores

**影响：高** - 在组件测试中正确模拟 Pinia stores

开发者难以正确模拟 Pinia stores：`createTestingPinia` 需要显式 `createSpy` 配置，没有正确设置会出现 "injection Symbol(pinia) not found" 错误。

> **重要（@pinia/testing 1.0+）：** `createSpy` 选项是**必需的**，不是可选的。省略它会抛出错误："You must configure the `createSpy` option."

## 症状

- "injection Symbol(pinia) not found" 错误
- "You must configure the `createSpy` option" 错误
- Actions 未正确模拟
- Store 状态在测试之间未重置

## 修复

**模式 1：使用 createTestingPinia 的基本设置**
```typescript
import { mount } from '@vue/test-utils'
import { createTestingPinia } from '@pinia/testing'
import { vi } from 'vitest'
import MyComponent from './MyComponent.vue'
import { useCounterStore } from '@/stores/counter'

test('component uses store', async () => {
  const wrapper = mount(MyComponent, {
    global: {
      plugins: [
        createTestingPinia({
          createSpy: vi.fn, // @pinia/testing 1.0+ 中必需
          initialState: {
            counter: { count: 10 } // 设置初始状态
          }
        })
      ]
    }
  })

  // 挂载后获取 store 实例
  const store = useCounterStore()

  // Actions 自动被存根
  await wrapper.find('button').trigger('click')
  expect(store.increment).toHaveBeenCalled()
})
```

**模式 2：自定义 action 行为**
```typescript
test('component handles async action', async () => {
  const wrapper = mount(MyComponent, {
    global: {
      plugins: [
        createTestingPinia({
          createSpy: vi.fn,
          stubActions: false // 不存根，使用真实 actions
        })
      ]
    }
  })

  const store = useCounterStore()

  // 覆盖特定 action
  store.fetchData = vi.fn().mockResolvedValue({ items: [] })

  await wrapper.find('.load-button').trigger('click')
  expect(store.fetchData).toHaveBeenCalled()
})
```

**模式 3：直接测试 store**
```typescript
import { setActivePinia, createPinia } from 'pinia'
import { useCounterStore } from '@/stores/counter'

describe('Counter Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  test('increments count', () => {
    const store = useCounterStore()
    expect(store.count).toBe(0)

    store.increment()
    expect(store.count).toBe(1)
  })
})
```

## 使用 Vitest 设置 Store

```typescript
// stores/counter.ts - Setup store 语法
export const useCounterStore = defineStore('counter', () => {
  const count = ref(0)
  const doubleCount = computed(() => count.value * 2)

  function increment() {
    count.value++
  }

  return { count, doubleCount, increment }
})

// 测试文件
test('setup store works', async () => {
  const pinia = createTestingPinia({
    createSpy: vi.fn,
    initialState: {
      counter: { count: 5 }
    }
  })

  const wrapper = mount(MyComponent, {
    global: { plugins: [pinia] }
  })

  const store = useCounterStore()
  expect(store.count).toBe(5)
  expect(store.doubleCount).toBe(10)
})
```

## 测试之间重置

```typescript
describe('Store Tests', () => {
  let pinia: Pinia

  beforeEach(() => {
    pinia = createTestingPinia({
      createSpy: vi.fn
    })
  })

  afterEach(() => {
    vi.clearAllMocks()
  })

  test('test 1', () => { /* ... */ })
  test('test 2', () => { /* ... */ })
})
```

## 参考

- [Pinia Testing Guide](https://pinia.vuejs.org/cookbook/testing.html)
- [Pinia Discussion #2092](https://github.com/vuejs/pinia/discussions/2092)
