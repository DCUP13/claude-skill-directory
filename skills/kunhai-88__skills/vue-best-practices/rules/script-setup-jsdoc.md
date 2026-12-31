---
title: Script Setup 组件的 JSDoc 文档
impact: MEDIUM
impactDescription: 为组合 API 组件启用适当的文档
type: capability
tags: jsdoc, script-setup, documentation, composition-api, component
---

# Script Setup 组件的 JSDoc 文档

**影响：中** - 为组合 API 组件启用适当的文档

`<script setup>` 没有明显的地方为组件本身附加 JSDoc 注释。使用双脚本模式。

## 问题

**错误：**
```vue
<script setup lang="ts">
/**
 * 此注释不会出现在 IDE 悬停或文档中
 * @component
 */
import { ref } from 'vue'

const count = ref(0)
</script>
```

`<script setup>` 内的 JSDoc 注释不会附加到组件导出，因为没有显式导出语句。

## 解决方案

同时使用 `<script>` 和 `<script setup>` 块：

**正确：**
```vue
<script lang="ts">
/**
 * 显示和递增值的计数器组件。
 *
 * @example
 * ```vue
 * <Counter :initial="5" />
 * ```
 *
 * @component
 */
export default {}
</script>

<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{
  /** 计数器的起始值 */
  initial?: number
}>()

const emit = defineEmits<{
  /** 计数器值更改时发出 */
  update: [value: number]
}>()

const count = ref(props.initial ?? 0)
</script>
```

## 工作原理

- 常规 `<script>` 块的默认导出与 `<script setup>` 合并
- `export default {}` 上的 JSDoc 附加到组件
- `<script setup>` 中的 Props 和 emits JSDoc 仍然正常工作

## 文档化内容

| 位置 | 显示在 |
|----------|----------|
| `export default {}` JSDoc | 组件导入悬停 |
| `defineProps` JSDoc | 模板中的 Prop 悬停 |
| `defineEmits` JSDoc | 事件处理程序悬停 |

## 参考

- [Vue Language Tools Discussion #5932](https://github.com/vuejs/language-tools/discussions/5932)
