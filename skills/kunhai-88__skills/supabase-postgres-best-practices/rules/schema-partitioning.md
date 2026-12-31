---
title: 大表分区提升性能
impact: MEDIUM-HIGH
impactDescription: 查询与维护可快 5–20 倍
tags: partitioning, large-tables, time-series, performance
---

## 大表分区

分区将大表拆成多张子表，改善查询与 VACUUM 等维护。

**错误（单表巨量行）：**

```sql
create table events (id bigint, created_at timestamptz, data jsonb);
-- 5 亿行，查询、vacuum 都慢
```

**正确（按时间范围分区）：**

```sql
create table events (
  id bigint generated always as identity,
  created_at timestamptz not null,
  data jsonb
) partition by range (created_at);

create table events_2024_01 partition of events for values from ('2024-01-01') to ('2024-02-01');
create table events_2024_02 partition of events for values from ('2024-02-01') to ('2024-03-01');
```

查询只扫相关分区；删旧数据直接 `drop table events_2023_01`，比 DELETE 快得多。

**何时分区：** 表 > 约 1 亿行、时序且按时间查、需高效删旧数据。

参考：[Table Partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html)
