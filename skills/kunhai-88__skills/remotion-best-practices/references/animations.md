---
name: animations
description: Remotion 基础动画
metadata:
  tags: animations, transitions, frames, useCurrentFrame
---

所有动画必须由 `useCurrentFrame()` 驱动。用秒数乘以 `useVideoConfig().fps` 换算帧。

```tsx
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { interpolate } from 'remotion';

export const FadeIn = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const opacity = interpolate(frame, [0, 2 * fps], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return <div style={{ opacity }}>Hello World!</div>;
};
```

禁止使用 CSS `transition` / `animation`，禁止使用 Tailwind 动画类名，否则渲染不正确。
