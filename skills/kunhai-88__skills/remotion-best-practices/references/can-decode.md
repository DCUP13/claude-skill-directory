---
name: can-decode
description: 检查视频是否可解码
metadata:
  tags: can-decode, video
---

# 可解码检查

用 `@remotion/media-utils` 的 `canDecode` 等检查视频格式是否支持，再决定渲染或降级，避免无头环境解码失败。
