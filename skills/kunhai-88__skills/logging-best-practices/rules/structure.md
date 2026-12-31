---
title: 结构和格式
impact: HIGH
tags: logging, json, structured-logging, schema, middleware
---

## 结构和格式

**影响：高**

具有一致格式的结构化日志记录可实现高效的查询和分析。正确的结构将日志从文本文件转换为可查询的数据。

### 在整个代码库中使用单一 Logger

使用在应用程序启动时配置的一个 logger 实例，并在各处导入它。这确保所有模块的一致格式、日志级别和输出目标。

```typescript
// lib/logger.ts - 单一 logger 配置
import pino from 'pino';

// 在启动时配置一次
export const logger = pino({
  level: process.env.LOG_LEVEL || 'info',
  formatters: {
    level: (label) => ({ level: label }),
  },
  base: {
    // 环境上下文自动添加到所有日志
    service: process.env.SERVICE_NAME,
    version: process.env.SERVICE_VERSION,
    commit_hash: process.env.COMMIT_SHA,
    region: process.env.AWS_REGION,
    environment: process.env.NODE_ENV,
  },
});

// 在其他地方使用 - 只需导入
// services/checkout.ts
import { logger } from '../lib/logger';

logger.info({ event: 'checkout_completed', orderId });
```

**好处：**
- 所有模块的一致日志格式
- 环境上下文自动包含
- 更改日志级别或目标的单一位置
- 不同文件中没有配置错误的 logger 的风险

**避免：**
```typescript
// 不要在每个文件中创建新的 logger
const logger = new Logger(); // 每个文件创建自己的
console.log('some event'); // 完全绕过 logger
```

### 使用中间件实现一致的宽事件

将宽事件收集实现为包装所有请求处理程序的中间件。中间件初始化事件、捕获时间、在 finally 块中处理发出，并使事件可访问以进行丰富化。

```typescript
// middleware/wideEvent.ts
import { logger } from '../lib/logger';

// 在启动时捕获环境一次
const envContext = {
  service: process.env.SERVICE_NAME,
  version: process.env.SERVICE_VERSION,
  commit_hash: process.env.COMMIT_SHA,
  region: process.env.AWS_REGION,
  environment: process.env.NODE_ENV,
  instance_id: process.env.HOSTNAME,
};

export function wideEventMiddleware() {
  return async (c: Context, next: Next) => {
    const startTime = Date.now();

    // 使用标准字段 + 环境初始化事件
    const wideEvent: Record<string, any> = {
      request_id: c.get('requestId') || crypto.randomUUID(),
      timestamp: new Date().toISOString(),
      method: c.req.method,
      path: c.req.path,
      user_agent: c.req.header('user-agent'),
      ...envContext, // 环境自动包含
    };

    // 使事件可访问以进行丰富化
    c.set('wideEvent', wideEvent);

    try {
      await next();
      wideEvent.status_code = c.res.status;
      wideEvent.outcome = c.res.status < 400 ? 'success' : 'error';
    } catch (error) {
      wideEvent.status_code = 500;
      wideEvent.outcome = 'error';
      wideEvent.error = {
        type: error.name,
        message: error.message,
      };
      throw error;
    } finally {
      wideEvent.duration_ms = Date.now() - startTime;
      logger.info(wideEvent); // 使用单一 logger
    }
  };
}

// 全局应用中间件
app.use('*', wideEventMiddleware());
```

**处理程序只需丰富业务上下文：**

```typescript
app.post('/checkout', async (c) => {
  const wideEvent = c.get('wideEvent');
  const user = c.get('user');

  // 添加业务上下文 - 环境已由中间件包含
  wideEvent.user = { id: user.id, subscription: user.subscription };

  const cart = await getCart(user.id);
  wideEvent.cart = { id: cart.id, total: cart.total };

  const order = await createOrder(cart);
  wideEvent.order = { id: order.id };

  return c.json(order, 201);
});
// 中间件处理：时间、状态、环境、发出
// 处理程序处理：仅业务上下文
```

### 使用 JSON 格式

使用 JSON 作为日志格式。JSON 得到普遍支持，支持嵌套对象以获取复杂上下文，适用于所有编程语言，并且易于解析。

```typescript
const wideEvent = {
  timestamp: '2024-09-08T06:14:05.680Z',
  service: 'articles',
  requestId: 'req_abc123',
  message: 'Article created',
  user: { id: 'user_123', subscription: 'premium' },
  article: { id: 'article_456', title: 'My Post' },
  duration_ms: 268,
  status_code: 201,
};

// 作为单行 JSON 发出
logger.info(wideEvent);
```

### 保持一致的 Schema

在所有服务中使用一致的字段名。如果一个服务使用 `user_id` 而另一个使用 `userId`，查询会变得痛苦。

```typescript
// 所有服务使用相同的 schema
{
  request_id: 'req_abc',
  user: { id: 'user_123' },
  duration_ms: 268,
  status_code: 200,
}
```

定义一次 schema 并通过公共库或文档标准在所有服务中共享它。

### 简化日志级别

将自己限制为两个日志级别：`info` 和 `error`。debug、trace、warn、info、notice 和 critical 之间的区别会在不增加价值的情况下造成混乱。

- **INFO**：正常操作，所有宽事件
- **ERROR**：需要关注的意外故障

如果你发现自己想要调试日志，请将该上下文添加到宽事件中。

### 永远不要记录非结构化字符串

每个日志必须是结构化的，具有可查询的字段。`console.log('User logged in')` 对于大规模调试毫无用处。

```typescript
// 将数据添加到宽事件中
wideEvent.order = { id: orderId, status: 'created' };
wideEvent.payment = { error: { message: error.message } };
// 现在可查询：WHERE order.status = 'created'
```

如果你想要写 `console.log('something happened')`，请问："什么字段会使这变得可查询？"然后将这些字段添加到宽事件中。
