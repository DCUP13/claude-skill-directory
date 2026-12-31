---
title: 用 Advisory Lock 做应用级加锁
impact: MEDIUM
impactDescription: 无需锁行即可协调
tags: advisory-locks, coordination, application-locks
---

## 用 Advisory Lock 做应用级加锁

Advisory lock 用于应用层协调，不依赖表行。

**错误（造行专门用来锁）：**

```sql
create table resource_locks ( resource_name text primary key );
insert into resource_locks values ('report_generator');
select * from resource_locks where resource_name = 'report_generator' for update;
```

**正确（advisory）：**

```sql
-- 会话级，断开或 unlock 释放
select pg_advisory_lock(hashtext('report_generator'));
-- ... 独占工作 ...
select pg_advisory_unlock(hashtext('report_generator'));

-- 事务级，commit/rollback 自动释放
begin;
select pg_advisory_xact_lock(hashtext('daily_report'));
-- ... 工作 ...
commit;
```

非阻塞：`pg_try_advisory_lock` 立即返回 true/false，不等待。

参考：[Advisory Locks](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)
