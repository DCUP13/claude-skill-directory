---
title: 优化 RLS 策略性能
impact: HIGH
impactDescription: 正确写法可快 5–10 倍
tags: rls, performance, security, optimization
---

## 优化 RLS 策略性能

RLS 写得不好会严重拖慢查询。避免逐行调用函数，善用子查询与索引。

**错误（每行调 auth.uid()）：**

```sql
create policy orders_policy on orders using (auth.uid() = user_id);
-- 百万行 → auth.uid() 调用百万次
```

**正确（子查询缓存一次）：**

```sql
create policy orders_policy on orders using ((select auth.uid()) = user_id);
```

复杂判断用 `security definer` 函数封装，在策略里 `using ((select is_team_member(team_id)))` 等，避免逐行复杂逻辑。RLS 用到的列务必建索引。

参考：[RLS Performance](https://supabase.com/docs/guides/database/postgres/row-level-security#rls-performance-recommendations)
