---
name: gtrk-voiceover
description: 通用配音视频创作图纸（配音链快速成片预设）——写好的稿子（或让 AI 代写）→ 配音 → 自动配画面 → 字幕/合成包装/字卡/BGM → 客户端可出片工程。适用素材为叙事服务、无自带时序的题材：知识科普、情感电台、观点输出、带货文案、盘点合集。当用户想「拿这篇稿子出条片 / 帮我写稿配音做成视频 / 科普视频 / 情感文案视频 / 把文字变成视频」时使用本图纸。素材自带时间线的解说类（旅拍/影视/游戏/探店）走 gtrk-narration，别用本图纸硬套。
---

# gtrk-voiceover（通用配音 · 配音链快速成片预设）

把**一段文字**（你写的或 AI 代写的）变成**一条配好画面的成片工程**：稿 → 检查点①一次拍板 → 配音 → 建工程 → 配画面 → 字幕 → 精剪包装 → 字卡 → BGM → 收尾抛光 → 客户端出片。

> **定位**：配音链的快速成片预设（structure 级图纸，不新增命令）。**素材为叙事服务**——
> 画面是插画，纯语义匹配，无时序义务；素材自带时间线的题材（旅拍/影视/游戏/探店）按判据
> 属解说链，转 `gtrk-narration`。通用框架层（三段式写稿规约/文风铁律/自校验）正本在
> `gtrk-travel-recap` §三，原样继承；双模式与决策前置见《成片型图纸公约》。**CLI 是手，你是脑。**

## 一、输入契约与开工五问

**输入**：稿件（txt/md，可无——AI 代写）± 本地素材夹 ± BGM 音频。

| # | 问 | 怎么取证 | 决定什么 |
|---|---|---|---|
| ① | 稿从哪来 | **问用户**：已有稿 / AI 代写（代写要主题与调性） | 代写按通用框架层三段式 + 文风铁律，写完进检查点① |
| ② | 画面素材从哪来 | **问用户，MUST NOT 硬塞**：本地素材夹（要路径）/ 平台素材库 / 两者混用 | 配音链里平台库是一等来源（与解说链相反）；本地夹先 `gtrk matrix index --dirs <夹> --project <工程>` 交给素材库理解（先判理解范围：退出码 5 出两选项卡、3 报价确认，用户确认后再带 `--analysis-scope … --yes`（见 `/gtrk-matrix` §本地素材的理解范围）） |

> **素材类型口径（公约 §三″）**：配音链虽以平台库为一等来源，检索仍**缺省实拍向**（`--material-class real_shot`，成员口生效）；概念/意象素材只在栏目调性本身是抽象命题时启用，且由栏目配置 `broll.material_class_policy` 持有，MUST NOT 在本图纸写死。
| ③ | 画幅 | 按投放平台问 | 画布（B 站横屏 / 抖音竖屏） |
| ④ | 音色 | catalog 语义检索给候选，**附试听链接**；候选之后 SHALL 附一句自选入口：「这几条是按本片调性挑的起点，未必最合适；也可以去 https://cloud.ai-mcn.tv/zh-CN/docs/api-reference/audio/tts-clone 浏览全部音色、逐个试听后自己挑，把看中的 `voice_id` 告诉我」（公约 §三⁶） | TTS `--speaker` |
| ⑤ | BGM 与字幕样式 | 自备给文件；没有搜候选附试听；字幕不挑走默认不追问 | `audio lay` / `subtitle lay` 拍板值 |

一张表一次问完；**未经检查点①确认 MUST NOT 发起 TTS 计费动作**。

> **精剪包装（公约 §三⁵）**：开工时告知一句「快速成片会在适合的段落做合成包装，最多全片四分之一，这些段里的字幕会按版式重排；不要就说一声」——不是问题，用户说不要即零动作；`gtrk composite bake --abi` 报烘焙浏览器没装时，在这张问询表里多问一句装不装（不装用本机 Chrome / Edge）。

> **叠层（公约 §三⁷）**：同一张表里再告知一句「会在重点处加字卡动画（点题的词、数字、品名、步骤），不要就说一声」——不是问题，用户说不要即零叠层（拆分稿 `overlay_note` 引原话）；没说不要，拆分按 §三⁷ 的密度派叠层。

> **推荐面（公约 §三‴）**：问答收口时可问一句「要不要看看第三方 skill？」；题材命中场景触发词才定向推荐，读取 `gtrk skills recommend --scene <id> --json`；用户拒绝后不执行推荐动作。

## 二、快速成片编排

