---
title: 高性能动画（Reanimated）
impact: MEDIUM
tags: reanimated, animations, worklets, ui-thread
---

# 高性能动画：Reanimated + InteractionManager

用 React Native Reanimated 与 InteractionManager 实现 60+ FPS 流畅动画。

## 错误（JS 线程，易被阻塞）

```jsx
const opacity = useRef(new Animated.Value(0)).current;
Animated.timing(opacity, { toValue: 1 }).start();
```

## 正确（UI 线程，JS 忙时也流畅）

```jsx
const opacity = useSharedValue(0);
const style = useAnimatedStyle(() => ({ opacity: opacity.value }));
opacity.value = withTiming(1);
```

## 何时用

- 动画掉帧、卡顿
- 动画期间 UI 冻结
- 需要手势驱动动画
- 希望在重度 JS 工作时动画仍流畅

## 要点

- **UI 线程**：`useAnimatedStyle`、`useSharedValue`、`withTiming` / `withSpring`；动画跑在 UI 线程，不受 JS 阻塞。
- **InteractionManager**：`runAfterInteractions` 延后重计算，等动画/交互结束再执行。
- **react-native-worklets**：v4 用 `scheduleOnUI`、`scheduleOnRN` 替代 `runOnUI`、`runOnJS`。

## 注意

- 动画相关用 `useSharedValue`，不用 `useState`。
- 必须用 `Animated.View`、`Animated.Text` 等。
- worklet 内保持轻量，避免重计算。

参考：`js-measure-fps`、`js-concurrent-react`。
