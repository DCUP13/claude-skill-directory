---
title: 最小权限原则
impact: MEDIUM
impactDescription: 减小攻击面、便于审计
tags: privileges, security, roles, permissions
---

## 最小权限原则

只授予必要权限。应用绝不使用 superuser 连接。

**错误（权限过大）：**

```sql
grant all privileges on all tables in schema public to app_user;
-- SQL 注入即可 drop 全表
```

**正确（最小、具体授权）：**

```sql
create role app_readonly nologin;
grant usage on schema public to app_readonly;
grant select on public.products, public.categories to app_readonly;

create role app_writer nologin;
grant usage on schema public to app_writer;
grant select, insert, update on public.orders to app_writer;
grant usage on sequence orders_id_seq to app_writer;
-- 不授予 DELETE

create role app_user login password 'xxx';
grant app_writer to app_user;
```

可 `revoke all on schema public from public;` 等撤销默认公开权限。

参考：[Roles and Privileges](https://supabase.com/blog/postgres-roles-and-privileges)