**主链**（位次照公约 §二⁗「画面三层」，正本 `production-order`，本图纸不另述）：拆分（含版式窗口）→ 配画面（B-roll / AI 片段底轨）→ 全局抽帧检查 → 字幕 → 合成（精剪包装，含满屏卡）→ `gtrk mg`（字卡等叠层）→ 收尾抛光（`gtrk polish`，⑩）→ 交付；BGM 不受顺序约束，只要排在收尾抛光之前。
配音片没有讲者、也没有底画面兜底：旁白段要整幅排版的（标题牌、数据卡、纯排版的并置面板）写成**满屏卡**——零槽位版式窗口（`zero_slot: true`，带 `bg`，窗口底下的 beat 派 `A_ROLL`），随精剪包装一起做、本机烘焙出片，**不再派满屏 MG**；多画并置、对照、要看清的配图开带槽位的版式窗口交合成；字卡归叠，一颗点出一个对象，叠在 B-roll 上（底下没画面的段别派叠层，那段是满屏卡）。

```bash
# ①② 写稿（三段式通用框架层 + 文风铁律自校验）→ 产前六秒方案（公约 §三⁗：基于稿件首段改写钩子文案三候选 + 画面层建议 + 字卡节奏，只改开口不改事实）→ 检查点①拍板
gtrk matrix material "<情绪 调性 检索词>" --scope audio --top-k 5 --json   # BGM 候选附试听（云端 download_url / 本地 path）
#   本地曲库会一起搜（每条带 source）：本地候选附本机路径 path、标明来自用户自己的曲库，MUST NOT 标「可商用」（版权由用户自己负责）；
#   用户说只用自己的歌 → 加 --audio-source library（不调云端检索）；本地曲铺轨用 audio lay --file <path>
#   ⚠️ is_copyright：1/true=可商用、0/false=**不可商用**（反直觉，MUST NOT 读成「无版权、可随便用」）。
#   矩阵成员档**缺省搜全库**，MUST NOT 默认加 --commercial-only、也 MUST NOT 擅自剔掉
#   false 的候选；对价是推荐时 MUST 逐条带上派生位 copyright_label 的中文标签（不追问不阻塞）。
#   用户**特意说明**只要可商用 / 要商用发布 / 客户商单时，才加 --commercial-only 收紧。

# ③ 配音 → 建工程
gtrk tool audio_tts_clone --text-file <稿.txt> --speaker <voice_id> --json
gtrk project init --tts-task <TTS任务id> --canvas <WxH> --no-open --json

# ④ 拆分派单（含版式窗口 layouts；判定不做写 layouts: [] + layout_note）→ 配画面（纯语义：平台库走云端检索，本地夹加 --local --dirs）
gtrk split --project "<工程>" --json && gtrk split "<拆分稿>" --project "<工程>" --json
gtrk matrix --project "<工程>" [--local --dirs "<素材夹>"] --lay 0 --json
gtrk matrix describe --plan "<工程>/split/broll-plan.json" --yes --json
gtrk matrix lay --project "<工程>" --mark-weight 0.3 --gap-fill fast --json
#   派了 AI_DRAMA 的 beat：/gtrk-ai-drama 写人设与分镜稿 → 问走哪条路出片 → 回轨包回填
#   内置流程：gtrk ai-drama generate 分 cast / frames / video 三段出，每段先给用户看
gtrk ai-drama lay --project "<工程>" --package ai-drama/gen/<slug>/<beat> --json
#   走 AI 动画制片工作台：用项目 id 回填
gtrk ai-drama lay --project "<工程>" --desk-project <项目id> --json

# ⑤ 全局抽帧检查（位次 ④）：底轨落齐后对字卡挂点与版式窗口抽帧（gtrk client frame --at <轨秒>），快速成片不另停
# ⑥ 字幕
gtrk subtitle lay --project "<工程>" --style <样式> --color <色> --json
# ⑦ 精剪包装：见下方引注
# ⑧ 字卡（叠层；先 gtrk mg status 看 todo，被合成接管的不产；满屏卡已在 ⑦ 随合成做完）
gtrk mg --project "<工程>" --json
# ⑨ BGM（不受顺序约束）
# --beat-align 的高潮点取自 split.beats 的 narrative / container_stage（升华段 → 容器转折 → 回扣段）；
# 拆分稿没带这两个字段 ⇒ 落 0.75×全片兜底档，**CLI 会明示那是猜的**。不接受就用 --climax <轨秒> 指定。
# 两侧都够长时零平铺（恰好 1 个 clip）；不够长才按小节线平铺补齐、接缝吸附 downbeat。
gtrk audio lay --project "<工程>" --file "<bgm>" --volume 0.1 --beat-align --json
# ⑩ 收尾抛光（BGM 之后、出片之前；见下方引注）——缺省只出计划，--apply 才写
gtrk polish --project "<工程>" --json
gtrk polish --project "<工程>" --apply --expected-revision <计划里的 revision> --json
```

