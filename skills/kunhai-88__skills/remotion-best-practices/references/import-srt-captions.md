---
name: import-srt-captions
description: 导入 .srt 字幕
metadata:
  tags: srt, captions
---

# 导入 SRT 字幕

解析 `.srt` 或类似格式，得到时间轴与文本；用 `useCurrentFrame`、`fps` 匹配当前句。再结合 `display-captions` 渲染。也可用 `transcribe-captions` 从音频生成。
