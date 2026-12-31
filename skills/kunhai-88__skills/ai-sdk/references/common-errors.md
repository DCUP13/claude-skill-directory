---
title: 常见错误
description: AI SDK 常见错误及解决方法参考。
---

# 常见错误

## `maxTokens` → `maxOutputTokens`

```typescript
// ❌ 错误
const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 maxTokens: 512,
 prompt: 'Write a short story',
});

// ✅ 正确
const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 maxOutputTokens: 512,
 prompt: 'Write a short story',
});
```

## `maxSteps` → `stopWhen: stepCountIs(n)`

```typescript
// ❌ 错误
const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 tools: { weather },
 maxSteps: 5,
 prompt: 'What is the weather in NYC?',
});

// ✅ 正确
import { generateText, stepCountIs } from 'ai';

const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 tools: { weather },
 stopWhen: stepCountIs(5),
 prompt: 'What is the weather in NYC?',
});
```

## `parameters` → `inputSchema`（工具定义中）

```typescript
// ❌ 错误
const weatherTool = tool({
 description: 'Get weather for a location',
 parameters: z.object({
 location: z.string(),
 }),
 execute: async ({ location }) => ({ location, temp: 72 }),
});

// ✅ 正确
const weatherTool = tool({
 description: 'Get weather for a location',
 inputSchema: z.object({
 location: z.string(),
 }),
 execute: async ({ location }) => ({ location, temp: 72 }),
});
```

## `generateObject` → `generateText` with `output`

`generateObject` 已弃用。改用 `generateText` 的 `output` 选项。

```typescript
// ❌ 已弃用
import { generateObject } from 'ai';

const result = await generateObject({
 model: 'anthropic/claude-opus-4.5',
 schema: z.object({
 recipe: z.object({
 name: z.string(),
 ingredients: z.array(z.string()),
 }),
 }),
 prompt: 'Generate a recipe for chocolate cake',
});

// ✅ 正确
import { generateText, Output } from 'ai';

const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 output: Output.object({
 schema: z.object({
 recipe: z.object({
 name: z.string(),
 ingredients: z.array(z.string()),
 }),
 }),
 }),
 prompt: 'Generate a recipe for chocolate cake',
});

console.log(result.output); // 类型化对象
```

## 手动 JSON 解析 → `generateText` with `output`

```typescript
// ❌ 错误
const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 prompt: `Extract the user info as JSON: { "name": string, "age": number }

 Input: John is 25 years old`,
});
const parsed = JSON.parse(result.text);

// ✅ 正确
import { generateText, Output } from 'ai';

const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 output: Output.object({
 schema: z.object({
 name: z.string(),
 age: z.number(),
 }),
 }),
 prompt: 'Extract the user info: John is 25 years old',
});

console.log(result.output); // { name: 'John', age: 25 }
```

## 其他 `output` 选项

```typescript
// Output.array - 生成数组项
const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 output: Output.array({
 element: z.object({
 city: z.string(),
 country: z.string(),
 }),
 }),
 prompt: 'List 5 capital cities',
});

// Output.choice - 从预定义选项中选择
const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 output: Output.choice({
 options: ['positive', 'negative', 'neutral'] as const,
 }),
 prompt: 'Classify the sentiment: I love this product!',
});

// Output.json - 无类型 JSON 输出
const result = await generateText({
 model: 'anthropic/claude-opus-4.5',
 output: Output.json(),
 prompt: 'Return some JSON data',
});
```
