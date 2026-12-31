---
name: parameters
description: Zod schema 可参数化视频
metadata:
  tags: parameters, zod
---

# 可参数化视频

用 Zod schema 定义 `inputProps`，在 `Composition` 的 `schema` 中注册，实现类型安全与 CLI/API 传参。结合 `calculateMetadata` 做动态时长与 props。
