---
title: 批量 INSERT 与 COPY
impact: MEDIUM
impactDescription: 批量插入可快 10–50 倍
tags: batch, insert, bulk, performance, copy
---

## 批量 INSERT 与 COPY

单条 INSERT 开销大。应合并多行成一条语句，或使用 COPY。

**错误（逐条插入）：**

```sql
insert into events (user_id, action) values (1, 'click');
insert into events (user_id, action) values (1, 'view');
-- ... 上千条

-- 1000 条 = 1000 次往返 = 慢
```

**正确（批量插入）：**

```sql
insert into events (user_id, action) values
 (1, 'click'),
 (1, 'view'),
 (2, 'click'),
 -- 每批约 1000 行
 (999, 'view');
```

大批量导入用 COPY：

```sql
copy events (user_id, action, created_at)
from '/path/to/data.csv' with (format csv, header true);

-- 或应用通过 stdin 流式 COPY
copy events (user_id, action) from stdin with (format csv);
```

参考：[COPY](https://www.postgresql.org/docs/current/sql-copy.html)
