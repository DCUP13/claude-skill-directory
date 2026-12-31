---
title: 在 WHERE 与 JOIN 列上添加索引
impact: CRITICAL
impactDescription: 大表上查询可快 100–1000 倍
tags: indexes, performance, sequential-scan, query-optimization
---

## 在 WHERE 与 JOIN 列上添加索引

在未建索引的列上做过滤或 JOIN 会导致全表扫描，表越大越慢。

**错误（大表顺序扫描）：**

```sql
-- customer_id 无索引，全表扫描
select * from orders where customer_id = 123;

-- EXPLAIN: Seq Scan on orders (cost=0.00..25000.00 rows=100 width=85)
```

**正确（索引扫描）：**

```sql
-- 在常用过滤列上建索引
create index orders_customer_id_idx on orders (customer_id);

select * from orders where customer_id = 123;

-- EXPLAIN: Index Scan using orders_customer_id_idx (cost=0.42..8.44 rows=100 width=85)
```

JOIN 列：始终在**外键一侧**建索引：

```sql
create index orders_customer_id_idx on orders (customer_id);

select c.name, o.total
from customers c
join orders o on o.customer_id = c.id;
```

参考：[Query Optimization](https://supabase.com/docs/guides/database/query-optimization)