> **⑦ 精剪包装（字幕之后、字卡之前）**：交棒 `/gtrk-composite` 做**精剪包装**（公约 §三⁵：快速成片取拆分稿的版式窗口 `--mode split`（拆分稿没有 `layouts` 键才 `auto` ≤ 25%）→ 逐窗口复核 → 构建机检 → 铺轨烘焙，不停；回执列「做了 / 建议了没做 / 烘焙结果」；逐步推进按合成 skill 两个检查点停；开工时用户说了不要就跳过）。配音片没有讲者，合成只用 B-roll 与排版；满屏卡（零槽位窗口）随这一步做。用户说了不要合成包装时，没有底画面的旁白段别留黑场：拆分时改派 B-roll（或问一句满屏卡要不要留）。

> **交付回执「画面层数」**（公约 §三⁷）：每条片子列合成几段、满屏卡几张、叠层几颗，计数取 `gtrk qc <成片> --gtrk <工程> --json <报告.json>` 的报告顶层 `visual_layers`；任一为零写明理由，引拆分稿的 `layout_note` / `overlay_note`（理由只认 §三⁷ 的三种）。

> **停顿太长时**：自训音色加 `--fragment-interval 0.2`（合成时就对）；云引擎音色**不支持**该参数（传了会报错，不会静默忽略），改在合成后跑 `gtrk audio tighten --project <工程>` 收紧句间停顿（纯本地零计费；只压跨句界的停顿，句内换气与原声引用段不动）。

> **⑩ 收尾抛光（BGM 之后、出片之前）**：⚠️ **`gtrk polish` 缺省只出计划、不写盘，带 `--apply` 才写——跟 cli 别的写命令（缺省直接写）正好反过来。** 它扫一遍整条时间线补四项：切点淡变 20 毫秒（防爆音）、人声裸边淡变 80 毫秒、BGM 淡入 1 秒 / 淡出 2 秒 / 接缝两侧各 200 毫秒、音量归一（人声 −16 LUFS，BGM 比人声低 18 dB）。先跑第一条看计划，把 `items[]` 里 `action: "set"` 的几项用人话说给用户，`skip` 的讲原因（`user_set` 用户改过、保留）；用户点头再跑第二条。回执带 `conflict`、非 0 退出 = 计划之后工程被改过、一处没写，重出计划再确认。**必须排在 `gtrk audio tighten` 之后**（tighten 遇到带淡变的片段会拒绝；抛光后还要 tighten，先用 `gtrk patch set` 把淡变设 0，tighten 完再抛光一次）。幂等，连跑两次第二次计划为空；用户改过的值不碰（`--force` 才覆盖）；重铺 BGM 后再跑一次。不做闪避：计划提示 BGM 没闪避时，要闪避就 `gtrk audio lay --duck` 重铺（缺省关）。纯本地、零积分，不用 `--yes`。

配方口径（mark-weight 0.3 / BGM 0.10 宁低勿高 / gap-fill fast / 句界吸附缺省）与旅拍图纸 §五 同源，引用不复制。派单车道按内容走（FILM_BROLL 为主，可派 MG / AI 情景动画——AI 情景动画走 `/gtrk-ai-drama`：写好人设与分镜稿后问用户走整套内置 AI 视频流程、AI 动画制片工作台还是自己出，出好的片子用 `gtrk ai-drama lay` 回填，打不成包才手动回铺）。

> **可选 · 视频色彩智能校正（实验性；抛光之后、出片之前，只问一次）**：调色带主观成分，**MUST NOT 默认调用**、MUST NOT 写进批量默认流程。先跑 `gtrk project color-correct <工程> --estimate-only --json` 看要校正几个素材、约多少积分（同一素材的片段共用一张校正，每个素材按 1 个分镜计费），再问用户一次：「要不要试一下视频色彩智能校正（实验性）？会给这 N 个素材各算一张校正，把曝光、白平衡、对比、饱和克制地调到舒适区间，不加风格；约 M 积分，无需校正也计费。颜色挂在片段上，在即剪里可以调强度或撤下。」用户确认才跑 `gtrk project color-correct <工程> --yes --json`；拒绝或没回答就跳过，本期后续步骤里不再提。完成后如实转告：清单里「无需校正」「有你自己挂的 LUT」「HDR」「只在合成里用到」的素材没动；要即剪 1.5.11 及以上才看得到颜色；`gtrk render` 与 `gtrk project export`（经服务端导剪映 / PR）带不上颜色，要带上请在即剪里导出（导剪映 / PR 时可选烤进素材或带 `.cube`）。用户不满意：在即剪里调低强度，或 `gtrk project color-correct <工程> --remove` 整体撤下（不计费）。套法与注意事项见 `/gtrk-tools`。
>
> **可选 · 像是 Log 灰片时先还原（只问一次）**：校正结果里有素材的限制理由含「平坦素材」时，多半是用 Log 档拍了却没还原。用人话问一次：「这几段（列文件名）画面发灰、颜色很淡，像是用 Log 档拍的。如果是，告诉我相机和档位（例如索尼 S-Log3、iPhone Apple Log、松下 V-Log），我先还原、再重新校正这几段，会再按分镜计费。」用户给了机型：`gtrk project log-restore <工程> --list-profiles` 找档位 → `gtrk project log-restore <工程> --profile <档位> --only <文件名>`（不计费）→ `gtrk project color-correct <工程> --only <文件名> --estimate-only --json` 报价 → 确认后 `--yes`。目录里没有的机型（如三星 Log）：请用户给相机厂商的官方还原 `.cube`，用 `--lut <文件>` 挂。用户说不是或没回答：跳过，不再追问。Log 还原要即剪 1.5.12 及以上；挂上还原后，原先按灰片算的校正会被即剪暂停，必须重新校正。

