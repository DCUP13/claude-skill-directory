---
title: JSONB 列建索引
impact: MEDIUM
impactDescription: 合适索引可快 10–100 倍
tags: jsonb, gin, indexes, json
---

## JSONB 列建索引

无索引的 JSONB 查询会全表扫。`@>` 等用 GIN；单键等值用表达式索引。

**错误（无索引）：**

```sql
select * from products where attributes @> '{"color":"red"}';
select * from products where attributes->>'brand' = 'Nike';
```

**正确（GIN + 表达式索引）：**

```sql
create index products_attrs_gin on products using gin (attributes);
select * from products where attributes @> '{"color":"red"}';

create index products_brand_idx on products ((attributes->>'brand'));
select * from products where attributes->>'brand' = 'Nike';
```

`jsonb_path_ops` 仅支持 `@>`，但索引约小 2–3 倍：`using gin (attributes jsonb_path_ops)`。

参考：[JSONB Indexes](https://www.postgresql.org/docs/current/datatype-json.html#JSON-INDEXING)
