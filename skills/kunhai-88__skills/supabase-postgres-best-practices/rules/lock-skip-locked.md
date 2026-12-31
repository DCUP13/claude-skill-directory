---
title: 队列处理用 SKIP LOCKED 实现非阻塞
impact: MEDIUM-HIGH
impactDescription: 队列吞吐可提升约 10 倍
tags: skip-locked, queue, workers, concurrency
---

## 队列处理用 SKIP LOCKED

多 worker 抢任务时，`FOR UPDATE SKIP LOCKED` 跳过已锁行，各 worker 拿不同行，不互相等。

**错误（互相阻塞）：**

```sql
begin;
select * from jobs where status = 'pending' order by created_at limit 1 for update;
-- Worker 2 等 Worker 1 释放锁
```

**正确（SKIP LOCKED）：**

```sql
begin;
select * from jobs where status = 'pending' order by created_at limit 1 for update skip locked;
update jobs set status = 'processing' where id = $1;
commit;
```

原子「取件+更新」示例：

```sql
update jobs set status = 'processing', worker_id = $1, started_at = now()
where id = (select id from jobs where status = 'pending' order by created_at limit 1 for update skip locked)
returning *;
```

参考：[SELECT FOR UPDATE SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE)