## 三、检查点①（必停一次）

稿件全文 + **前六秒方案**（公约 §三⁗ 执行文本，引用不复制：钩子文案三候选各一行 + 画面层 A_ROLL / MG 字卡 / 拼贴或 AI 片段三选一 + 字卡节奏；只改开口方式、MUST NOT 改动用户的事实与数据；答「开场照原样」= 零动作、后续不再提；先给自持方案，再一句轻提「要更多变体也可以看第三方钩子 skill」，推荐面 §三‴ 的 `hook` 场景、不列名）+ 画幅 + 音色（试听 + 自选入口，§一 ④）+ BGM（试听）+ 字幕样式，一屏给齐一次拍板。改稿在这站改到满意——配音之前全部免费。拍了 MG 字卡 ⇒ 配音片开场没有底画面，这张字卡就是满屏卡：§二 ④ 拆分稿开一个盖住开场 beat 的零槽位版式窗口（`zero_slot: true`、`theme` 写 `"opening-hook｜屏字：<拍板文案>"`、给 `bg`，开场 beat 派 `A_ROLL`），由精剪包装来做；拍了拼贴 ⇒ §二 ④ 拆分稿开一个盖住开场 beat 的**版式窗口**（开场 beat 照派 FILM_BROLL 取素材，`visual_brief` 写怎么拼），由精剪包装来做；拍了 AI 片段 ⇒ 开场 beat 派 `AI_DRAMA`；拍了 A_ROLL ⇒ 开场不派辅助层。

## 四、MG 风格（公约 §三 执行文本）

有栏目风格 skill 走栏目；没有则按**当下这片的内容**临场泛化一套自洽风格全片贯彻（配色/字体气质/动效克制度与调性绑定），MUST NOT 逐颗粒各自为政，也 MUST NOT 拿固定模板死板套片。

## 五、双模式

| 模式 | 停点 |
|---|---|
| **快速成片**（默认） | 开工五问 → 检查点①（必停一次）→ 一杆到底（含精剪包装，合成静帧与收尾抛光的计划随交付一次给，用户点头再写抛光） |
| **逐步推进** | 每步停等确认（稿 / 拆分稿含版式窗口 / 候选画面 / 抽帧检查 / 字幕 / 精剪包装按合成 skill 两个检查点 / 字卡 / BGM / 收尾抛光计划 逐项） |

## 六、计费与排错

- 计费大头 = TTS 按字数（跑前实时价格原样转述）；平台库检索/理解按矩阵成员口径，运行时打印为准。
- 素材夹索引、拆分、铺排纯本地零计费；收尾抛光（`gtrk polish`）纯本地零积分；字幕上轨零计费（拆行走云端 subtitle_line_split，0 积分留痕；离线可加 `--offline`）。
- 排错回各零件 skill（`gtrk-matrix` / `gtrk-mg` / `gtrk-transcript` / `gtrk project --help`），本图纸不搬；文风与写稿症状按 `gtrk-travel-recap` §三 通用框架层自校验清单处理。

## 七、要批量出同一个栏目

同一种配音片要一期一期天天出（每天一个小知识、明星盘点、情感电台这类，同一个栏目、换选题），走 `/gtrk-batch`：先用本图纸做出一条客户验收的第 0 期，再立成栏目包交给产线批量出。

- 产线上的写稿与拆分稿步骤用本图纸里的 `write/SKILL.md`——只讲怎么写结构化口播稿（带 `emphasis` 与事实核对清单）和拆分稿（每个 beat 的 `source` 怎么判、知识点卡挂哪句、栏目叙事与 `narrative` 固定枚举的映射），不含命令、不含提问，随图纸一起快照进栏目包；栏目自己的口吻与映射表写在包里同目录的 `COLUMN.md`。
- 产线不跑本图纸的检查点与问询：栏目层的判断在立栏目时一次做完（`/gtrk-batch` §二）。
