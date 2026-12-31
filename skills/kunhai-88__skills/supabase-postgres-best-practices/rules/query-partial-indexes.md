---
title: 对带过滤的查询使用部分索引
impact: HIGH
impactDescription: 索引体积可缩小 5–20 倍，写入与查询更快
tags: indexes, partial-index, query-optimization, storage
---

## 对带过滤的查询使用部分索引

部分索引只包含满足 WHERE 条件的行，体积更小；当查询总是带相同过滤时更快。

**错误（全表索引含无关行）：**

```sql
-- 索引包含所有行，含软删除
create index users_email_idx on users (email);

-- 查询始终过滤活跃用户
select * from users where email = 'user@example.com' and deleted_at is null;
```

**正确（部分索引与查询过滤一致）：**

```sql
-- 索引仅包含活跃用户
create index users_active_email_idx on users (email)
where deleted_at is null;

select * from users where email = 'user@example.com' and deleted_at is null;
```

常见部分索引用法：

```sql
-- 仅待处理订单（完成后 status 很少再变）
create index orders_pending_idx on orders (created_at)
where status = 'pending';

-- 仅非空值
create index products_sku_idx on products (sku)
where sku is not null;
```

参考：[Partial Indexes](https://www.postgresql.org/docs/current/indexes-partial.html)
