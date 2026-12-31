---
title: 连接池下正确使用 Prepared Statements
impact: HIGH
impactDescription: 避免事务模式池化下的冲突
tags: prepared-statements, connection-pooling, transaction-mode
---

## 连接池下正确使用 Prepared Statements

Prepared statement 绑定单条连接。事务模式池化时连接复用，命名 prepared 会冲突。

**错误（事务池 + 命名 prepared）：**

```sql
prepare get_user as select * from users where id = $1;
-- 下一次请求可能换连接
execute get_user(123); -- ERROR: prepared statement 不存在
```

**正确：**

```sql
-- 1. 用无名 prepared（多数 ORM 默认）
-- 2. 用完 deallocate：prepare ... ; execute ... ; deallocate get_user;
-- 3. 或用 session 模式池化（整会话占连接，prepared 持久）
```

驱动：Node pg 可 `{ prepare: false }`；JDBC 可 `prepareThreshold=0`。

参考：[Prepared Statements with Pooling](https://supabase.com/docs/guides/database/connecting-to-postgres#connection-pool-modes)
