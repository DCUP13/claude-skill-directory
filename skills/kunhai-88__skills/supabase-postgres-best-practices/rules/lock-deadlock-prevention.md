---
title: 用一致加锁顺序预防死锁
impact: MEDIUM-HIGH
impactDescription: 消除死锁、提升可靠性
tags: deadlocks, locking, transactions, ordering
---

## 用一致加锁顺序预防死锁

事务按不同顺序加锁会导致死锁。始终按**同一顺序**获取锁。

**错误（顺序不一致）：**

```sql
-- 事务 A 先锁 id=1 再锁 id=2
-- 事务 B 先锁 id=2 再锁 id=1
-- 互相等待 → 死锁
```

**正确（先按固定顺序加锁）：**

```sql
begin;
select * from accounts where id in (1, 2) order by id for update;

update accounts set balance = balance - 100 where id = 1;
update accounts set balance = balance + 100 where id = 2;
commit;
```

或单条语句原子更新：

```sql
update accounts
set balance = balance + case id when 1 then -100 when 2 then 100 end
where id in (1, 2);
```

排查：`pg_stat_database.deadlocks`、`log_lock_waits`、`deadlock_timeout`。

参考：[Deadlocks](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-DEADLOCKS)
