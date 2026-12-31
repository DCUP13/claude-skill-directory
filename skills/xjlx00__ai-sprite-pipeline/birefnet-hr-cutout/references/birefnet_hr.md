# BiRefNet-HR 的选择与参数

BiRefNet-HR 适合轮廓清楚的实体角色。透明烟雾、玻璃这类需要连续半透明的素材，请另外比较 HR-matting 等抠图模型，不要把两套权重混称为 HR。

## 依据

| 来源 | 采纳的结论 |
|---|---|
| [BiRefNet-HR 模型卡](https://huggingface.co/ZhengPeng7/BiRefNet_HR) | 按 2048 训练，模型卡的对照显示降到 1024 会损失边界指标；官方推理示例用 FP16。因此固定 2048／FP16。官方的显存数字不能直接当作你机器的实测。 |
| [BiRefNet 官方实现](https://github.com/ZhengPeng7/BiRefNet) | General-HR 和 HR-matting 用途不同；保留原始软遮罩，按原画布回映。模型逐图推理，本身不保证视频时序稳定，所以需要后处理里的 Alpha 稳定。 |
| [ComfyUI-RMBG](https://github.com/1038lab/ComfyUI-RMBG) | 提供 `BiRefNetRMBG` 节点；HR 模型在节点里固定 2048 并以半精度运行。以本机节点实际的输入参数为准，不要把新版本才有的选项硬传给旧节点。 |
| [ComfyUI_BiRefNet_ll](https://github.com/lldacing/ComfyUI_BiRefNet_ll) | 交叉核对 General-HR 与 Matting-HR 的分类、模型路径和预处理。 |
| [ComfyUI-RemoveBackground_SET](https://github.com/set-soft/ComfyUI-RemoveBackground_SET) | 参考它对静态图和视频分别处理、RGB 与遮罩独立通路的做法：保持帧序和透明度，不经过有损视频中转。 |
| [Fast foreground estimation](https://github.com/Photoroom/fast-foreground-estimation)、[BiRefNet 前景处理代码](https://github.com/ZhengPeng7/BiRefNet/blob/main/image_proc.py) | Alpha 正确时边缘仍可能带背景色，需要单独估计前景 RGB；这种估计不等于“RGB 乘 Alpha”。ComfyUI 节点同名的 `refine_foreground` 实际会把 RGB 乘暗，所以关闭，改在后处理里做受局部前景约束的去色溢和 blur-fusion 前景估计。 |
| [BiRefNet issue #226](https://github.com/ZhengPeng7/BiRefNet/issues/226)、[ComfyUI-RMBG issue #185](https://github.com/1038lab/ComfyUI-RMBG/issues/185) | 性能和节点副作用随版本变化；每个任务记录模型 SHA、工作流和逐帧回执，便于复现，不在任务里自动升级节点。 |

## ComfyUI 工作流

[API 工作流](birefnet_hr_api.json)：`LoadImage → BiRefNetRMBG（BiRefNet-HR）→ SaveImage`。参数：`sensitivity=1`、`mask_offset=-1`（对原生遮罩做一次 3×3 最小值滤波，向内收 1 像素）、`mask_blur=0`、`refine_foreground=false`、`background=Alpha`。

`infer` 会先查询节点的输入定义，确认 `BiRefNet-HR` 在可选模型里、各数值参数在节点允许的范围内，再检查权重文件存在并记录它的 SHA。文件存在不等于节点实际加载的是它，两者都要对。

[可视工作流](birefnet_hr_comfyui.json) 可以直接拖进 ComfyUI 看单帧模型结果和遮罩。它只是模型这一步；完整动画的裁剪恢复、补漏、光流稳定和去色溢都在 `scripts/` 里，不要把可视工作流的输出当成完整成品。

## 流程

1. 原片解码为 PNG，记录真实的逐帧时长。同一动画统一裁剪、用背景色补方形，原像素不变；拿不准裁剪框就用全画布。
2. 逐帧送 ComfyUI 推理。
3. 恢复原画布，只取模型的 Alpha，RGB 用原片；逐像素核对模型没有改动 RGB（`refine_foreground=false` 时应该完全一致）。
4. 背景补漏、Alpha 稳定（含 HR 的细节保护引导精修）、去色溢，细节见 [workflow.md](workflow.md)。
5. 输出 PNG 和无损 WebP，校验可见 RGB、全部 Alpha、帧序和显示时长。

一帧一帧串行推理。不要为了省显存自动降低分辨率或精度，也不要把输出放大来冒充 HR 推理，更不要悄悄换成 HR-matting、ToonOut 等其他模型。
