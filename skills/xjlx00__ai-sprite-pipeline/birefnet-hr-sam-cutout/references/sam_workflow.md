# SAM 变体：清单、算法与风险

本变体带着一份冻结的 HR 基线实现，只在 `hr_base.py` 恢复原画布之后插入 `sam_recovery.py` 和第二版的 `source_recovery.py`；默认抠图技能的文件不受影响。

## 清单

沿用默认技能的格式：`species_id`、`version`、`model_preset: birefnet_hr`、`sources`（每条含 `action`、`path`、`source_job_id`、`original_generation_prompt`、`source_background`、`background_repair_mode`、`loop`；`loop` 只对待命启用）。

可选的同源复用：

```json
{
  "reuse_hr_work": {
    "idle": "work/旧任务/processing"
  }
}
```

旧工作目录必须有同一动作的 input／output／submission、prepared、workflow 和 model_identity；输入 PNG、原片 SHA、补方形方式和 HR 节点参数都要相同。复用不代表重新跑了模型。

## SAM 主体参考（`sam_profile.json`）

- 正点：在 HR 高 Alpha（≥245）连通区域里取离轮廓最远的位置，再分散采样（默认 12 个点、间距 40 像素）。
- 框：包住 HR 以及与 HR 相接的非背景原片块，向外扩 24 像素。
- 负点：只取颜色确切等于背景、且离主体足够远的画布或框角位置。
- 候选筛选：先硬性要求 HR 覆盖率 ≥98.5%、同背景色误纳 ≤3%，再按模型分数、覆盖率和误纳排序。这些是选方案用的阈值，不是抠图准确率。
- 原版 SAM 补全：从 SAM 内部、HR 低 Alpha、颜色与背景可区分的 ≥32 像素连通块出发，作为有记录的回退路径保留。

## 原片描边补全（`source_profile.json`）

- 原片 Canny 边缘（阈值 20／50）经 3 像素闭合得到外轮廓。合格条件：可信 HR 覆盖率 ≥99.5%、面积不超过 SAM 的 1.15 倍、近背景误纳 ≤4%。SAM 不再作为补回范围的上限，只作一致性核对。
- 修复区域：HR Alpha < 128、在源轮廓内至少 2 像素，并且“离已有 HR 实体 ≥2 像素”或“源轮廓内距 ≥3 像素”。这样既能补深的缺块，也能补小的内部缺口，又不会去改整圈已有的软边。保留 ≥8 像素的连通块，向外扩 4 像素。
- Closed-Form（PyMatting）只在这个区域里提高 Alpha，外侧正确的 HR 不替换：源轮廓内 2 像素为可靠前景，轮廓外 2 像素为背景，其余由求解器估计。
- 孔洞：用未闭合处理的 Canny 内环，必须在主体内、有强描边、内芯接近背景色、且不属于可信 HR。内芯用 RGB 最大差的中位数 ≤3、90 分位 ≤6 来容忍压缩噪声；最小轮廓 5 像素，小洞用十字腐蚀保住内芯；外圈颜色差 ≥35 的比例至少 60%。只有内环里可靠的背景色范围标成背景、不补回。没有描边或与身体完全同色的空隙，这套规则保证不了。

`prepare` 冻结两个配置的 SHA 和补全代码的 SHA；已登记但文件缺失会直接失败，不会悄悄退回旧方法。

## 风险

- SAM 也可能漏掉细薄结构，或者把真实的空隙包进去。
- 逐帧候选切换或恢复开关的变化可能导致闪烁。
- 背景和身体颜色完全相同时证据不足。
- 不能凭单一指标宣布整段合格，必须看图、整段播放。

## 参考

- [segment-anything](https://github.com/facebookresearch/segment-anything)：点／框提示分割；自动选点和融合方式是本变体自己的试验。
- [BiRefNet issue #17](https://github.com/ZhengPeng7/BiRefNet/issues/17)：类似的漫画主体漏抠问题，不构成现成修复。
- [PyMatting Alpha API](https://pymatting.github.io/alpha.html)：局部 Closed-Form trimap 求解。
- [carve](https://github.com/ColinJoyL/carve)：SAM 与 matting 组合方式的参考，未沿用其质量或速度声明。
