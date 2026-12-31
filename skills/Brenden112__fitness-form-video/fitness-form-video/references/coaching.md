# 双机位、口语讲解与交付

## 拍摄和证据

先核对动作名称、变式和目的，文件名可能不准。查动作库、专业组织资料和相关研究，把直接支持口令的网页和论文记入 `plan.json` 的 `sources`。查询用通用动作名称，无需附上个人身份或训练画面。分开表达录像中可见的现象、文献支持的肌肉分工和下一组的自测。证据或机位不足时省去精确角度、左右力量排名和诊断。

沿用制作流程中的 PowerShell 变量，`$Side` 指第二个机位的独立工作目录，`$Out` 指 `$Work` 内的新 MP4。

每个机位按[制作流程](production.md)单独提取、标点、测量，生成各自的 `info.json`、`config.json`、`track.csv` 和 `metrics.json`。文件来自不同组时标明独立拍摄。各自播放原速，再并排比较起点、换向和返回。同步的是动作阶段，时间戳来自各自原片。不要把两组次数相加或把一次动作的前后片段误算为完整往返。

### 哑铃侧平举示例

- 背面看上臂如何外展、肘部高度、躯干侧倾。侧面核对前臂方向、手腕、起举时胸口和髋是否一起上移。正后方镜头放平，优先对照同组的第一下和稳定的一下。出现高低差时先检查身体朝向、镜头倾斜及透视。
- `muscle` 使用 `art: "lateral-raise"`。绿色示意三角肌中束，橙色示意斜方肌。另用文字解释肩袖稳定、前锯肌与斜方肌协助肩胛上回旋。结合[肩胛与肩袖综述](https://pubmed.ncbi.nlm.nih.gov/20411160/)和[启动时序研究](https://pubmed.ncbi.nlm.nih.gov/23265661/)，避免把分步口令写成个人肌肉依次启动的结论。
- 按[ACE 动作指南](https://www.acefitness.org/resources/everyone/exercise-library/26/lateral-raise/)和[侧平举变式研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC7503819/)解释动作。起点握稳、躯干稳定，呼气向两侧抬上臂，肘微屈并保持，接近肩高在舒适范围内换向，吸气控制还原。屈肘多的变式要说明力臂差别。肩胛自然跟随，避免先猛耸肩或全程强压。用局部特写解释手背顺着前臂，不靠翻腕加高度。手腕被哑铃挡住时只做握持自检，肘腕高度差不能代表腕关节角度。
- 单独做加重前的注意事项。先检查起举有无借力、顶点能否停稳、还原是否受控。控制不住时先减重。出现夹痛、刺痛先停，疼痛反复建议专业评估，参考 [AAOS 肩部训练指南](https://orthoinfo.aaos.org/en/recovery/rotator-cuff-and-shoulder-conditioning-program/)。其他动作需重新核对资料。

### 分镜示例

以下用假设帧号演示格式，换成各组实际边界。默认 `view` 为 1。普通分镜可设 `"view":2`，表格、曲线、角度和轨迹均使用对应机位。`dual` 固定左一右二，传入两组三帧，各自严格递增。默认在中间帧同步换向。需要定格时另加关键帧分镜。`crop`、`second_crop` 分别定义两路裁剪，普通分镜内的 `crop` 覆盖当前机位。第二机位有警告时，逐项复核后才可在顶层设 `second_reviewed_warnings`。

```json
{
  "title": "哑铃侧平举复盘",
  "phases": ["上举","还原"],
  "sources": [{"title":"ACE 侧平举","url":"https://www.acefitness.org/resources/everyone/exercise-library/26/lateral-raise/"}],
  "scenes": [
    {"mode":"muscle","title":"先看肩外侧","frames":[10,50],"art":"lateral-raise","focus":"三角肌中束","points":["绿色为三角肌中束","橙色为斜方肌","颜色只表示位置"],"say":"上臂向外抬，肩胛自然跟着动。"},
    {"mode":"clip","view":2,"title":"侧面原速","frames":[0,119],"realtime":true,"focus":"先看手腕","points":["留意起举时胸口的位置"],"say":"看，手腕从哪儿开始动？"},
    {"mode":"dual","title":"起举和还原","frames":[8,26,62],"second_frames":[22,45,81],"labels":["背面 · 看上臂","侧面 · 看前臂"],"track":true,"say":"躯干稳住，肘往外走。","spoken":"来，先站稳。<#0.4#>呼气，肘往外走。<#0.5#>好，慢慢放。","auto_captions":true}
  ]
}
```

`realtime` 用在 `clip` 上，按包含两端的帧数原速播放。旁白过长会中止，先缩短话术或拆分分镜。第一路目录保存计划、音频、检查图和成片。`seconds` 是至少展示多久，设置过长会留下静音。

## 中文教练配音

把动作观察说给正在练的人听。用简短问句带视线到实拍细节，在换向时停一拍。提醒时简洁坚定，肯定做得好的地方时语气放松。先听一段有起举、换向和还原的口令，再检查肌肉名称、数字、呼吸声与句尾。不要靠整体降调模拟男声。

使用用户指定的供应商。MiniMax 是联网选项，通过本机已经登录的 `mmx` 提交讲解文字，可能消耗套餐或余额。只有得到授权才传入 `--voice minimax`，含预览。无需读取账号配置或把密钥写进分镜。只传脱敏话术，不传录像、姓名、路径或私人测量文件。服务不可用时保留成片工程和已有音频，别自动换供应商或反复扣费。

```powershell
mmx speech synthesize --help
python -B "$S/scripts/produce.py" "$Work" "$Work/plan.json" --second-work "$Side" --voice minimax --speech-rate 1.10
python -B "$S/scripts/produce.py" "$Work" "$Work/plan.json" --second-work "$Side" --voice minimax --speech-rate 1.10 --out "$Out"
```

- 单机位省略 `--second-work`。MiniMax 预设 `speech-2.8-hd`、中文男声 `male-qn-badao-jingpin`，可用 `--voice-id` 替换。Windows 的 npm 版本需能找到 Node 和 `mmx-cli`。`spoken` 是可选的 MiniMax 朗读稿，`say` 是简洁字幕和默认文稿。按[官方语音文档](https://platform.minimaxi.com/docs/api-reference/speech-t2a-http)在句间放 `<#0.4#>` 之类的短停，偶尔用 `(breath)`。`auto_captions` 为真时读取随 WAV 返回的 SRT，按变速后的时间逐句显示，并去掉换气标记。逐句核验术语和数字。
- 有本地音频时可给场景写 `"audio":"line.wav","srt":"line.srt"`，无需联网，SRT 可省。CLI 按模型、音色和原文缓存合成结果。只改语速时保留原工作目录，用 FFmpeg `atempo` 在本地调速。支持 0.5 至 2.0，MiniMax 默认 1.10，其余默认 1.00。原速片段、原始计时和 `drill` 节拍保持不变。重新导出后用新章节点重建索引和 GIF 选段。

## 派生文件

```powershell
python -B "$S/scripts/chapters.py" "$Out" "$Work/review.html" --plan "$Work/plan.json"
python -B "$S/scripts/demo_gif.py" "$Out" "$Work/demo.gif" --cut 0 4 --cut 12 18 --cut 26 33 --width 896 --fps 10
```

HTML 与影片放在同一目录，由实际章节生成跳转按钮，资料链接取自 `sources`。GIF 时间用成片秒数，按需重复 `--cut` 选取 15 至 30 秒有代表性的画面，优先覆盖动态轨迹、肌群图、关键帧和统计表。默认取开头最多 20 秒。导出后核对循环、字幕可读性与旁人隐私。GIF 无声，若用户关心音色，可额外从影片截取一段有声 MP4 试听。公开项目不自动包含私人示例或缓存。
