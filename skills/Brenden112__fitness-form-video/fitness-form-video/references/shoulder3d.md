# 3D 肌肉与肩胛骨

后视角哑铃侧平举支持真人与数字人并排回放、竖屏肌束动画、无字方形特写和离线观察台。MoveKit 可用于核对动作变式和肌群标签。可驱动人体、骨骼和肌束来自本地渲染器，署名见 [3D 素材说明](../assets/shoulder3d/attribution.txt)。

## 从训练录像制作

1. 选同一组连续录像，固定后机位，画面能看清双侧肩、肘和髋。用 `scripts/analyze.py extract` 提取。例如 `python scripts/analyze.py extract "raise.mp4" "work/raise" --start 2 --seconds 6`。输出的帧号从 0 开始，按 30 fps 计。主流程的 `track.csv` 只跟一处特征，肩部 3D 需要自己的六点标注。
2. 复用该片段已核过的姿态关键点，或从网格帧标注双肩、肘、髋。在起点、抬起途中、顶点、下放途中和返回处至少各检查一帧。相邻标注超过 15 帧时，重点核对插值预览。快速变化或短暂停顿处加密，插值不能恢复被遮挡的关节。只保留能连续观察的范围。背面两侧以**画面左右**为准，从标注到成片保持一致。每次打开新片源都要重新标注。
3. 将 3D 标注另存为 `shoulder-pose.json`。顶层字段为 `"view": "back"` 和 `"keys"`，后者以提取后的帧号为键。每一帧记录六个 `[x, y]` 像素坐标。下面是单帧格式。用实际坐标替换，并在 `keys` 下添加其他帧。

```json
{
  "view": "back",
  "keys": {
    "0": {
      "shoulder_left": [225, 170],
      "shoulder_right": [415, 170],
      "elbow_left": [197, 300],
      "elbow_right": [443, 300],
      "hip_left": [260, 395],
      "hip_right": [380, 395]
    }
  }
}
```

4. 装好可选依赖后先出预览。查看带线的实拍、对应模型、左右是否错位及双方举落是否一致。若 `--crop L T R B` 用于聚焦主体，需保留双臂动作及六个标注在截取范围内。

```powershell
python -m pip install -r requirements-3d.txt
python scripts/shoulder3d.py preview work/raise work/raise/shoulder-pose.json work/raise/3d-preview.jpg
```

5. 确认后一键渲染。下面的 `--cycle 0 19 42` 是举例，换成实拍中一遍完整动作的起点、顶点和返回帧。观察台仅展示选中的那一次。整段视频覆盖第一帧至最后一帧的标注区间。

```powershell
python scripts/shoulder3d.py render work/raise work/raise/shoulder-pose.json work/raise/3d --cycle 0 19 42 --detail
```

| 产物 | 用途 |
| --- | --- |
| `shoulder-comparison.mp4` | 左实拍右模型。默认 0.5×，两个窗口共用同一时间线。 |
| `shoulder-model.mp4` | 1080×1920 肩背示意。默认依次引导看三角肌、斜方肌和肩胛骨。 |
| `shoulder-detail.mp4` | 加 `--detail` 导出 1080×1080 固定肩部特写，便于剪进其他教程。 |
| `shoulder-observer.html` | 加 `--cycle` 导出自带图片的离线 HTML，可滑动透视、逐帧查看并比较三条路径的长度变化。 |

成片为无声 H.264 MP4，工具会逐个完整解码。可将无字特写加入现有剪辑工程，沿用原成片的语速和字幕。需要单独做纠正成片时，继续使用 `scripts/produce.py` 与[通用制作流程](production.md)。

`--draft` 用于快速低分辨率试片。用 `--style muscle`、`--style trap` 或 `--style bone` 单独突出一层。用 `--speed 1` 导出原速。默认简体中文字幕，`--language en` 切换 MP4 和预览内模型标题。Windows 可使用已安装的 Noto Sans SC，也可通过 `FORM_FONT` 设定字体。需要 OpenGL 3.3 和 FFmpeg。已在 Windows 与 Intel UHD 630 验证。其他平台可用 `--backend egl` 测试兼容环境。渲染遇到显卡上下文问题，仍可做原有二维肌群示意。

## 无录像测试与解读

```powershell
python scripts/shoulder3d.py demo work/3d-demo --draft --detail --observe --language en
```

这条命令用合成关键点生成 3D 动画与观察台，可离线验证依赖、渲染和导出。导出目录内同名文件会保留，重复测试时使用新目录。

双侧三角肌与斜方肌共 28 个建模分区，各自以三维路径长短控制局部形变。这个分区数用于视觉表现。亮度、路径长度和厚度变化都属于模拟。录像提供上臂的画面方向及躯干摆动。肩胛骨、关节深度、肌束形变以及未跟踪的腕部采用模型设定。解释画面时用“模型中这一条路径变短”之类的描述。颜色表示观察重点，发力强度、肌电与激活顺序需要其他测量依据。

参考 [三角肌的解剖与功能分区](https://pmc.ncbi.nlm.nih.gov/articles/PMC3042752/) 和 [斜方肌与肩胛运动的综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC6849087/)。输出文件的元数据及观察台保留第三方素材原署名、许可链接和改动说明。公开分享剪辑片段时随片附上[署名](../assets/shoulder3d/attribution.txt)。
