---
title: 多列查询使用复合索引
impact: HIGH
impactDescription: 多列过滤可快 5–10 倍
tags: indexes, composite-index, multi-column, query-optimization
---

## 多列查询使用复合索引

多列过滤时，复合索引优于多个单列索引。

**错误（分开建索引，需 bitmap 合并）：**

```sql
create index orders_status_idx on orders (status);
create index orders_created_idx on orders (created_at);

select * from orders where status = 'pending' and created_at > '2024-01-01';
```

**正确（复合索引）：**

```sql
create index orders_status_created_idx on orders (status, created_at);

select * from orders where status = 'pending' and created_at > '2024-01-01';
```

**列顺序**：等值列在前，范围列在后。

```sql
create index idx on orders (status, created_at);

-- 适用：WHERE status = 'pending'
-- 适用：WHERE status = 'pending' AND created_at > '2024-01-01'
-- 不适用：仅 WHERE created_at > '2024-01-01'（最左前缀）
```

参考：[Multicolumn Indexes](https://www.postgresql.org/docs/current/indexes-multicolumn.html)
