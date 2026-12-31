---
title: Vercel AI Gateway
description: 在 AI SDK 中使用 Vercel AI Gateway 的参考。
---

# Vercel AI Gateway

Vercel AI Gateway 是开始使用 AI SDK 的最快方式。它通过单一 API 提供对 OpenAI、Anthropic、Google 等提供方模型的访问。

## 认证

使用 OIDC（Vercel 部署）或 [AI Gateway API 密钥](https://vercel.com/d?to=%2F%5Bteam%5D%2F%7E%2Fai-gateway%2Fapi-keys&title=AI+Gateway+API+Keys) 进行认证：

```env filename=".env.local"
AI_GATEWAY_API_KEY=your_api_key_here
```

## 用法

AI Gateway 是默认的全局提供方，因此可以使用简单字符串访问模型：

```ts
import { generateText } from 'ai';

const { text } = await generateText({
 model: 'anthropic/claude-sonnet-4.5',
 prompt: 'What is love?',
});
```

也可以显式导入并使用 gateway 提供方：

```ts
// 选项 1：从 'ai' 包导入（默认包含）
import { gateway } from 'ai';
model: gateway('anthropic/claude-sonnet-4.5');

// 选项 2：安装并从 '@ai-sdk/gateway' 包导入
import { gateway } from '@ai-sdk/gateway';
model: gateway('anthropic/claude-sonnet-4.5');
```
