---
title: 用 VACUUM 与 ANALYZE 维护统计信息
impact: MEDIUM
impactDescription: 统计准确可带来 2–10 倍更好的执行计划
tags: vacuum, analyze, statistics, maintenance, autovacuum
---

## 用 VACUUM 与 ANALYZE 维护统计

统计过旧会导致规划器选错计划。VACUUM 回收空间，ANALYZE 更新统计。

**正确做法：**

```sql
-- 大批量变更后手动 ANALYZE
analyze orders;
analyze orders (status, created_at);

-- 查看最近 analyze/vacuum 时间
select relname, last_analyze, last_autoanalyze, last_vacuum, last_autovacuum
from pg_stat_user_tables order by last_analyze nulls first;
```

高写入表可调 autovacuum：

```sql
alter table orders set (
  autovacuum_vacuum_scale_factor = 0.05,
  autovacuum_analyze_scale_factor = 0.02
);
```

参考：[VACUUM](https://supabase.com/docs/guides/database/database-size#vacuum-operations)
