---
title: 按场景选择索引类型
impact: HIGH
impactDescription: 选对类型可快 10–100 倍
tags: indexes, btree, gin, brin, hash, index-types
---

## 按场景选择索引类型

不同类型适用不同查询。默认 B-tree 并非总是最优。

**错误（JSONB 用 B-tree）：**

```sql
create index products_attrs_idx on products (attributes);
select * from products where attributes @> '{"color":"red"}'; -- 全表扫，B-tree 不支持 @>
```

**正确（JSONB 用 GIN）：**

```sql
create index products_attrs_idx on products using gin (attributes);
```

**类型速查：**

- **B-tree（默认）**：`=`, `<`, `>`, `BETWEEN`, `IN`, `IS NULL`
- **GIN**：数组、JSONB、全文检索
- **BRIN**：大时序表，体积小 10–100 倍
- **Hash**：仅等值，略快于 B-tree

参考：[Index Types](https://www.postgresql.org/docs/current/indexes-types.html)
