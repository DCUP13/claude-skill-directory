# 从新训练素材到成片

## 环境和工作目录

以下命令在 PowerShell 中运行。将 $S 指向当前 SKILL.md 所在文件夹，$Video 为用户指定文件，$Work 为新建的独立目录路径，$Out 为新的 MP4 路径。路径可含空格和中文。脚本使用 Python 3.11+、numpy、opencv-python、Pillow、ffmpeg 和 ffprobe，推荐 Python 3.12。缺包时在工程虚拟环境中补齐。获准使用在线语音时，可选 edge-tts 或已登录的 MiniMax mmx。默认使用 Windows 中文桌面语音和 C:/Windows/Fonts/NotoSansSC-VF.ttf。缺少字体或跨系统时，设置环境变量 FORM_FONT 为支持中文的字体文件路径。非 Windows 用现有旁白、获准的语音服务或字幕模式。

```powershell
$S = Join-Path $HOME '.agents/skills/fitness-form-video'
if (!(Test-Path "$S/SKILL.md")) {
  $Root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
  $S = Join-Path $Root 'skills/fitness-form-video'
}
$env:PYTHONUTF8 = '1'
Get-Command ffmpeg,ffprobe,python
python -c "import cv2, numpy, PIL"
python -B "$S/scripts/analyze.py" extract "$Video" "$Work"
```

长视频用 --start 秒数 --seconds 时长 选取一整组。每次 extract 使用新目录。手机竖屏按显示方向解码，HDR 先在工作目录制作 SDR 分析副本，检查人和器械没有裁掉。示例采用 16∶9 画布，竖片等比嵌入。用户需要整片竖屏时按其画幅重新安排布局与导出检查。

## 取证与标注

查看总览图后，按[动作库指南](movekit.md)检索候选，结合支撑方式、器械和运动方向确认变式。静态保持动作按可见持续时间记录，可用空标注和定格、回放分镜。避免为静态或截断动作生成虚构的重复、曲线或节拍。

1. 看 info.json、overview-*.jpg。largest_changes 是候选变化，不能直接认定为切镜。检查疑似切镜前后及全部动作的换向帧。所有帧号为抽取窗口内 0 基、30 fps 的分析帧号，原片秒数为 offset + 帧号 / 30。低帧率源插帧或重复帧不增加精度。需要精确源时间时用 ffprobe 原始 PTS 复核。
2. 通过网格图读出像素坐标，必要时检查原尺寸 frames/000000.jpg。以下数字只是命令示例，换成实际帧号。
```powershell
python -B "$S/scripts/analyze.py" grid "$Work" 12 13 14 30 31 32
```
3. 在工作目录写 points.json。下例表示从右向左的水平拉，坐标原点在画面左上，单位为原尺寸像素。每组键值指向同一肢体或器械上的同一纹理点，第二个点是固定器械或背景上的稳定参照。相机固定可全部省去第二点。标注开始、换向、结束，在高速段、纹理弱处和中间阶段再加锚点。不要跨越遮挡进行长距离插值。
```json
{
  "keys": {
    "12": [[806,442],[1070,605]],
    "31": [[565,455],[1073,606]],
    "64": [[805,441],[1074,606]]
  },
  "axis": [-1,0],
  "reps": [[1,12,31,64]],
  "joints": {
    "12": [[407,325],[586,401],[751,441]],
    "31": [[352,333],[327,488],[512,454]]
  }
}
```
- axis 是第一阶段运动方向向量，画面向右和向下为正。选择能反映完整动作的点。深蹲可跟踪髋部和下降方向，卧推可跟踪杠端；第一阶段究竟是下放还是拉回由原片决定。大圆弧或明显向镜头运动时，投影长度不能代表实际行程，可改用关节角度或分阶段定格。
- reps 每行依次为动作序号、起点、换向点、返回点。按时序列完整周期，截断重复单独说明。joints 各帧为三个关节中心，角顶点在中间。肘角用肩、肘、腕，膝角用髋、膝、踝。定位不可信就删掉对应角度。仅做定性分析时可写空对象 {} 或只写 joints。
```powershell
python -B "$S/scripts/analyze.py" measure "$Work" "$Work/points.json"
```
4. 脚本按相邻帧做金字塔光流并用已核实锚点校正漂移。看 points-*.jpg 的黄色运动点、绿色参照点和 metrics.json 的 warnings。即使没有警告也要看换向及移速最快处。追错时补锚点或调整 window 后重跑。固定参照仅能校正平移。遇到缩放、旋转、机位变化或人员交叠时，分镜处理或放弃不可靠的连续轨迹。
5. track.csv 包含原图和校正后坐标。原图用于落点，轨迹用校正坐标加当前机位偏移。metrics.json 保存每次的两段时长、总时长、主轴行程、垂直于主轴的跨度占比、末端区间用时与投影角度。使用未舍入的数值计算均值。变异系数为该组总体标准差除均值，极差比例为最大减最小再除均值。末端区间按距换向点最后 5% 的主轴行程作线性插值，包含进入和离开，不能当作静止时长。样本少时以实际次数和逐次结果为主。不要把像素直接转成厘米或从单机位推断负重、力矩和能耗。

