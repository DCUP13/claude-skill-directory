---
title: 所有应用使用连接池
impact: CRITICAL
impactDescription: 可支撑 10–100 倍并发用户
tags: connection-pooling, pgbouncer, performance, scalability
---

## 所有应用使用连接池

Postgres 连接开销大（每条约 1–3MB 内存）。不池化时，高并发会耗尽连接。

**错误（每次请求新建连接）：**

```sql
-- 每次请求 db.connect()
-- 结果：500 并发 = 500 连接 = 数据库崩掉

select count(*) from pg_stat_activity; -- 487 条连接！
```

**正确（连接池）：**

```sql
-- 应用与数据库之间使用 PgBouncer 等池化器
-- 应用连池化器，池化器复用少量连接连 Postgres

-- pool_size ≈ (CPU 核数 * 2) +  spindle_count
-- 例：4 核 → pool_size = 10

-- 500 并发用户共用 10 条实际连接
select count(*) from pg_stat_activity; -- 10 条连接
```

池化模式：

- **事务模式**：每笔事务后归还连接（多数应用推荐）
- **会话模式**：整次会话占用连接（需要 prepared statements、临时表时用）

参考：[Connection Pooling](https://supabase.com/docs/guides/database/connecting-to-postgres#connection-pooler)
