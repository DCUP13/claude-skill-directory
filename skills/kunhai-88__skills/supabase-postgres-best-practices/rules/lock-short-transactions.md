---
title: 保持事务尽量短以减少锁竞争
impact: MEDIUM-HIGH
impactDescription: 3–5 倍吞吐、更少死锁
tags: transactions, locking, contention, performance
---

## 保持事务尽量短

长事务持锁时间长，阻塞其他查询。事务内只做必要的 DB 操作。

**错误（事务内调外部 API）：**

```sql
begin;
select * from orders where id = 1 for update;
-- 应用调支付 API 2–5 秒，其他会话被阻塞
update orders set status = 'paid' where id = 1;
commit;
```

**正确（外部调用在事务外）：**

```sql
-- 先调 API，再开事务更新
-- response = await paymentAPI.charge(...)
begin;
update orders set status = 'paid', payment_id = $1
where id = $2 and status = 'pending' returning *;
commit;
```

可用 `statement_timeout` 限制单条语句执行时间；`set local statement_timeout = '5s'` 仅当前事务。

参考：[Transaction Management](https://www.postgresql.org/docs/current/tutorial-transactions.html)
