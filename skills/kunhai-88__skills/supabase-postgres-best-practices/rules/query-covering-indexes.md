---
title: 用覆盖索引避免回表
impact: MEDIUM-HIGH
impactDescription: 2–5 倍提速，消除 heap fetch
tags: indexes, covering-index, include, index-only-scan
---

## 用覆盖索引避免回表

覆盖索引包含查询所需全部列，可实现 index-only scan，无需访问表。

**错误（索引 + 回表）：**

```sql
create index users_email_idx on users (email);
select email, name, created_at from users where email = 'user@example.com';
-- 需从 heap 取 name、created_at
```

**正确（INCLUDE 覆盖）：**

```sql
create index users_email_idx on users (email) include (name, created_at);
select email, name, created_at from users where email = 'user@example.com';
```

只 SELECT 不用于过滤的列放 `INCLUDE`：`create index ... on orders (status) include (customer_id, total);`

参考：[Index-Only Scans](https://www.postgresql.org/docs/current/indexes-index-only-scans.html)
