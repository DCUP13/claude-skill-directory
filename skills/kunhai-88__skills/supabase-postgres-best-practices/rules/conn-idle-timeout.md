---
title: 配置空闲连接超时
impact: HIGH
impactDescription: 回收 30–50% 空闲连接槽
tags: connections, timeout, idle, resource-management
---

## 配置空闲连接超时

空闲连接占用资源。配置超时后自动回收。

**错误（连接长期占用）：**

```sql
show idle_in_transaction_session_timeout; -- 0（未设置）

-- 事务内空闲数小时仍占用、持锁
select pid, state, state_change, query from pg_stat_activity
where state = 'idle in transaction';
```

**正确（自动清理）：**

```sql
-- 事务内空闲超 30 秒即终止
alter system set idle_in_transaction_session_timeout = '30s';

-- 完全空闲超 10 分钟终止
alter system set idle_session_timeout = '10min';

select pg_reload_conf();
```

使用连接池时，在池化层配置，例如 PgBouncer：`server_idle_timeout`、`client_idle_timeout`。

参考：[Connection Timeouts](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-IDLE-IN-TRANSACTION-SESSION-TIMEOUT)
