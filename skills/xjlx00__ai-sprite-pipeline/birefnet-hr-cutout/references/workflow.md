# 流程、清单与背景算法

处理顺序：**模型结果 → 原生收边 1 像素 → 背景补漏 → Alpha 稳定 → 去色溢**。所有可调数值只在 [profile.json](profile.json) 里维护，`prepare` 会把它连同 ComfyUI 工作流一起冻结到任务目录，之后改 profile 不影响已经开始的任务。

## 来源清单

`prepare --manifest` 读取的 JSON：

```json
{
  "species_id": "47",
  "version": "720P_灰底",
  "sources": [{
    "action": "idle",
    "path": "work/c47/generation/idle/xxx/background.webp",
    "source_job_id": null,
    "original_generation_prompt": null,
    "source_background": "#C6C6C6",
    "background_repair_mode": "auto",
    "loop": false
  }]
}
```

| 字段 | 说明 |
|---|---|
| `species_id` | 角色编号（正整数），用来给成品命名：`<编号>号_<动作>_<版本说明>.webp` |
| `version` | 版本说明，不能含路径符号 |
| `sources[].action` | `idle`／`attack`／`hit`／`faint`／`cast`，同一清单里不重复 |
| `sources[].path` | 带背景的原片（WebP 动画，或单帧图片）。同一清单里所有原片尺寸要一致 |
| `source_job_id`、`original_generation_prompt` | 可选，只作记录 |
| `source_background` | 可选，生成时用的背景色，只作记录；实际背景色从原片边缘估计 |
| `background_repair_mode` | `auto`（推荐）或明确指定 `gray`／`gray_blue`／`gray_purple`／`gray_cyan`／`white`／`black`／`green`／`red`／`magenta`／`none`；指定颜色与实际背景冲突会报错 |
| `loop` | 只有明确循环的 `idle` 可以设 `true`；当前默认参数不做首尾融合，设了也只记录 |
| `repair_trimap_paths` | 可选，逐帧标注，见下文 |
| `crop_box` | 可选，`[x0, y0, x1, y1]`，手动指定统一裁剪框；不给就用全画布 |

`prepare` 把同一动画统一裁剪后用背景色补成方形（边长取 `square_multiple` 的倍数）再送模型，`finish` 再按原坐标恢复到原画布。裁剪不会改动任何原像素。

## 背景补漏

模型偶尔会把封闭的缝隙（比如腿和身体之间）当成前景。补漏只**降低** Alpha，按实际背景色选算法：

- **灰、白、黑**（中性）：背景各通道差不超过 12；亮度 ≤40 判黑、≥220 判白，其余为灰。与背景的最大通道差在 3～14 之间给出软置信。只在模型 Alpha < 0.98、颜色接近背景的候选区里找连通分量，分量里必须有 Alpha ≤ 0.2 的背景“种子”；种子可以在封闭的洞里，不要求连到画布外。模型认为不透明的主体不会因为颜色像背景就被抹掉——这类像素保留，并在回执的 `neutral_opaque_background_like_pixels_preserved` 里计数（计数不等于确认漏抠）。
- **灰蓝 `#9AA4B2`、灰紫 `#A79BB0`、灰青 `#8DA6A3`**（低饱和）：实际边缘颜色接近调色板里某一色时识别（最大通道差 ≤10、饱和度 0.06～0.30、色相偏差 ≤25°）；先对每个候选分别检查色相和距离，再在合格的里面取最近的。纯灰优先走中性分支；其他蓝、紫、青色不会自动当成已支持。补漏的软置信区间为 3～18，同样要求背景种子、只改 Alpha < 0.98 的候选；不透明的同色区域保留，计数记在 `muted_opaque_background_like_pixels_preserved`。
- **红、绿、品红**（高饱和，只为处理旧原片）：用色相、饱和度、颜色超量和实际 RGB 距离联合补漏，封闭的洞不必连到画布外。角色本身含背景同色时，用 `none` 或逐帧标注保护，不要直接全图删除。
- **`none`**：关闭自动补漏和彩色不透明边带修正，只保留显式标注和普通软边去色溢。

