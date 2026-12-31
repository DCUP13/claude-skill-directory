---
title: 选用合适的数据类型
impact: HIGH
impactDescription: 可省约 50% 存储、加速比较
tags: data-types, schema, storage, performance
---

## 选用合适的数据类型

选对类型可减存储、提升查询、避免溢出与精度问题。

**错误：**

```sql
create table users (
 id int,                    -- 约 21 亿即溢出
 email varchar(255),        -- 不必限制长度
 created_at timestamp,      -- 无时区
 is_active varchar(5),      -- 用字符串表布尔
 price varchar(20)          -- 金额用字符串
);
```

**正确：**

```sql
create table users (
 id bigint generated always as identity primary key,
 email text,
 created_at timestamptz,
 is_active boolean default true,
 price numeric(10,2)
);
```

**建议**：ID 用 `bigint`；字符串用 `text`，除非要约束再用 `varchar(n)`；时间用 `timestamptz`；金额用 `numeric`，不用 `float`。

参考：[Data Types](https://www.postgresql.org/docs/current/datatype.html)
