---
title: 选择合适的主键策略
impact: HIGH
impactDescription: 更好局部性、减少碎片
tags: primary-key, identity, uuid, serial, schema
---

## 选择合适的主键策略

主键选择影响插入性能、索引体积与复制效率。

**错误：**

```sql
create table users ( id serial primary key ); -- 可用，但更推荐 IDENTITY

create table orders (
 id uuid default gen_random_uuid() primary key -- UUIDv4 随机，导致索引碎片
);
```

**正确：**

```sql
create table users (
 id bigint generated always as identity primary key
);

-- 分布式需 UUID 时，用 UUIDv7（时间有序）
-- create extension pg_uuidv7;
create table orders (
 id uuid default uuid_generate_v7() primary key
);

create table events (
 id text default concat(
   to_char(now() at time zone 'utc', 'YYYYMMDDHH24MISSMS'),
   gen_random_uuid()::text
 ) primary key
);
```

**建议：** 单库用 `bigint identity`；分布式/对外 ID 用 UUIDv7 或 ULID；避免大表用随机 UUIDv4 作主键。

参考：[Identity Columns](https://www.postgresql.org/docs/current/sql-createtable.html#SQL-CREATETABLE-PARMS-GENERATED-IDENTITY)
