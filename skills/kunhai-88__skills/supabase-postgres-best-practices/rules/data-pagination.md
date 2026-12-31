---
title: 用游标分页替代 OFFSET
impact: MEDIUM-HIGH
impactDescription: 任意页深度 O(1)
tags: pagination, cursor, keyset, offset, performance
---

## 用游标分页替代 OFFSET

OFFSET 会扫描并跳过前 N 行，页码越大越慢。游标分页按 `id > last_id` 查，始终 O(1)。

**错误（OFFSET）：**

```sql
select * from products order by id limit 20 offset 1980;   -- 扫 2000 行
select * from products order by id limit 20 offset 199980; -- 扫 20 万行
```

**正确（游标）：**

```sql
-- 第 1 页
select * from products order by id limit 20;
-- 存 last_id = 20

-- 第 2 页及以后
select * from products where id > 20 order by id limit 20;
```

多列排序时游标包含所有排序列：`where (created_at, id) > ('...', 12345) order by created_at, id limit 20`。

参考：[Pagination](https://supabase.com/docs/guides/database/pagination)
