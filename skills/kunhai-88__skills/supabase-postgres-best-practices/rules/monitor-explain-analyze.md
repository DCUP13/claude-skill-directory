---
title: 用 EXPLAIN ANALYZE 诊断慢查询
impact: LOW-MEDIUM
impactDescription: 精确定位瓶颈
tags: explain, analyze, diagnostics, query-plan
---

## 用 EXPLAIN ANALYZE 诊断慢查询

`EXPLAIN ANALYZE` 会执行查询并给出实际耗时，便于定位真实瓶颈。

**错误（凭感觉猜）：**

```sql
select * from orders where customer_id = 123 and status = 'pending';
-- 慢，但不知道缺索引还是别的
```

**正确（EXPLAIN ANALYZE）：**

```sql
explain (analyze, buffers, format text)
select * from orders where customer_id = 123 and status = 'pending';
```

关注：`Seq Scan` 大表 → 缺索引；`Rows Removed by Filter` 大 → 选择性差或缺索引；`Buffers: read >> hit` → 未缓存；`Sort Method: external merge` → `work_mem` 偏小。

参考：[EXPLAIN](https://supabase.com/docs/guides/database/inspect)
