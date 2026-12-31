---
title: 用 tsvector 做全文检索
impact: MEDIUM
impactDescription: 比 LIKE 快约 100 倍，支持排序
tags: full-text-search, tsvector, gin, search
---

## 用 tsvector 做全文检索

`LIKE '%x%'` 无法走索引。tsvector + GIN 全文检索可快几个数量级。

**错误（LIKE）：**

```sql
select * from articles where content like '%postgresql%';
select * from articles where lower(content) like '%postgresql%';
```

**正确（tsvector + GIN）：**

```sql
alter table articles add column search_vector tsvector
  generated always as (to_tsvector('english', coalesce(title,'') || ' ' || coalesce(content,''))) stored;
create index articles_search_idx on articles using gin (search_vector);

select * from articles where search_vector @@ to_tsquery('english', 'postgresql & performance');
-- 带排序：ts_rank(search_vector, query)
```

多词：`&` 与、`|` 或、`post:*` 前缀。

参考：[Full Text Search](https://supabase.com/docs/guides/database/full-text-search)
