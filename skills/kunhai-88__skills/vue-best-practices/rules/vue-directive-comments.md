---
title: Vue 模板指令注释
impact: HIGH
impactDescription: 实现对模板类型检查的细粒度控制
type: capability
tags: vue-directive, vue-ignore, vue-expect-error, vue-skip, template, type-checking
---

# Vue 模板指令注释

**影响：高** - 实现对模板类型检查的细粒度控制

Vue Language Tools 支持特殊的指令注释来控制模板中的类型检查行为。

## 可用指令

### @vue-ignore

抑制下一行的类型错误：

```vue
<template>
  <!-- @vue-ignore -->
  <UndefinedComponent />
</template>
```

### @vue-expect-error

断言下一行应该有类型错误（用于测试）：

```vue
<template>
  <!-- @vue-expect-error -->
  <Component :invalid-prop="value" />
</template>
```

### @vue-skip

跳过整个块的类型检查：

```vue
<template>
  <!-- @vue-skip -->
  <div>
    <UndefinedComponent />
    <AnotherUndefined />
  </div>
</template>
```

### @vue-generic

声明模板级泛型类型：

```vue
<template>
  <!-- @vue-generic T extends string -->
  <GenericComponent :value="T" />
</template>
```

## 用例

- 迁移具有不完整类型的遗留组件
- 使用类型定义不正确的第三方组件
- 在重构期间临时抑制错误
- 测试某些模式是否产生预期的类型错误

## 参考

- [Vue Language Tools Wiki - Directive Comments](https://github.com/vuejs/language-tools/wiki/Directive-Comments)
