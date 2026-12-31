---
name: measuring-dom-nodes
description: 测量 DOM 元素尺寸
metadata:
  tags: measuring, dom
---

# 测量 DOM

用 `ref` + `getBoundingClientRect`、`ResizeObserver` 等测量 DOM 宽高，用于布局或 `calculateMetadata`。注意运行环境（Node/浏览器）兼容性。
