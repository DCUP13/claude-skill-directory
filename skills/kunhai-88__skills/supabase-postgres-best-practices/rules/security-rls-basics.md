---
title: 多租户数据启用行级安全（RLS）
impact: CRITICAL
impactDescription: 数据库级租户隔离，避免数据泄露
tags: rls, row-level-security, multi-tenant, security
---

## 多租户数据启用行级安全（RLS）

行级安全（RLS）在数据库层限制访问，确保用户只能看到自己的数据。

**错误（仅应用层过滤）：**

```sql
select * from orders where user_id = $current_user_id;

-- 一旦有漏洞或绕过，全表暴露
select * from orders; -- 返回所有订单！
```

**正确（数据库强制 RLS）：**

```sql
alter table orders enable row level security;

create policy orders_user_policy on orders
 for all
 using (user_id = current_setting('app.current_user_id')::bigint);

alter table orders force row level security;

set app.current_user_id = '123';
select * from orders; -- 仅返回 user 123 的订单
```

针对已认证角色：

```sql
create policy orders_user_policy on orders
 for all
 to authenticated
 using (user_id = auth.uid());
```

参考：[Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security)
