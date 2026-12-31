---
title: 设置合理的连接上限
impact: CRITICAL
impactDescription: 避免内存耗尽、崩溃
tags: connections, max-connections, limits, stability
---

## 设置合理的连接上限

连接过多会占满内存、拖垮性能。按资源设定上限。

**错误（无上限或过高）：**

```sql
show max_connections; -- 如 500，4GB 机器过高

-- 每连接约 1–3MB，500×2MB ≈ 1GB 仅连接，易 OOM
```

**正确（按资源计算）：**

```sql
-- 粗略：max_connections = (RAM_MB / 5) - 预留
-- 4GB 机器建议 100–200

alter system set max_connections = 100;
alter system set work_mem = '8MB';
-- work_mem × max_connections 不超过 RAM 约 25%
```

监控：`select count(*), state from pg_stat_activity group by state;`

参考：[Database Connections](https://supabase.com/docs/guides/platform/performance#connection-management)
