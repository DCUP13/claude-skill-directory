---
name: assets
description: 在 Remotion 中导入图片、视频、音频、字体
metadata:
  tags: assets, staticFile, images, fonts, public
---

# 在 Remotion 中导入资源

## 放置位置

资源放在项目根目录的 `public/` 下。

## 使用 staticFile()

**必须**用 `staticFile()` 引用 `public/` 中的文件：

```tsx
import { Img, staticFile } from 'remotion';

<Img src={staticFile('image.png')} />
```

部署到子路径时，`staticFile` 会生成正确的编码 URL。

## 组件用法

**图片：** `<Img src={staticFile('...')} />`  
**视频：** `<Video src={staticFile('...')} />`（`@remotion/media`）  
**音频：** `<Audio src={staticFile('...')} />`  
**字体：** `FontFace` + `url(${staticFile('font.woff2')})`，`load()` 后 `document.fonts.add`。

## 远程 URL

远程地址可直接用，不必 `staticFile()`。

## 注意

- `<Img>`、`<Video>`、`<Audio>` 会等资源加载完成再渲染。
- 文件名中的 `#`、`?`、`&` 会自动编码。
