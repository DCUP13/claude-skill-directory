---
name: timing
description: Remotion 插值曲线：线性、缓动、弹簧
metadata:
  tags: spring, bounce, easing, interpolation
---

# 插值与弹簧

## 线性插值

```ts
import { interpolate } from 'remotion';

const opacity = interpolate(frame, [0, 100], [0, 1]);

// 限制在 [0,1]
const opacityClamped = interpolate(frame, [0, 100], [0, 1], {
  extrapolateRight: 'clamp',
  extrapolateLeft: 'clamp',
});
```

## 弹簧 spring()

```ts
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';

const frame = useCurrentFrame();
const { fps } = useVideoConfig();

const scale = spring({ frame, fps });
```

常用配置：`{ damping: 200 }` 无回弹；`{ damping: 20, stiffness: 200 }` 干脆；`{ damping: 8 }` 弹性。可用 `delay`、`durationInFrames`。`spring` 输出 0–1，可再 `interpolate` 到任意范围。

## 缓动 Easing

```ts
import { interpolate, Easing } from 'remotion';

const v = interpolate(frame, [0, 100], [0, 1], {
  easing: Easing.inOut(Easing.quad),
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
});
```

`Easing.in` / `out` / `inOut` 与 `quad`、`sin`、`exp`、`circle` 组合；也支持 `Easing.bezier(...)`。
