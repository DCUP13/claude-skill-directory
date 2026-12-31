---
name: compositions
description: 定义合成、静态帧、文件夹、默认属性与动态元数据
metadata:
  tags: composition, still, folder, props, metadata
---

`<Composition>` 定义可渲染视频的组件、宽高、fps 与时长，通常放在 `src/Root.tsx`。

```tsx
import { Composition } from 'remotion';
import { MyComposition } from './MyComposition';

export const RemotionRoot = () => {
  return (
    <Composition
      id="MyComp"
      component={MyComposition}
      durationInFrames={150}
      fps={30}
      width={1920}
      height={1080}
    />
  );
};
```

## 默认属性

通过 `defaultProps` 提供初始值，须 JSON 可序列化（`Date`、`Map`、`Set`、`staticFile()` 支持）。

```tsx
<Composition
  id="MyComp"
  component={MyComposition}
  defaultProps={{ title: 'Hello' }}
  durationInFrames={150}
  fps={30}
  width={1920}
  height={1080}
/>
```

建议用 `type` 声明 props，以便 `defaultProps` 类型安全。

## 文件夹

用 `<Folder>` 在侧栏分组合成，名称仅含字母、数字、连字符。

## 静态帧

用 `<Still>` 做单帧图，无需 `durationInFrames` 或 `fps`。

## 动态元数据

用 `calculateMetadata` 根据数据动态设置尺寸、时长或 props，渲染前执行一次。可返回 `props`、`durationInFrames`、`width`、`height`、`fps` 等。

## 嵌套合成

在合成内再嵌合成时，用 `<Composition>` 配 `width`、`height` 指定尺寸。
