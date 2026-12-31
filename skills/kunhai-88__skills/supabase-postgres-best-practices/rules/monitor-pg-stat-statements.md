---
title: 启用 pg_stat_statements 做查询分析
impact: LOW-MEDIUM
impactDescription: 找出最耗资源的查询
tags: pg-stat-statements, monitoring, statistics, performance
---

## 启用 pg_stat_statements

`pg_stat_statements` 记录所有查询的执行统计，用于找出慢查询、高频查询。

**正确用法：**

```sql
create extension if not exists pg_stat_statements;

-- 按总耗时排序
select calls, round(total_exec_time::numeric,2) as total_ms, round(mean_exec_time::numeric,2) as mean_ms, query
from pg_stat_statements order by total_exec_time desc limit 10;

-- 按调用次数
select calls, query from pg_stat_statements order by calls desc limit 10;

-- 平均 >100ms 的查询
select query, mean_exec_time, calls from pg_stat_statements where mean_exec_time > 100 order by mean_exec_time desc;
```

优化后可 `select pg_stat_statements_reset();` 重置统计。

参考：[pg_stat_statements](https://supabase.com/docs/guides/database/extensions/pg_stat_statements)
