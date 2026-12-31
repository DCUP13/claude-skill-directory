---
title: 高阶列表（FlatList / FlashList）
impact: CRITICAL
tags: lists, flatlist, flashlist, scrollview, virtualization
---

# 高阶列表：用 FlatList / FlashList 替代 ScrollView

大列表用 FlatList 或 FlashList 做虚拟化，替代 ScrollView。

## 错误

```jsx
<ScrollView>
  {items.map((item) => <Item key={item.id} {...item} />)}
</ScrollView>
```

## 正确

```jsx
<FlashList
  data={items}
  keyExtractor={(item) => item.id}
  renderItem={({ item }) => <Item {...item} />}
  estimatedItemSize={50}
/>
```

## 何时用

- 列表超过 10–20 项
- 滚动卡顿、掉帧
- 加载列表时界面卡死
- 长列表内存占用高

## 步骤摘要

1. **发现问题**：ScrollView 一次性渲染全部，项多时掉帧、卡顿。
2. **改用 FlatList**：只渲染可见 + buffer，减少 DOM 数量。
3. **固定高度时加 `getItemLayout`**：跳过测量，进一步优化。
4. **优先 FlashList**：`@shopify/flash-list`，回收视图，比 FlatList 更省内存、更滑。

## 性能对比（约 5000 项）

| 组件 | 加载 | 滚动 FPS | 内存 |
|------|------|----------|------|
| ScrollView | 1–3s 卡顿 | &lt;30 | 高 |
| FlatList | ~100ms | ~45 | 中 |
| FlashList | ~50ms | ~54 | 低 |

## 注意

- `renderItem` 用 `useCallback` 或外提，避免内联导致重渲染。
- 用稳定 `keyExtractor`（id），慎用 index。
- FlashList 务必设 `estimatedItemSize`。

参考：`js-profile-react`、`js-measure-fps`。
