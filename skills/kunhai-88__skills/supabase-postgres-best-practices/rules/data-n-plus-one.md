---
title: 用批量加载消除 N+1 查询
impact: MEDIUM-HIGH
impactDescription: 数据库往返可减少 10–100 倍
tags: n-plus-one, batch, performance, queries
---

## 用批量加载消除 N+1 查询

N+1 即在循环里对每项发一条查询。改为用 `ANY` 数组或 JOIN 一次查完。

**错误（N+1）：**

```sql
select id from users where active = true; -- 100 个 id

select * from orders where user_id = 1;
select * from orders where user_id = 2;
-- ... 98 次
-- 共 101 次往返
```

**正确（单次批量）：**

```sql
select * from orders where user_id = any(array[1, 2, 3, ...]);

-- 或用 JOIN
select u.id, u.name, o.*
from users u
left join orders o on o.user_id = u.id
where u.active = true;
```

应用侧：先收集 id，再 `where user_id = any($1::bigint[])`，传数组。

参考：[N+1 Query Problem](https://supabase.com/docs/guides/database/query-optimization)