## 设计字幕、图形和旁白

匹配可靠时，使用[动作卡](movekit.md)在成片中标出实拍依据和肌群标签。用最终分镜文件生成预览、MP4 及章节页。原有分镜无需迁移。

按 assets/row/plan.json 的结构写本次的 $Work/plan.json。这个示例演示六种单机位分镜。双机位、动作资料来源、语音控制和附加导出见[教练讲解指南](coaching.md)。完整叙事顺序参照 assets/row/plus.json 的 16 章。每次根据素材重写，不要求固定章数。

- 顶层 title 为片名，phases 为两段动作的中文名称，crop 为可选的 [左,上,右,下]。comment 可记录来源和测量依据。逐项排查跟踪警告后，若确认只是假警报，才设置 reviewed_warnings 为 true。
- 每个场景包含 title、mode、frames、say，可以设置 seconds 最短时长、note 说明、单独的 crop。say 是一句字幕兼旁白，建议 12 至 30 个汉字。需要多句话就拆为相邻场景。可设置 audio 为相对工作目录的已授权音频路径。按实际音频时长排版，不切掉尾音。
- clip 播放 [首帧,末帧]，两者相同为定格。focus 是结论，points 是最多三条短提示。track 为 true 时加随动点和分段轨迹。标线遮挡人物时在项目内复制并调整渲染代码。
- 原速 clip 设置 realtime 为 true。dual 需要两套独立的测量结果，传入 --second-work，分别设置 frames 和 second_frames 的起点、换向、返回帧号，以及两条 labels。
- muscle 同 clip，另设 art。坐姿划船用 seated-row，哑铃侧平举用 lateral-raise。其他动作使用工作目录内按本次目标绘制并核对的透明 PNG，或省去 art，用片中标注和文字定位。标明肌肉和动作关系，避免把发力区域示意当作检查结果。
- pair 用两个帧号及 labels 双标题。对应 joints 自动绘制夹角。可选 lines 以帧号为键，每帧包含多条折线，如 {"12":[[[420,240],[452,600]]]}。衣物线只能标成参考方向。
- plot 和 table 取已测量的完整周期，frames 与所展示范围对齐，focus 写成有证据的结论。first 是从 0 开始的记录位置，每页至多六次，超过时分页。
- drill 用 [开始,换向,结束] 和 tempo 三段秒数，自动变速、定格并加节拍音。此场景只显示 say，不读旁白，先用一个 clip 讲明口令。重复两次可用两个真实周期。
- 需要更多个性化图形时，参照 scripts/row_scenes.py 的整组曲线、参考线和终点放大，改写到项目工作目录。先替换坐标、时间、标签及结论，逐帧校验。

## 预览、导出和核验

```powershell
python -B "$S/scripts/produce.py" "$Work" "$Work/plan.json" --voice local
python -B "$S/scripts/produce.py" "$Work" "$Work/plan.json" --voice local --out "$Out"
```

local 使用 Windows 本机 zh-CN 语音。沿用原片风格可在允许在线合成时指定 --voice zh-CN-YunxiNeural，仅发送讲解文字，请勿提交个人身份信息或训练画面。不指定 --voice 时使用现有分段音频，缺失的段落保留字幕，交付时如实说明。获准使用 MiniMax 时改用 --voice minimax --speech-rate 1.10。可用 spoken 编排停顿、auto_captions 启用逐句字幕。语音服务失败时检查缓存和授权，不擅自更换指定的供应商或音色。保留原视频，默认新文件用讲解和节拍替代环境声。

首条命令生成 edl.json、mix.wav 和 proof-*.jpg。检查每个分镜的 start、middle、end 三帧。确认字幕、测量值、颜色、构图、关节标点和音频无误后再运行第二条。渲染使用 30 fps H.264/AAC，时间线附章节。检查 probe.json、qc-*.jpg、导出文件的首尾、每处拼接和发音。若继续用 ChatCut，建立独立时间线，导入 overlay.mp4 和 mix.wav 分轨从第 0 帧对齐，验证后导出。直接使用已输出的 MP4 可保留内嵌章节。
