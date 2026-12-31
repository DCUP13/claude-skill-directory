---
title: 外键列建索引
impact: HIGH
impactDescription: JOIN、CASCADE 可快 10–100 倍
tags: foreign-key, indexes, joins, schema
---

## 外键列建索引

Postgres 不会自动给外键列建索引。缺索引会导致 JOIN、ON DELETE CASCADE 慢。

**错误（外键无索引）：**

```sql
create table orders (
  id bigint generated always as identity primary key,
  customer_id bigint references customers(id) on delete cascade,
  total numeric(10,2)
);
-- customer_id 无索引 → JOIN、cascade 全表扫
```

**正确（外键建索引）：**

```sql
create index orders_customer_id_idx on orders (customer_id);
```

查缺索引的外键：

```sql
select conrelid::regclass, a.attname
from pg_constraint c
join pg_attribute a on a.attrelid = c.conrelid and a.attnum = any(c.conkey)
where c.contype = 'f'
  and not exists (select 1 from pg_index i where i.indrelid = c.conrelid and a.attnum = any(i.indkey));
```

参考：[Foreign Keys](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-FK)
