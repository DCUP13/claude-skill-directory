---
title: 用 UPSERT 做「有则更新、无则插入」
impact: MEDIUM
impactDescription: 原子操作、消除竞态
tags: upsert, on-conflict, insert, update
---

## 用 UPSERT 做「有则更新、无则插入」

先 SELECT 再 INSERT/UPDATE 易竞态。用 `INSERT ... ON CONFLICT` 做原子 upsert。

**错误（check-then-insert 竞态）：**

```sql
select * from settings where user_id = 123 and key = 'theme';
-- 两请求同时查空，再同时 insert → 一个失败
```

**正确（原子 UPSERT）：**

```sql
insert into settings (user_id, key, value)
values (123, 'theme', 'dark')
on conflict (user_id, key)
do update set value = excluded.value, updated_at = now();
```

仅插入不更新：`on conflict (...) do nothing`。

参考：[INSERT ON CONFLICT](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT)
