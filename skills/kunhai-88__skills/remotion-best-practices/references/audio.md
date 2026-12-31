---
name: audio
description: 音频导入、修剪、音量、速度、音调
metadata:
  tags: audio, sound
---

# 音频

用 `<Audio>` 嵌入音频，`src` 来自 `staticFile()` 或远程 URL。支持 `volume`、`playbackRate`、`startFrom`、`endAt` 等。获取时长用 `getAudioDurationInSeconds`。