## Alpha 稳定

只做一次：用原片的双向光流对齐相邻帧，在前后一致、颜色相近的地方修正软边的 Alpha 跳动。零 Alpha 的洞和显式标注不会被改。BiRefNet-HR 还会在补漏后的 Alpha 上做一次细节保护的引导精修：按原片 RGB 局部引导，保护细脊及其邻域、深处的不透明主体、透明洞和标注，只允许软边有限变化。

## 去色溢

只改半透明边缘的 RGB，Alpha 不动：

- 彩色背景：局部背景投影，外加距外边界 4 像素以内、被模型判成不透明的染色边带修正（用 12 像素内干净前景的颜色）。只在补漏模式有效、角色没有背景同色时启用。
- 中性和低饱和背景：用真实背景色和附近可靠前景的混色方向修正软边，减少灰边、白边、黑边，不会按色相替换不透明部分。
- 中性背景下，主体内部离边缘较远、Alpha 足够可信的像素（比如眼白）恢复原片颜色，避免被误当成混色改掉（`interior_rgb_guard`）。
- 最后用 BiRefNet／Photoroom 的 CPU blur-fusion 前景估计做有限混合（见 `scripts/refinement.py`），不调用 GPU。ComfyUI 节点自带的 `refine_foreground` 保持关闭——它会把 RGB 乘暗。
- 缺少可靠参照时保留原色，不保证所有残边都能清掉。

背景补漏的思路参考了 [PyMatting](https://pymatting.github.io/) 对前景／背景／未知区的划分，但这里是本地的保守实现，没有调用 PyMatting 求解器。

## 逐帧标注（trimap）

自动流程分不清的封闭孔洞，可以在 source 里提供 `repair_trimap_paths`：数组长度等于原片帧数，每项是原画布大小的 L 模式 PNG 路径或 `null`。像素 0 表示明确背景，128 表示交给自动流程，255 表示保护前景。

`prepare` 会复制每张标注并记录 SHA，`finish` 只用冻结的副本。背景标注把 Alpha 置 0；前景标注保留模型 Alpha 和原片 RGB；两者都不会被后续的 Alpha 稳定覆盖。不要把同一张固定的孔洞标注套到会移动的角色的所有帧上。标注代表你确认过的内容，不能因为颜色相同就自动生成。

## ComfyUI 中间图的清理

每帧的模型 PNG 下载到任务目录后，先检查长度、PNG 完整性、尺寸和 SHA，保存成功回执，然后删除 ComfyUI `output/cutout_tool/` 里字节一致的那一份。清理只针对本机服务、`cutout_tool` 子目录、本任务唯一的文件名前缀和回执里记录的确切文件；路径越界、符号链接或 SHA 不一致都不会删。

清不掉时（远程服务、路径不对、文件被占用）只警告，并在 `submission.json` 的 `comfy_cleanup` 里记 `pending` 和原因，推理结果照常使用；重跑同一条 `infer` 会重试清理，不重新提交已成功的帧。不设 `COMFYUI_ROOT`／`--comfy-output-dir` 时不登记清理，ComfyUI 里的文件原样保留。ComfyUI 改过输出目录的，用 `--comfy-output-dir` 传实际目录。

## 回执

`processing.json` 记录：原片和每阶段 PNG 的 SHA、`prompt_id`、实际背景模式（`none` 不会写成执行了补漏）、补漏改动像素数、Alpha 稳定改动像素数、去色溢改动像素数、保留的同色不透明像素数、编码后的帧数和时长，以及 profile 与工作流的 SHA。`technical_pass` 只代表技术核对通过，`visual_acceptance` 始终是 `pending_user`。
