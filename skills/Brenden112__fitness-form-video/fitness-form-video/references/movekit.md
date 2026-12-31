# MoveKit 动作库与选题台

在含 SKILL.md 的目录下运行。命令只使用 Python 3.11+ 标准库和内置快照，支持中文、英文、别名、ID 与 slug。渲染视频沿用[制作流程](production.md)的环境。PowerShell 重定向中文时优先用脚本的 `--out`。

## 尚未拍摄

根据器械、目标和受众筛选，给出可拍的标题、机位、重点镜头、复拍办法。只要选题时直接交付文字。需要互动选题或批量浏览时运行 studio，返回新 HTML 文件的链接。页面本地运行，外部链接仅在点击时联网。

```powershell
python -B scripts/movekit.py search --equipment 哑铃 --muscle 肩部 --difficulty 初级
python -B scripts/movekit.py brief 114
python -B scripts/movekit.py compare 114 91 --out "动作对比提纲.txt"
python -B scripts/movekit.py studio "健身视频选题台.html"
```

- search、brief、compare 可加 `--json`。筛选项可填中英文，`--muscle` 匹配主练标签。多次 `--equipment` 要求同时具有所列标签，仍可能需要其他器材。核对完整器材清单。单侧标记也包含交替或分腿站姿，未标记时无法据此断定双侧同步。
- 45 秒提纲分为开场、器械和机位、关键对比、复拍。7 个常见变式有专门提纲，其余依据首个动作模式选择通用模板。逐项删改不合适的分镜，结合明确的训练目标和另查的专业资料写口令。提纲不能证明用户存在任何动作问题。

## 先看实拍，再确认条目

1. 查看总览和换向帧。用能看清的器械、支撑点、工作侧和运动方向找候选。文件名与画面矛盾时，以画面为准。没有可靠匹配、器械不明或两个机位动作不同，先用通用名称。不要用搜索首项替代核实。
2. 先宽搜再缩小范围。无匹配时减少条件、拆分关键词、改用可见动作检索。两条不同动作各建工程，双机位共用一张卡的前提是两段拍的是同一变式。

```powershell
python -B scripts/movekit.py search 坐姿划船
python -B scripts/movekit.py search 划船 --equipment 固定器械 --pattern 拉 --unilateral yes
python -B scripts/movekit.py compare 609 608
python -B scripts/movekit.py brief dumbbell-lateral-raise --json
```

| 易混情形 | 取证方式 |
| --- | --- |
| 坐姿划船 | 看钢索还是固定杠杆，再分单手与双手。绳索可查 191、601，分动杠杆可查 283、609。高位向后下方拉另查 608。无法确认器械品牌时使用通用中文名。 |
| 哑铃飞鸟、侧平举 | 仰卧向胸前合拢可查 91。站姿向两侧抬臂可查 114，坐姿另查 465。核实躯干角度、手臂方向和支撑面。 |
| 协同标签缺失 | 如 114 的公开标签只有肩部。显示“未标注”，具体肌肉、肩胛配合和注意事项需另查专业资料。 |

## 把动作卡剪进视频

确认匹配后，按[制作流程](production.md)完成标注并写好本次基础分镜。用 bind 从基础分镜生成一个新文件，自动插入一段约 6 秒的动作卡。第一机位的分析帧从 0 开始，填写同一连续镜头里可辨认的起止帧。以下数字和画面依据仅作示例。

```powershell
python -B scripts/movekit.py bind 609 "$Work/plan.json" "$Work/review-plan.json" --frames 12 95 --evidence "胸垫支撑，单手沿独立杠杆向后拉"
python -B scripts/produce.py "$Work" "$Work/review-plan.json"
python -B scripts/produce.py "$Work" "$Work/review-plan.json" --out "$Work/review.mp4"
python -B scripts/chapters.py "$Work/review.mp4" "$Work/review.html" --plan "$Work/review-plan.json"
```

基础分镜与 info.json 放在同一目录时，bind 会预检帧号上限。渲染时再次按实际素材校验。审阅生成的 `say`，按目标改写、排序并核对播放速度。双机位、旁白和语速参数沿用[教练讲解指南](coaching.md)。动作卡展示部位标签和实拍依据，后续的 `muscle` 分镜继续用解剖图和引线说明具体肌肉。运动轨迹、关节角度和次数只从实拍得出。库内分类不能推断个体肌电、理想角度、动作节奏、受伤风险或热量。

手写分镜时可直接添加以下字段，保留同一项目中其他分镜与 `sources`。每份分镜只绑定一个已核实的变式。`evidence` 是画面中可核实的一行特征，限 26 字。bind 还会记录数据版本，升级快照后需要重新核对。已有片头时可仅保留顶层 `movekit` 并在片头或简介中署名。

```json
{
  "title": "侧平举回放",
  "movekit": {"id": "114", "evidence": "站姿持哑铃，双臂向身体两侧抬起"},
  "scenes": [
    {"mode": "exercise", "frames": [0, 80], "seconds": 6, "title": "动作辨认与主练部位", "say": "看这次侧平举，先留意肩部和上臂的移动。"}
  ]
}
```

## 来源与发布

- Exercise data by [MoveKit](https://movekit.com), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 本项目从[固定版本](https://github.com/movekit-dev/exercise-database/tree/7f99e1753c4540e8e43ebab8c0b3aabbd4750247/data)提取部分字段、整合中英文、去重别名。额外检索词和拍摄提纲由本项目编写。
- 使用动作卡时，视频可见署名，MP4 注释保留原始数据、许可和条目链接，章节页单列动作资料。专业教练依据仍放在 `sources`。仅发布摘录、GIF、转码片段或平台会移除元数据时，将原作者、来源、许可链接及改动说明一并写入简介。
- 遵循[上游授权说明](https://github.com/movekit-dev/exercise-database/blob/main/NOTICE)。本 Skill 不打包、下载或调用 MoveKit 媒体和付费教练文案。使用自己的实拍、原创图示与另行获准的素材。
