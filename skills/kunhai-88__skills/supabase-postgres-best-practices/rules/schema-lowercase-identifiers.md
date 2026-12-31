---
title: 标识符用小写
impact: MEDIUM
impactDescription: 避免与工具、ORM、AI 的兼容问题
tags: naming, identifiers, case-sensitivity, schema, conventions
---

## 标识符用小写

未加引号的标识符会被转成小写；带引号保留大小写，但以后都要加引号，工具、ORM、AI 易出问题。

**错误（混合大小写）：**

```sql
CREATE TABLE "Users" ("userId" bigint, "firstName" text);
SELECT "firstName" FROM "Users"; -- 必须一直加引号
SELECT firstName FROM Users;    -- ERROR
```

**正确（小写 snake_case）：**

```sql
create table users (user_id bigint, first_name text);
select first_name from users where user_id = 1;
```

ORM 生成 camelCase 时，尽量配置成 snake_case；已有混合大小写可建 VIEW 做兼容层。

参考：[Identifiers and Key Words](https://www.postgresql.org/docs/current/sql-syntax-lexical.html#SQL-SYNTAX-IDENTIFIERS)
