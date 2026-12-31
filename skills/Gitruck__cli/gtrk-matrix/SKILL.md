---
name: gtrk-matrix
description: B-roll 检索铺轨——消费拆分派单的 FILM_BROLL 队列，在工程里铺候选 B-roll 轨供用户挑；也管本地素材（交给即剪素材库理解：`--local --dirs` 先判理解范围再铺轨、`matrix index` 只理解不检索）、按需理解（`matrix describe`）与整条素材检索（`matrix material`：BGM / 配图）。当用户想「铺 B-roll / 找空镜 / 给空镜配画面 / 单独搜个词补空槽 / 出片 QC 报了画面问题要换段 / 找 BGM / 搜配乐 / 搜张配图 / 用我自己的素材铺 B-roll / 把素材文件夹交给素材库理解 / 这些素材能不能用 / 影视解说配画面」时使用，驱动 `gtrk matrix`，别手搓检索。
metadata:
  in_app_agent: true
---

# B-roll 检索铺轨编排手册（gtrk-matrix）

把素材检索铺轨当**乐高**：CLI 提供原子零件（index / search / describe / plan / lay），你按场景裁定怎么编排——本手册给你七个起手配方、三条裁定判据、零件参数的用法规则、plan 编辑口径与计费速查。**CLI 是手（检索/理解/下载/铺轨/写回），你是脑（裁定用哪个配方、管用户检查点、遇差调参补空）。**

> **flag 名、取值与缺省以 `gtrk matrix --help` 为准**（随当前安装的版本输出，不会落后于 CLI）；本 skill 管 help 里没有的：配方、裁定判据、plan 编辑口径、何时停下来问用户、回执怎么读。

## 四层架构与三条铁律（先立规矩）

```
裁定层（你）：按题材/素材形态/文稿有无/用户偏好，选配方或自创编排
配方层（本手册 §配方库）：原子命令的调用序列——只是起手式，可变奏可自创
原子层（gtrk CLI）：index / search(--local/--source-window) / material / describe / matrix(plan) / lay（--image-motion）
服务层（云端）：material_describe / 检索 2×2 四口（剪辑向×通用三态 × 公开×成员） / image_move（出坐标 output=plan；--image-motion video 时出视频）
```

1. **零件不裁定**：原子命令不猜用户意图，行为全由显式参数决定。`describe` 出的 `usable_flags`（水印/字幕/黑边/模糊）只是**给你的信号**——CLI 永远不会依据它自动剔除候选，剔不剔由你编辑 plan 裁定。
2. **配方不进代码**：配方只活在本手册。遇到新场景，别等 CLI 发版——用现有零件拼。
3. **plan 是一等可编辑中间产物**：检索产 plan → 你改 plan（删候选/重排/删段/注理解/钉选）→ `matrix lay` 消费。这是你的裁定注入铺轨的**法定通道**（口径见 §plan 编辑口径）。

## 配方库 v1（起手式，可变奏可自创）

### 当前 Agent 的审片路径（本地素材优先）

视觉理解优先由用户当前会话的 Agent 完成。CLI 不启动另一个 Agent；“本地”指编排位置，不保证当前 Agent 的模型在离线设备运行。

1. **概览**：按素材时间顺序查看带时码的抽帧与照片；长场景也保留多个观察位置。结合 `gtrk transcript` 的原声转写整理事件、人物、环境和待核实之处，不从文件名猜内容。
2. **细查**：脚本要求某个动作或情绪时，对相关素材用 `describe --materials <视频> --source-window <起秒,止秒> --prepare <工程目录/审阅目录>` 加密取帧；通过当前视觉工具检查过程。有音频依赖时回看/听对应原声，不以一张图证明完整动作。
3. **回传**：查看任务中的实际图片后填写 `visual-review.json`，以相同输入参数加 `--review <回执路径>` 导入。全部本地完成时零豆包调用；不能看图或无法完成的单项标 `unavailable` 并说明原因，只有这些项由豆包补齐。不得把未查看项批量写成完成，也不得仅因省事直接调用豆包。
4. **编排**：从已观察证据中按脚本意图选择片段。按脚本语义选材，本手册不调用视频高光算法；该增强仅由 Vlog 图纸按需编排。看片范围、未确认事实和原声覆盖均如实记录。

```bash
gtrk matrix describe --materials <本地视频或图片> --prepare <工程目录/visual-overview> --json
# 当前 Agent 使用自身视觉工具查看 visual-job.json 列出的图片，填写 visual-review.json
gtrk matrix describe --materials <同一素材> --review <工程目录/visual-overview/visual-review.json> --yes --json
# 检索后的候选同理：--plan <plan.json> --prepare <目录>，回传时保持同一 --top-k 与 --highlight-rubric
```

准备和导入是 Agent 的内部工具接力，不要求用户逐帧填表。确实没有视觉能力时，可以直接用既有豆包 `describe`，报告回退原因。远端 URL 候选尚不支持本地交接，沿用豆包通道。`--plan` 仍只看每候选 `segments[0].best` 帧，动作细查走明确的 `--materials --source-window`；不能把候选描述当作整条视频都已审过。

> 配方前置都一样：能跑 `gtrk` CLI；每条命令都带 `--json`。**本地素材一律在即剪素材库里**：`gtrk matrix --local`（不带 `--dirs`）直接从素材库取（见 §本地素材检索模式要点）；要钉到某几个文件夹 / 某一部片时带 `--dirs`，命令会先判这批素材的理解范围——退出码 5 出两选项卡、退出码 3 报价确认，用户选定并确认后再带 `--analysis-scope … --yes` 重跑（见 §本地素材的理解范围）。没装即剪客户端就报错，请用户安装，**没有旧本地索引可回落**。
> ⚠️ **路径里有英文半角逗号**（`Bears, Salmon and Adventure` 这种）时 `--dirs` / `--materials` MUST **重复传**（`--dirs "A" --dirs "B"`，累加不覆盖），别塞进一串里 —— 缺省按半角逗号分隔。整串在盘上存在时会自动不拆，中文全角「，」从不参与拆分。

### 配方 A · 纯匹配铺轨（默认主路）

- **适用线索**：文稿强（口播/解说已定）、素材净（策划过的素材夹或云端素材库）、节奏快、成本敏感。
- **命令序列**：
  ```bash
  gtrk split <拆分稿>                                   # ② 产派单
  gtrk matrix --project <目录> --json                    # ③ 检索+铺轨一步走（云端）
  # 本地素材版：gtrk matrix --local --project <目录> --json（从即剪素材库取；给 --dirs <素材夹> 先判理解范围，见 §本地素材的理解范围）
  ```
- **变奏点**：`--lay N` 多候选轨；`--score-floor` 卡准入；`--top-k` 扩候选面；`--lay 0` 先出 plan 人审再 `matrix lay`。

### 配方 B · 匹配后理解铺轨（求稳/素材可信度存疑）

- **适用线索**：素材夹很「野」（下载杂片/相机胶卷，可能混着带水印、烧字幕、黑边、糊片）；高价值成片求稳；用户抱怨过「搜出来的像但不能用」。
- **命令序列**：
  ```bash
  gtrk matrix --local --dirs <素材夹> --project <目录> --lay 0 --json     # ① 只出 plan 不铺
  gtrk matrix describe --plan <目录>/split/broll-plan.json --top-k 5 --json  # ② 理解 top 候选，产物注入 plan
  # ③ 你读 plan 各 result.describe，裁定：剔除 usable_flags 命中且描述证实不能用的候选（删 result 条目）、
  #    按描述调顺序（重排）、把非留不可的候选标 pinned:true —— 直接编辑 plan 文件
  gtrk matrix lay --project <目录> --json                                  # ④ 消费你编辑后的 plan 铺轨
  ```
- **变奏点**：`--top-k` 控理解成本（1 积分/张，只理解你会认真考虑的那几条）；云端 plan 同样可 describe（帧从签名 url 现抽）；理解产物有本地缓存，反复迭代不重复扣费。
  要**看得多**（候选多、只用 flags 与描述做取舍）时加 `--layout grid`：服务端把同一 query 的候选拼成宫格批量理解，更快、同样单价能放开 `--top-k`；
  但宫格的 mark / highlight 只在同页内可比、景别与黑边不如逐张稳——接下来要 `lay --mark-weight / --highlight-weight` 排序或依赖景别时，
  对真正要比的那几条再跑一遍缺省逐张（逐张不复用宫格缓存，会重理解并单列张数）。服务端是否真用了宫格看 describe 的回执告知 / `--json` 的 `layout_receipt`。
- **裁定要点**：`usable_flags` 是信号不是判决——结合 `desc` 复核（水印在角落的航拍也许仍可用）；剔除动作=从 plan 删掉那条 result，CLI 不会替你剔。
  另读 describe 输出的**剔除风险**清单：候选数 ≤1 的 beat 一删就掏空（音频驱动 ⇒ 整段黑屏或跨 beat 借片；口播 ⇒ 露 A-roll）。先补素材再剔，MUST NOT 见 flag 就删。
  该清单只是判据，剔不剔仍归你（铁律①「零件不裁定」，见 §四层架构与三条铁律）。

### 配方 C · 时间窗匹配（电影解说式）

- **适用线索**：解说顺序≈素材内时间顺序（影视解说、赛事复盘、长录像剪辑）——第 N 段解说该配影片第 N 段邻域的画面，全片乱配会剧透/错位。
- **命令序列**（逐段推进窗口，窗口推进是你的编排逻辑，CLI 不自动推进）：
  ```bash
  # ⚠️ --dirs 钉到**这一部片的绝对路径**，不是它所在的夹——同夹邻片会抢占候选
  gtrk matrix index --dirs <这一部片的绝对路径> --project <目录> --json
  #   ↑ 先判理解范围：退出码 5 出两选项卡、3 报价确认；用户定了再带 --analysis-scope <library|project> --yes 重跑。单个文件只收这一部片，不拖整夹
  # 对解说的每一段（第 i 段，共 n 段，影片时长 D 秒）：
  #   窗口中心 ≈ D × (i/n)（解说进度比），半径 r 可调（起手 ±D/n 到 ±2D/n）
  gtrk matrix search "<该段画面描述>" --local --dirs <这一部片的绝对路径> --source-window <中心-r>,<中心+r> --out seg-i.json --json
  # ↑ --dirs（文件域）与 --source-window（源时间域）是**两个维度**，AND 叠加：
  #   前者限定「哪一部片」，后者限定「片内哪一段」。只用后者不限文件域，邻片的同时段照样进候选。
  # 空窗（results 空）→ 你裁定：扩半径重试 / 接受留空 / 放弃时序约束去全片搜
  # 汇总各段命中组一份 plan（结构照 broll-plan.json；每段一个 beat、track_st/ed=该段口播窗口）
  # ★ 每个 seg-i.json 里的 results 条目**原样搬进去**，MUST NOT 自己重写 segments
  gtrk matrix lay --project <目录> --plan <你组的 plan 路径> --json
  #（可选）组 plan 前先 describe 一轮候选帮助取舍（配方 B ③ 的动作）
  ```
- **变奏点**：窗口公式只是起手——非线性叙事（倒叙/闪回）按你对片子的理解手排窗口；`--source-window` 与 `--score-floor` AND 叠加；窗口显式传入时图片候选自动排除（无时间轴）。
- **要点**：段边界不被窗口裁剪（有交集即完整返回），截多长归铺轨槽长逻辑；扩窗与否永远是你的裁定，CLI 绝不自动扩。
- **★ 组 plan 时最容易丢的东西**：`cuts`（段内切点）与 `motion`（段级运动量）住在 **`segments[]` 里面**，检索结果本来就带着它们。你**原样搬** `results` 条目就都在；一旦按「我自己写个 start/end/best」的姿势重写 segments，它们一起没了，后果具体是：
  - 丢 `cuts` ⇒ 铺轨的**端点残片收缩空转**（只剩帧网格吸附，还得候选带 `fps` 才生效）——成片上可能出现一闪而过的异景帧；
  - 丢 `motion` ⇒ **高运动降权不生效**（缺席=不可判，不是「平稳」）；
  - 没跑过 `describe` ⇒ 美观度 / 看点 / 模糊降权三条一并不生效（那是配方 B ② 的产物）。
- **两种「没有 cuts」要分开处理**：① 素材的镜头切分 / 剪辑段还没算完 ⇒ `gtrk library status --json` 看进度，没判过的跑 `gtrk library derive <素材>`（零积分）；② 你重写了 segments 把 `cuts` 抹掉了 ⇒ 补算一万遍也不会消，改姿势**原样搬回** `results` 条目即可。
  ⚠️ 告警本身**分不清这两档**——两者在 plan 里长得一模一样（都是 `cuts` 整键缺席）。判别法是**先跑 ①，若告警还在就是 ②**（`matrix lay` 的告警原文里也是这么写的）。
  另注：`cuts: []`（空数组）**不是**「没有 cuts」，那是「扫过了，这段里恰好没切点」，可判且无风险，不会触发告警。

### 配方 D · 理解先行编剧（vlog 式，素材→文稿）

- **适用线索**：**没有文稿**、素材是叙事源头（「帮我把这堆素材剪成片」、旅行胶卷、活动跟拍）。查询不存在，无物可匹配——先理解素材，再由你编剧。
- **命令序列**：
  ```bash
  gtrk matrix index --dirs <素材夹> --project <目录> --json   # 先判理解范围（退出码 5 / 3 按上面的规矩问用户），回执 ok 再往下
  gtrk matrix describe --materials <素材路径列表> --json      # 全量或抽样理解（视频按场景抽帧、图片直传）
  # 你拿着逐场景描述编剧：大纲 → 章节 → 逐章旁白（与用户对话定基调）
  # 旁白定稿 → 走口播管线反填：oralcut/TTS 出口播 → gtrk split → 配方 A/B 反填 B-roll
  ```
- **变奏点**：素材多时先抽样（每夹几条）理解定大纲，定了再补理解入选素材；描述有缓存，二次编排零成本；`>20` 张会有计费确认（1 积分/张），先跟用户对齐预算。

### 配方 E · 三层层叠（企业动线）

- **适用线索**：本地素材不够填、需要栏目概念素材/通用素材补空洞；企业客户三源混用。
- **命令序列**（任意顺序，层序铁律自动保序 local > concept > common）：
  ```bash
  gtrk matrix --local --dirs <素材夹> --project <目录> --lay 2 --json        # 本地层
  gtrk matrix --project <目录> --column <id> --material-class concept --json  # 概念层（internal 矩阵成员口）
  gtrk matrix --project <目录> --json                                         # 通用层垫底填空洞
  ```
- **变奏点**：每层可独立换配方（本地层走 B 先理解再铺）；每层铺完停下让用户看（见「三条业务动线」节）；重铺某层不碰他层。
- **注意**：每轮检索除主 plan `split/broll-plan.json` 外另存本层快照 `split/broll-plan.<层>.json`（local / online / concept / common）——换层检索会覆盖主 plan，要重铺 / 编辑别的层就用它的快照：`gtrk matrix lay --plan split/broll-plan.concept.json`。概念层 plan 带 `source_layer: "concept"`，`matrix lay` 据此铺进概念层（其余层由 `member_type` 推出）；`gtrk patch --candidate` 与 `matrix status` 也连同快照一起找候选。

### 配方 F · 图文混排

- **适用线索**：素材夹含大量剧照/海报/示意图；图片值得上轨（被选中时以图片本体上轨，自动加推拉摇移关键帧）。
- **命令序列**：任意配方照跑——图片默认参与索引/检索/铺轨，`--image-motion` 选推拉摇移挡位（缺省 auto 云端出坐标、按张计费；方式名 / static 本地免费）；`--no-image-broll` 反向排除（零图片上云）。
- **变奏点**：describe 对图片是文件直传理解；用户点名「这张往左推」就改 plan 候选的 `image_motion`；出域与计费口径见「图片候选的推拉摇移」节——**自动挡图片本体会上云**这条差异必须跟用户说清。

### 配方 G · 原片蒙太奇（命中镜头连同前后镜头）

- **适用线索**：用户挑中了某个概念素材镜头，还想要它在原片里前后相邻的几个镜头接成一串（蒙太奇），哪怕那些镜头本身不贴检索词。只有**矩阵成员口的概念素材**有出处数据；实拍、公开口、本地、外网都没有。
- **命令序列**：
  - 精剪补料：`gtrk matrix search "<词>" --neighbors 2 --material-class concept` → 有邻居的结果下面多两行：一行按原片顺序列出整段（命中加方括号，不相接处标 `⋯`），一行是现成的 `gtrk matrix fetch <按原片顺序的 clip_id…>`。邻居和命中一样已记入授予账本，直接 fetch，0 积分。
  - 派单铺轨：成员口缺省就带 `--neighbors 2`，邻居写进 plan 与工程，在客户端 B-roll 面板每段列表底部的「更多」里展开，由用户单张挑选；`--neighbors 0` 关闭。
- **变奏点**：
  - 邻居**不参与自动铺轨**，你也 MUST NOT 把邻居手工塞进 plan 的 `results` 让分配器铺。它们是给人挑的，自动铺会把不贴稿子的镜头塞进槽位。
  - `hit` 多为 null 是正常的：前后镜头本来就不一定和检索词相关；不为 null 说明它也在本次召回池里。
  - 字段名：服务端文档叫 `source`，CLI 的 plan / `--json` / 工程里叫 `source_ref`（`source` 在 CLI 里专指本地素材标记）。

## 裁定线索（判断素材，不是分支条件）

拿到一个活，先过三个判据。它们帮你**倾向**某配方，不是 if-else——边界情况跟用户对话确认。

1. **信息流方向**：成片从素材长出来（素材→文稿），还是素材服务既有叙事（文稿→素材）？
   用户给了完整口播/文稿/解说 → 查询存在，匹配主导（A/B/C）。用户只有一堆素材、叙事尚未诞生 → 无物可匹配，理解主导（D）。「先剪口播再配画面」是前者，「把这堆素材剪成片」是后者——同一个用户两天能各来一次，别拿昨天的路径套今天。
2. **素材可信度**：素材越「野」，理解的前置价值越大。策划过的素材（成片切片/精选夹/云素材库）→ 纯匹配直接吃（A）；下载杂片/用户随手拍（可能混水印、字幕残留、糊片）→ 匹配后理解过一道（B），甚至先 describe 全量过滤再谈其他。判断不了就问用户素材哪来的。
3. **规模 × 决策类型**：几十个镜头 → 描述装得进上下文，你直接读 describe 产物做编排；万级库 → embedding 粗筛必须先行（index/search），理解只花在 top 候选（B 的成本结构：O(候选) 而非 O(素材库)）。「找相似画面」→ 检索足矣；「排叙事/定取舍/避剧透」→ 必须理解物+你裁定（B/C/D）。

再叠两条场景特征：解说与素材同源（影视解说）→ C 的时间窗；素材夹里图片占比高 → F 的口径先交代。

## 零件参数总表

**检索/铺轨主命令**（`gtrk matrix`，云端派单消费为默认路）：全部 flag、取值与缺省看 `gtrk matrix --help`；下表只留 help 里没有的用法规则——何时别带、何时要用户点头、回执怎么读。

| 用户想要 | CLI 怎么传 | 取值 · 默认 | 说明 |
|---|---|---|---|
| 填充门槛 | `--score-floor <f>` | 浮点 0–1 · `0.2` | 卡的是**片段分**（plan 里 `segments[].score`），**不是**每条候选的 `score`——检索结果的整条分与片段分出自不同模型、差得远（整条 0.35、片段 0.19 很常见）。低于不采纳、槽位留空——口播工程里留空处由候选轨补纯黑片；调完必看空洞告警。铺轨告警「整条分过了地板、片段分全低于它」（`lay.floor_hidden`）= 被地板藏起来的候选：按报出的片段分调低地板，或钉选那条 |
| 主轨空洞填充 | `--gap-fill <m>` | `fast` \| `solid`（默认）\| `none` | **仅音频驱动工程主轨**（口播工程不适用零回归）：fast=放宽地板随便填候选→延长相邻颗粒→**跨 beat 借候选**→**次地板补真画面**→仍不够才黑片；借来的画面与本段稿子相关性弱、次地板槽是不到 1.2s 的快切，两者都会在日志里**指名报出**（`kind` 为 `borrowed` / `subfloor`）——那是如实告知，**不是缺陷，别当 bug 上报**；solid=黑片垫齐（精修一眼看出没匹配到）；none=留 gap（客户端主轨磁吸会吸除 gap 致画面与配音错位，慎用）；生效时结果 JSON `lay.gap_fill` 报明细 |
| 放慢补满 | `--speed-fill <on\|off>` | `on`（默认）\| `off` | beat 内空洞先把相邻 B-roll 槽位**统一放慢**铺满（静止且平稳最慢 0.85×、其余最慢 0.9×，只放慢不加速），补不满的再交给 `--gap-fill`；句界对齐的槽起点、图片、直排 / 钉住 / 补洞槽不动。片段写 `speed`、候选轨本就静音不涉音调；结果 JSON `lay.speed_fill` 报放慢了几段几格、补上几秒、最慢多少——**放慢是设计内的补法，不是缺陷**；用户嫌慢镜头拖沓才 `off` 重铺 |
| 编排交给云端跑 | `--arrange <m>` | **按素材来源自动定档，一般不用传** | 铺**自己电脑里的素材**→`cloud`（编排在服务端，按编排量计费）；铺**素材矩阵的素材**→`local`（编排仍在本机、不计费，逐字不动）。`shadow`=本机照跑照铺轨、云端只对拍不采纳。⚠️ 本地素材路上 `--arrange local` **不受理**；云端拿不到产物时**直接报错**，不会换算法把活干完。⚠️ **它不是省钱开关**——矩阵素材要付检索费，两条路都花钱、只是花在不同环节，MUST NOT 对用户说「用本地就不花钱」 |
| 落轨前先质检画音对齐 | `--arrange-qc` | 开关 · 缺省关 | 只查各 beat 的**卡点句**（span.from 领衔句）：画面没给到稿句说的东西就换候选重排，最多 2 轮，到限即交付 + 如实登记残余。零渲染。⚠️ 按帧计费（每卡点句 1 帧/轮），跑前报预估求确认。**默认关，用户没说就别带**。拿不到卡点句（无 dispatch / 重投影降级）时会明说「跳过 ≠ 查过」，别把那条日志读成通过 |
| 先估价再决定跑不跑 | `--arrange-estimate-only` | 开关 · 缺省关 | 走到云端编排的计价确认那一步就停：报出编排量后**成功**返回（`ok:true` + `estimateOnly:true`，不是「被拒绝」），零云端调用、工程零改动。机读值在 `lay.arrange.units` 与 `lay.arrange.scale`。⚠️ 它省的是**云端那一次调用与其计费**（及其后的下载落轨），不是整条链——工程/plan/重投影照样要走。素材矩阵路会报 `applicable:false` 而**不是 0**。与 `--yes` 同给时以它为准 |
| 云端编排请求体存证 | `--dump-request <file>` | 路径 · 缺省不写 | **排障专用，用户没提就别带。** 把**实际上行的**云端编排请求体逐字节落到该文件——服务端**不保存 plan 全文**，所以复现一次调用只能靠它。⚠️ **不能指向工程目录内**（工程会被打包拷走，而它含 beat 名与检索词），传了会报参数错；开 `--arrange-qc` 时每轮各一份（第 N 轮加 `.roundN`）。回执在 `lay.arrange_run.dump_request`。⚠️ 转交这份文件前 MUST 先告诉用户里面有什么，别替他做决定 |
| 外发调参仪表 | `--explain` | 开关 · 缺省关 | 缺省 `lay.dedup` 只出 `emptySlots`（判素材池够不够用，upsell 判据就是它）；本开关再补 `emptySlotsByRefine` / `adjacentWaived` / `hotSlotsPlaced` / `blurrySlotsPlaced` 四个**调参仪表**，人读日志同口径。**不改任何决策**，工程产物逐字节不变。⚠️ 用户问「为什么这颗抖/糊/空」时才带，别缺省开着刷噪音 |
| 已编辑轨强铺逃生门 | `--force-relay` | 开关 · 关 | 用户明确点头才带；raw 登记删除不可恢复 |
| 同素材彻底不二用 | `--dedup-scope material` | `scene`（默认）\| `material` | 收严会加剧空洞，先看 `lay.dedup.emptySlots` |

> ⚠️ **编排档位不是 flag。** `--arrange` 管的是**取数路**（在哪算：本机还是云端），
> 与「怎么排」无关。编排档位（`direct` 高档锚定直排 / `temporal` 中档 / `semantic` 低档）
> 是 **plan 层字段** `beat.arrange_mode`，**由 agent 在图纸层逐 beat 标注**，
> 同一片内可混档。没有 `--arrange-tier` 这种参数，CLI 不猜档位。
>
> 高档还要在同一个 beat 上给 `direct_slots[]`：
> `{ clip_id, clip_st, clip_ed, track_st?, track_ed?, query?, slot_role? }`。
> `slot_role` 二选一——`quote` 引用段（画音逐秒对齐，端点是硬约束，**必须给
> `track_st/track_ed`**）、`provenance` 硬出处段（位置可协商，要精修消端点残片）；
> **缺席 = 按硬出处处置**。越界取值一律拒绝，MUST NOT 静默降级。

**通用三态素材检索零件**（`gtrk matrix material "<词>"`，云端素材库、**下载向**出参；`--scope audio`（BGM）时**缺省连用户本机的即剪素材库曲库一起搜**；`--scope` 等全部 flag 看 `gtrk matrix --help`，下表只留用法规则）：

与上面那张表的剪辑向检索是**并列的第二条线**，出参契约独立（下载向直链 vs 剪辑向 segments），别混用：要 B-roll 段落走 `matrix search`/派单主路，要整条素材（BGM、配图、整条原片）走本零件。

> **2×2 路由矩阵**（身份自动判定，每次运行探一次、不降级不缓存）：
>
> | | external 公开口 | internal 矩阵成员口 |
> |---|---|---|
> | 剪辑向 | `/task/video_clip_search` | `/task/custom/video_clip_search` |
> | 通用三态 | `/task/material_search` | `/task/custom/material_search` |
>
> 成员口搜**全库**（含非商用/概念素材）且 **0 积分**；公开口只含可商用实拍素材、**1 积分/次**。差距不是理论值：Artlist 全库 2397 条音乐 `is_copyright=0`，同一 query 公开口 0 条、成员口 5/5 命中。

| 用户想要 | CLI 怎么传 | 取值 · 默认 | 说明 |
|---|---|---|---|
| 只要可商用 | `--commercial-only` | 开关 · 关（**成员档即全库，这是缺省而非将就**） | **按需收紧的显式开关，MUST NOT 默认带上**（见下方选材口径）：成员口传 `copyright_scope=commercial`；公开口本就只含可商用，该档位会**显式提示**而非静默忽略 |
| 按成片时长挑 | `--min-duration <秒>` / `--max-duration <秒>` | 数字 · 不过滤 | 可单独或组合给；成员口透传服务端 `filters`，公开口无该入参（CLI 按结果 `duration` 本地过滤并提示）；负数 / 上界小于下界=参数错误 |
| 多给几条候选 | `--top-k <n>` | 整数 · `5`（服务端上限 50） | BGM 推荐 3-5 首的量级 |
| BGM 从哪搜 | `--audio-source <all\|library\|cloud\|library-first>` | 仅 `--scope audio` · `all` | `all` 本地曲库与素材矩阵一起搜、按分数统一排序（同一向量空间同一融合公式，分数可比；同分本地在前）· **用户说只用自己的歌 → `library`**（不调云端检索、不计费）· `cloud` 只搜素材矩阵（与之前一致）· `library-first` 本地曲整体排前再接云端。素材库不可用时 `all` / `library-first` 退为只云端并说明，`library` 退出码 4；没配 API Key 时退为只本地 |
| 按节奏挑 | `--bpm <下限-上限>` | 仅 `--scope audio` · 不过滤 | 如 `120-140`（也可 `90-` / `-140`）。**云端结果没有 BPM**，只对本地曲生效：机读 `filters_unapplied` 含 `bpm`、stderr 说明——转述给用户「云端那几首没按节奏筛」 |
| 纯音乐 / 有人声 | `--vocal <none\|any\|male\|female>` | 仅 `--scope audio` · 不过滤 | `none` 纯音乐、`any` 有人声；云端按 `audio_type` 判（`pure` / `song`），**分不出男女声**（`male` / `female` 对云端只按有人声筛，`filters_unapplied` 含 `vocal_gender`） |
| 按情绪挑 | `--mood <词>` | 仅 `--scope audio` · 可重复 | 任一命中；**云端结果没有情绪字段**，只对本地曲生效（`filters_unapplied` 含 `mood`），检索词本身照样参与语义匹配 |
| 从用户给的音乐夹子里找 | `--dirs <夹或文件>` | 仅 `--scope audio` · — | 先过与 `--local --dirs` 同一套范围判定（退出码 5 / 3 / 4，`--analysis-scope` / `--yes` / `--project` 同义），加库时为这批歌**打开「音乐理解」**（估价单列「音乐 N 首 · 共 M 分钟 · 约 X 积分」，按分钟计费）；理解完本地一路只在这些路径里搜，云端照常（只看这些歌加 `--audio-source library`） |

**BGM 两路一起搜的出参**（`--scope audio`）：每条带 **`source`**——`cloud` 的是下面这套云端字段；`library` 的是本地曲 `{source, asset_id, path, title, duration, audio_type, tags, bpm, highlight, score, voice_type, moods, genres}`，**没有 `id` / `download_url` / `is_copyright` / `copyright_label`**（不伪造）：给用户列候选时**本地曲附本机路径 `path`、标明来自用户自己的曲库**，**MUST NOT 说成「可商用」——本地曲的版权由用户自己负责**；铺轨用 `gtrk audio lay --file <path>`（云端候选照旧 `--material <id>`）。顶层另有 `sources`（两路各自在不在、几条、`degraded` 离线只按标签匹配）、`audio_source`、`filters_unapplied`、`score_note`；`material_id` 是排第一的**云端**候选，排第一的是本地曲时另给 `material_path`。

出参逐条（云端）：`{id, note, duration, audio_type, tags, score, download_url, cover_url}`；`audio_type`（`pure` 纯音乐 / `song` 歌曲）与 `accompaniment_url`（song 类现成伴奏直链，零处理成本）**两档通用**；**只有 `is_copyright`（及 clip 的 `material_class`）是成员口独有**——公开口**没有**这个字段，零件如实缺省不伪造，你也别把「没有该字段」读成「不可商用」。`download_url` 带 24h 签名（过期重跑即重签）。

**Pexels 补充（仅 clip / image）**：`--scope clip|image` 时零件缺省另附 Pexels 补充结果，放在 `--json` 出参顶层的 **`pexels_results`** 数组（另有 `pexels_status`，`counts.pexels` 计条数），**不在 `results` 里，也不算候选数**；`--no-stock` 关闭，`audio` 恒不带。

- 补充条目 id 形如 `pexels:video:<n>` / `pexels:image:<n>`，带 `rank`（**没有 `score`**，别拿去和自有结果比分）、`author` / `author_url` / `page_url` / `download_url`；
- 用之前先用 `download_url` **下载落地**再引用（`.gtrk` 不收 url 态素材）；**MUST NOT** 拿 `pexels:` id 跑 `matrix fetch`——补充素材不经同合云授予，CLI 会直接拒绝；
- 引用时 **MUST 保留摄影师署名与 Pexels 链接**（条目的 `author` / `author_url`，以及 https://www.pexels.com）；
- **MUST NOT** 把 Pexels 素材上传到任何对外可检索的素材库或图库（Pexels License 禁止再分发）；
- `pexels_status` 为 `unavailable` / `disabled`，或出参里根本没有 `pexels_status` = 这次补充源没用上，**自有结果不受影响**，照常往下走，不必追问用户。

> ⚠️ **`is_copyright` = 能不能商用，不是「有没有被版权保护」**
>
> ```
> is_copyright: true   → 可商用（自有 ∪ 已授权）
> is_copyright: false  → 不可商用（**不是**「没版权、可随便用」）
> ```
>
> **`false` MUST NOT 读作「无版权、可以随便用」——它恰恰相反。** 决定性反证：概念素材（他人版权物）
> 入库时固定写 `is_copyright=0`；字段若真是「是否受版权保护」，那批必须是 1。
>
> **选材口径按档位分流**：
>
> - **internal 矩阵成员口：缺省搜全库，MUST NOT 自设一道命令面并不存在的闸。** 命令面缺省本就是
>   `copyright_scope=all`，你 **MUST NOT 默认写上 `--commercial-only`**，也 MUST NOT 以「保险起见」
>   为由把 `is_copyright:false` 的候选剔除或降权——「免费搜**全库**（含非商用/概念素材）」
>   正是成员身份买到的东西，在最后一米替他扣下等于把已售出的权益又收回去；
> - **对价是如实标注**：推荐候选时 **MUST 逐条带上 `copyright_label`**（不可商用的就照直写「不可商用」）。
>   放开池子 MUST NOT 连版权状态一起放掉。但这条 **MUST NOT 升级成追问或阻塞**——
>   用户没提商用需求就不必反问，标注完照常往下走；
> - **用户特意说明才收紧**：他明说「只要可商用的」/「这条要商用发布」/「客户商单交付」时，
>   MUST 加 **`--commercial-only`**（传 `copyright_scope=commercial`，出参逐条 `is_copyright:true`），
>   或只从 `copyright_label:"可商用"` 的候选里挑。**「用户没说」MUST NOT 被当成「用户要求收紧」**；
> - **公开口（external 档）没有这个字段**——那不是「不可商用」，而是「服务端已经在源头只放可商用素材」，
>   缺席即无需判，本条分流对它无影响；
> - `--json` 出参里 CLI 会**逐条派生一个人话标签 `copyright_label`**（`"可商用"` / `"不可商用"`），
>   与 `is_copyright` 恒同向、缺席同缺席。**判读以这两个键中的任一为准，MUST NOT 靠字段名去猜。**

**upsell 口径**：`--json` 出参可能带一个**独立顶层字段** `upsell`（人读模式则是末尾一行提示）——**当且仅当**公开口档位且结果不足（0 条或少于请求量一半）时才有，内容是「加入同和新媒体矩阵可免费搜全库」+ 链接。它**不在 `results` 里、不改写任何候选**：原样转述给用户，别把它当成一条素材。成员档恒无此字段。

**本地素材零件**（`matrix index` / `--local`，都先判理解范围，见 §本地素材的理解范围）：全部 flag 看 `gtrk matrix --help`，下表只留用法规则。

| 用户想要 | CLI 怎么传 | 取值 · 默认 | 说明 |
|---|---|---|---|
| 把本地素材交给素材库理解 | `gtrk matrix index --dirs <a,b,...> [--project <目录>]` | 逗号分隔**目录或素材文件** · — | 只理解、不检索。先判理解范围（退出码 5 / 3，见 §本地素材的理解范围）；**单个文件只收这个文件，不拖整个目录**；素材库不可用退出码 4，没有旧索引可回落 |
| 本地检索模式 | `--local` | — | 一律检索即剪素材库：不带 `--dirs` = 全部素材库（带 `--project` 时含本工程只为成片理解的素材），带 `--dirs` = 先判理解范围、理解完再只在这些路径里检索；与 `--column` / `--material-class` 互斥（help 没写，传了直接报错） |
| 这批本地素材怎么理解 | `--analysis-scope <library\|project\|basic>` | — · 不给时达量级退出码 5 | `library` 启用素材库（文件夹整夹加入，以后哪个工程都能搜到）· `project` 只为这次成片理解（同精度同价，不出现在素材库窗口，要 `--project`）· `basic` 只用基础信息（**仅隐私模式下**可选，精度下降）。用户选定后才带，配 `--yes` |
| 只用素材库里某个收藏夹 | `--collection <名或id>` | 素材库收藏夹 · 不限 | 仅 `--local`（可与 `--dirs` 同用）；用户说「只用大理那批」「只用我收藏的」时传 |
| 圈定检索域 | `--dirs <a,b,...>` | 逗号分隔**目录或素材文件** · — | 检索域永远显式可见；绝不与云端结果混合。**传文件即把检索域收窄到该素材**——一稿对一片时钉到那一部片，避免同夹邻片抢候选（检索域能到单个文件；加库只能按目录，见上一行） |
| 铺轨时直接去硬字幕 | `--auto-desub` | 开关 · 关 | 仅 `lay`：给素材库标了「硬字幕」的片段挂客户端去字幕特效、区域预填（不调付费检测）。硬字幕不是删候选的理由——画面好就用 |

> `--rebuild` / `--scene-threshold` / `--stability-threshold` / `--decode-path` / `--proxy-width` / `--proxy-scaler` 已随旧本地索引移除，传了报参数错。切点、运动量与可用区间来自素材库的剪辑段判定：`gtrk library status` 看判没判完，没判过 `gtrk library derive <素材>`。

**理解零件**（`gtrk matrix describe`，三输入形态）：全部 flag 看 `gtrk matrix --help`，下表只留省钱与确认的规则。

| 用户想要 | CLI 怎么传 | 取值 · 默认 | 说明 |
|---|---|---|---|
| 只理解前 N 条 | `--top-k <n>` | 整数 · 全部 | 每 query 限量（省钱：只理解会认真考虑的候选） |
| 跳过确认 | `--yes` | 开关 · 关 | 将实际调用 >20 张才触发确认（预估积分明示）；internal 豁免免确认仅提示 |

理解产物形态：`{desc(≤200字中文描述), tags[], mark(0-100 质量分), usable_flags{watermark, text_overlay, black_border, blurry}, at_sec(射程锚点)}`。**缓存即钱**：产物按（素材, 帧时刻）落本地索引库，同帧重复 describe 零调用零计费；素材内容变了（size:mtime 指纹变）该素材缓存自动作废。

**⚠️ 一条 describe 只代表一段，不代表整条候选**（`--plan` 形态）：每个候选**只抽一帧**（`segments[0]` 的 `best`），这条判决的有效射程就是**那一帧所属的那一个 segment**。`at_sec` 就是那一帧的时刻（**素材时基**秒，与 `segments[].best` 同轴——注意与 `beats[].anchors[].at_sec` 的**工程轴**秒同名不同轴，别换算）。缺这个字段的旧 plan 按 `segments[0]` 推定，**不外推到全部段**。

- 命令跑完会报告「理解覆盖率：N 帧 / M 段 = X%」（`--json` 读 `describe_coverage`），**M 是段数不是候选数**——别把「注入 N 条 result.describe」读成「这 N 条候选都看过了」。
- 量级示例：843 个候选中只有 32 段被抽帧理解时，覆盖率是 3.8%；覆盖率低时必须按段说明射程，不能外推到整条素材。
- 转述给用户时 MUST 按段说：「这条候选的 X–Y 秒那一段有字幕」，MUST NOT 说成「这条素材有字幕」。要判更多段就得多抽帧 = 多花钱（1 积分/张），是否加抽由用户拍板，CLI 不替他加。

**plan 消费零件**（`gtrk matrix lay --project <目录>`，读 `split/broll-plan.json` 按 plan 现值铺轨、不重新检索；其余铺轨参数与主命令同义）：

| 用户想要 | CLI 怎么传 | 取值 · 默认 | 说明 |
|---|---|---|---|
| 显式指定 plan 文件 | `--plan <path>` | 路径 · 上述默认 | 配方 C 自己组的 plan 从这进。⚠️ 组的时候把检索返回的 `results` 条目**原样搬**——`cuts` / `motion` 住在 `segments[]` 里面，自己重写 segments 就把它们丢了（后果：端点残片收缩空转、高运动降权失效，见配方 C 要点） |
| 美观度参与排序 | `--mark-weight <w>` | 浮点 0–1 · `0`（关闭） | 仅 `matrix lay`：候选融合分 = `sim×(1-w)+(mark/100)×w`，mark 取 describe 理解缓存（素材内**就近帧**命中）；无缓存候选**中性**（融合分=sim，不惩罚不加分、绝不变相剔除）；score 地板仍只看原始 sim。**零件不裁定：默认关（0 时排序与产物逐字节零回归），开不开、开多大由配方/你裁定**——先 describe 过一轮才有 mark 可用（配方 B ② 之后开才有意义），开启时结果 JSON `lay` 含 `mark_weight/mark_hit/mark_neutral` |

## plan 编辑口径（法定通道的边界）

`broll-plan.json` 你可以放心编辑，`matrix lay` 按现值消费，**绝不因「与原始检索结果不一致」拒绝**。但有白名单：

**可编辑面**（随便动）：
- `results` 数组：**删条**（剔除不能用的候选）、**重排**（调优先级——池内按 score 排序，同分时按数组顺序，所以重排只在同分时决定先后，主要配合删条用）；
- `segments` 数组：**删段**（某命中段不想要就删）；
- `result.describe`：增删（describe 命令注入的，你也可以手写笔记进去）；
- `result.pinned: true`：**钉选**——是**落位保证**，不只是排序特权。但它保证的是落得上，**不保证落在第几槽**：钉选按整条 result 生效，钉选段一律排到同 query 最前，钉选段之间仍按 score 排。它豁免四条自动护栏：①派单负词 `excluded_hint`、②`--score-floor` 分数地板、③不二用抢占（钉选段不会因为**别的候选**占了同一把消费键而落不上；但同一个「候选+段」对仍只落一次）、④紧邻跳剪避让（钉选相邻照落，也不计进 `dedup.adjacentWaived`）。
  **不豁免的三条**：`--no-image-broll`（零图片上云是硬承诺，图片候选连 pinned 也进不来）、同 beat 跨轨素材归属互斥（那条给的是备选面——钉选占满每条轨，`--lay N` 就退化成 N 条一样的轨）、主轨 gap 快速填充的兜底档。
  钉多了仍可能打架（供长不足/位置冲突），让位名单在结果 JSON `lay.pinned.yielded` 与告警里**逐段**明示。
- beat 的 `anchors`：**关键词锚**（拆分稿圈定、plan 检索时内插 `at_sec`）——`[{keyword, utterance, at_sec, query}]`，lay 把锚 query **原始 sim 最高的合格命中**（原始检索相似度，**不是** mark/highlight 融合分——`--mark-weight`/`--highlight-weight` 在锚槽退为同 sim 时的 tie-break）钉在 `at_sec−0.5s`（时长 min(命中段, per_shot×2)），其余槽位在锚点分割的区间内序贯填充。**锚预留优先于普通序贯槽消费**：铺轨前先为每锚锁住其 sim 第一名（每锚至多 1 对，落位或降级后立即释放），前序 beat 的泛化普通槽拿不到它；取不到第一名时锚 outcome 会**如实报名次与去向**（落的是第几名、第一名被哪个 beat/query 取走），MUST NOT 静默当成钉准了。可编辑：**挪 `at_sec`**（微调卡点时刻）、**换 `query`**（换锚画面）、**删锚**（整条删除）；`at_sec:null`=内插失败态，lay 按降级普通槽处置。锚 query 池内有 pinned 候选时**用户钉选优先占锚槽**。
- beat 的 `per_shot_sec`/`requested_shots`（节奏锚，影响槽长档位）。

**落槽顺序（池序）**：同一 query 的候选段先排序，再逐槽取用。顺序是：钉选置顶 → score 降序（开了 `--mark-weight` / `--highlight-weight` 时按融合分；`motion.p50` 超 0.05 的高运动段降 0.02、describe 判糊的段降 0.03）→ 同分按 `results` 数组顺序、同一 result 内按 `segments` 顺序。每个槽取这个顺序里第一个合格的段（没被用过、供长够、不撞紧邻跳剪避让），多条 query 时槽位按 query 轮转。本机与云端编排同一口径。⚠️ 本地 result 的 `segments` 必须保持 score 降序，否则 `matrix lay` 整单拒绝。`score` 是检索给的相似度，平时别改；唯一的例外是出片 QC 换段，照下文「出片 QC 交回来的换段」第 4 步改。

**不可编辑面**（动了会被 `matrix lay` 校验拒绝并指名字段）：
- `clip_id` / `local_path` / `url`：素材身份与来源是检索产出，改了必错（`local_path` 指向不存在的路径会被拒——可移动盘先挂载再 lay）；
- 几何字段（`duration`/`width`/`height`/`fps`）与 `segments` 内部几何（`best` 必须落在 `[start,end]`）；
- 结构形态（`plan_version`/`beats`/`queries`/`results` 的数组性、`pinned` 必须是布尔）。

坏 plan 的拒绝是**整单拒绝+逐条明示**（防误铺），改好重跑即可；plan 与已下载代理都还在，拒的只是这一步。

## 计费速查

| 零件 | 单价 | 计费形态 | internal 豁免 | 备注 |
|---|---|---|---|---|
| 本地素材理解（`--local --dirs` / `matrix index`） | 按素材库价目（画面理解按帧 + 台词按分钟） | 引擎估价，没带 `--yes` 只报价（退出码 3）；**价格以运行前估价为准，别写死** | 按素材库口径 | 已理解过的内容不重复计费；`--local` 检索本身零积分 |
| describe（`matrix describe`） | **1 积分/张** | **异步任务**（提交预扣→完成结算，失败自动退款），无会话 | ✅ 同上（豁免时 >20 张护栏免确认仅提示） | 缓存命中零调用零计费；>20 张确认护栏（`--yes` 跳过） |
| 通用素材检索（`matrix material`） | 公开口 **1 积分/次**；矩阵成员口 **0 积分** | 同步返回按次计费（成员口 0 元也照留痕带 task_id） | 看的是 **matrix_member_type**（走哪个口就按哪个口计价，非 gc 豁免维度） | 云端检索双口；剪辑向 `matrix search` 同款口径（成员口 0 元、公开口 1 积分/次） |
| 图片推拉摇移自动挡（`--image-motion auto`，缺省；云端 `image_move` 出坐标） | 价目键 `image_move_local`，**运行前查价、别写死**（与出视频同一行） | 按张计费；同用户同图同比例云端去重不重复扣费 | **internal 不豁免、照常计费**（走标准任务计费链路无 gc_member_type 豁免；豁免只存在于 embed/describe 两个原子口） | 本地计划缓存 `~/.gitruck/camera-motion-plans/` 命中零调用；铺轨前有预估确认（`--yes` 跳过，拒绝=整轮中止）；方式名 / `static` 零积分 |
| 图片渲成运镜视频（`--image-motion video`，逃生门） | 同上一行价目键，运行前查价 | 按任务计费 | 同上 | 工程内同图同参恒复用不再扣费；铺轨前有预估确认 |

- 豁免看的是 **gc_member_type**（同合云内部成员），与检索档位 `matrix_member_type` 是两个维度——`memberType:"internal"`（检索口）≠ 计费豁免，别混。
- 量级参考：全量索引 5000 帧 ≈ 500 积分 ≈ 5 元；describe 50 张候选 = 50 积分；增量都只按新增算（索引指纹增量、理解缓存命中）。

## 你在成片管线里的位置（SOP 第 ③ 步 · B-roll 底轨阶段的影视/本地素材腿）

成片是**有序 SOP + 用户检查点**，不是并行一次铺完。全链：

> ① `oralcut` 剪口播 → ② `split` 拆分派单出 `dispatch.json`（含版式窗口）→ **③ B-roll 底轨全铺齐**（**`matrix` 铺影视/本地素材（你在这）** + `/gtrk-ai-drama` 写稿→出片（内置流程 / 制片工作台 / 自己出）→`gtrk ai-drama lay` 回填，**两条腿同一阶段**）→ **用户 opencut 调整/挑选** → ④ **全局抽帧检查画面构图** → ⑤ `subtitle lay` 上字幕 → ⑥ `/gtrk-composite` 合成（版，含满屏卡）→ ⑦ `mg` 铺叠层 → `render` 收口。BGM 不受顺序约束；位次正本 `production-order`，口径见《成片型图纸公约》§二⁗「画面三层」。

**为什么 B-roll 整个阶段最先**：**AI 情景片段属于底轨 B-roll 画面家族，不是叠层**——合成（版）和 MG（叠层、满屏卡）都排在底轨之上。它们的排版决策是「因势象形避主体」，**依赖底轨的最终画面构图**；三源（影视/本地/AI）没落齐就做合成或产 MG，等 AI 片段回铺后避让必然错位、甚至盖住 AI 画面主体。版式窗口里的 B-roll 照常铺：合成会把它当槽位画进去。

> ⚠️ 旧序（MG ④ 在 AI 情景动画 ⑤ 之前、理由写「越往后叠得越上层」）**是把「工序次序」误当成了「图层次序」**。工序上 AI 片段必须先落位；图层上它本来就在底轨。

铺完**必须停下等用户在 opencut 里挑选/调整**（关键检查点），不要一口气往下冲。

**前置**：需要跑过 `gtrk split` 的产物目录（`split/dispatch.json`）。`film_broll` 空 = 本片没有影视/本地素材腿 → 跳过本步，看 AI 情景片段腿（`dispatch.ai_drama` 非空则交棒 `/gtrk-ai-drama`），两腿都空才直接进 ④ 全局抽帧检查。`gtrk` 找不到 → `npm i -g @gitruck/cli@latest`（外部 agent 的前置；内置 agent 已具备，跳过）。用户先在 opencut 手调过切点也不怕——命令每次都现场重投影 beat 窗口，微调口播轨不用重跑 `gtrk split`，只有拆分稿本身变了才要。

**业务分离**：本框架 skill 不硬编任何栏目审美。B-roll 的 `queries` 在 ② 拆分时已写进派单（不触发生产 skill）；栏目只供检索偏好（`--column`，internal 口生效）。档位由命令自己探（结果 JSON `memberType`），external 口固定 real_shot + 可商用素材。

## 本地素材检索模式要点（`--local` / `matrix index`）

### 默认用素材库（即剪客户端）

- **用户的本地素材默认在即剪素材库里**（用户在客户端素材库窗口加的目录，客户端后台建好索引；与素材库窗口、内置 AI 同一份）。铺本地 B-roll 直接 `gtrk matrix --local --project <目录> --json`，**不带 `--dirs`、不用另建索引**；检索结果 `source:"library"`，其余字段与旧本地索引逐字段同形（`clip_id` = `local-<16>`、`local_path`、`segments` 带 `cuts` / `black` / `motion` 三态语义同下），铺轨、换段、plan 编辑照本手册原样做。
- 用户说「只用某个收藏夹的素材」：加 `--collection <名或id>`；想先看看素材库里有什么、或用户说「用我在素材库里选中的那几段」，用 `gtrk library search` / `gtrk library selection`（见 `/gtrk-library`）。
- 素材还没理解完、目录离线（移动盘没插）时搜不到它们：`gtrk library status --json` 看进度与在线状态，如实告诉用户，别改去手动建旧索引绕过。
- 素材库的分数是素材库自己的口径（0–1，素材库已按精度档过滤）；铺轨照常套 `--score-floor`（看的是排名分，与云端编排同口径）。
- **钉检索域用 `--dirs`**（解说链「一稿对一片」）：`gtrk matrix --local --dirs <夹或文件,...> --project <目录> --json` 先判这批素材的理解范围（下一节），理解完再**只在这些路径里**检索；**传文件即把域收窄到那一条素材，也只理解那一条**（不再拖整个目录）。`--collection` 可与 `--dirs` 同用。
- 素材库不可用（没装即剪客户端 / 没打开过，报「素材库不可用」，退出码 4）：**直接报错，没有旧本地索引可回落**——请用户安装 / 打开最新版即剪客户端。报「素材库引擎太旧」时请用户**升级到即剪客户端 1.5.7 及以上**（本地素材成片要它）。
- **剪辑段就绪**：带 `--project` 检索时，素材库会标出剪辑段还没算完的素材，gtrk 先就地 `gtrk library derive`（零积分）再搜；补不上的会在日志里点名并说明精度影响——如实告诉用户，稍后重跑即可。
- **硬字幕 / 黑边不是删候选的理由**：本地素材默认不调豆包看图；画面好就用，铺轨后靠客户端去字幕（`--auto-desub` 可直接挂上）、放大裁黑边处理。只有水印暂无免费识别，必要时 Agent 看图提示。
- **可用区间（剪辑段）**：素材库里做过剪辑段判定的素材（客户端空闲时自动跑 `gtrk library derive`），候选段带 `edit`：`usable` 是可用区间、`waste` 是废段（甩镜、过黑、过曝、冻帧、人工标废为硬废段；`soft:true` 的跑焦 `defocus`、剧抖 `shake` 只降权）。判据 1.1.0 起 `edit` 还带 `smoothness`：`grade` 为 `locked` / `smooth` / `light_shake` / `heavy_shake`，`needs_stabilize: true`（只有轻抖）的段铺上之后可以交防抖；剧抖不交防抖，能换就换。编排现在还不按平滑度排序（剧抖只经 `shake` 软废段吃一点降权），用户嫌晃时手动换段。铺轨只在可用区间里取窗、不落进硬废段，可用区间为空的段不用；带 `edit` 的段不吃高运动降权。用户问「这条素材哪段能用」就读 `edit`，别自己看片判。

### 本地素材的理解范围（`--local --dirs` / `matrix index`）

从用户本地挑素材，**素材必须先经素材库完整理解**（可见来源或「只为这次成片」的隐藏来源），不拿文件名、单张描述凑合。命令先问引擎 `scope-check`，按退出码走：

| 退出码 | 意思 | 你怎么做 |
|---|---|---|
| 0 | 都理解过了（或刚按做法理解完） | 直接用结果 |
| **5** `needs_scope_choice` | 这批达到**引擎给的**建议启用素材库的量级（cli 与 skill 都不写数字） | 照 stdout 机读行的 `choices` 出**两选项卡**：「启用素材库（文件夹里共 K 个文件，约 X 积分）」/「只为这次成片理解（约 Y 积分）」，`message` 是现成的白话。用户选定后带 `--analysis-scope <library\|project> --yes` 重跑。没给 `--project` 时只有「启用素材库」一个选项 |
| **5** `needs_privacy_choice` | 客户端开着「只在本机处理」，无法上云完整理解 | 明说「挑素材精度会下降」，让用户选：去客户端关掉隐私模式后重跑（gtrk 代开不了），或带 `--analysis-scope basic` 接受只用基础信息（结果标 `degraded:true`）。**MUST NOT 静默降级** |
| **3** `needs_yes` | 没达量级（直接按「只为这次成片理解」），但要计费 | 报价给用户，点头后加 `--yes` 重跑 |
| **4** | 素材库不可用 / 太旧 | 请用户安装或升级即剪客户端（1.5.7 及以上） |

- 用户选过「只为这次成片理解」后，**同一工程同一批素材不再推荐素材库**（引擎按工程记，换对话也认）；只有新加入且自身达量级的那批才会再问。
- 两种做法**精度与价格一样**；「只为这次成片理解」的素材不出现在素材库窗口，素材库侧栏「成片用过的素材」能看到，以后想留就在客户端里升级为素材库。
- **后台跑**只能在用户确认之后，且回头 MUST 看退出码与回执：0 之外一律当没理解完，别直接去检索。
- 用户亲手加库（`gtrk library index add …`）就是「启用素材库」，原样转发、不走这一问（见 `/gtrk-library`）。
- 以前用 gtrk 旧版建过本地索引的，首次运行会提示一次 `gtrk library legacy import`（同一向量空间、零成本搬进素材库）。
- 图片一视同仁可检索可铺轨（`kind:"image"`）；被选中时以图片本体上轨并加推拉摇移关键帧（自动挡**图片本体会上云**，见下节）。
- 含本地 B-roll 的工程云渲会被提交口直接拒绝（`local_broll_cloud_render_rejected`）——走客户端本地出片或 `gtrk render`。
- describe 端点连不通（`describe_endpoint_unreachable`）：查 `~/.gitruck` config `describeUrl` / env `GITRUCK_DESCRIBE_URL`；CLI 绝不回落第三方端点。

## 图片候选的推拉摇移（出域口径必读）

图片被选中时**片段直接引用图片本体**，推拉摇移写成关键帧（`clip_keyframes` 的位置 / 缩放四条通道 + `camera_motion` 来历字段），在即剪里可开关、可换方式，导出剪映 / PR 也带关键帧。`--image-motion` 选挡位，`broll-plan.json` 候选的 `image_motion` 可逐张覆盖（取值同下，`video` 除外）：

| 挡位 | 谁定方式与坐标 | 图片上不上云 | 计费 |
|---|---|---|---|
| `auto`（缺省） | 云端识别主体、选方式、出坐标（`image_move` 带 `output=plan`，不渲视频） | **上云**（主体识别） | 按张，运行前查 `image_move_local` 单价 |
| 方式名（26 种，同 `gtrk tool image_move --motion`） | 本地算 | 不上云 | 免费 |
| `static` | 不加运镜（静态图） | 不上云 | 免费 |
| `video`（逃生门） | 旧形态：图片渲成运镜视频入轨 | 上云 | 按张 |

- **自动挡图片本体会上云**（做主体识别）——与视频素材「本体不上云」不同，跟用户交代本地模式时必须说清。不愿上云 → `--image-motion static` 或指定方式（本地免费），或 `--no-image-broll`（连图片都不要）。两种透视缩放要主体检测，只有自动挡会选到，指定方式时用不了。
- **计费**：铺轨前汇总确认（`--yes` 跳过；拒绝=整轮铺轨中止、零出坐标请求，`reason:"camera_motion_billing_declined"`，plan 照常可用）；单价查不到时照样要确认，文案写「以实际扣费为准」。**MUST NOT 未经用户同意就带 `--yes`**。
- **复用不重复扣费**：计划按「图片内容 + 画布比例」缓存在 `~/.gitruck/camera-motion-plans/`，同图同比例再铺零调用；缓存没有时云端去重也不会重复扣费（回执 `dedup_hits`）。
- **需要填充的图**（竖图放横画布等）：片段底板写模糊底；云端渲视频时背景会跟着动，这里背景是静止的模糊底。
- **失败降级=静态图片上轨**（不扣费），明细在 `lay.camera_motion_failures`；重铺自动重试。
- **读结果**：`camera_motion_billing:{requested, reused, dedup_hits, failed, charged, estimated_credits, charged_credits, unit_price}`——`charged` 非零要如实告诉用户扣了多少积分（`charged_credits`；单价查不到时为 null，说「以实际扣费为准」）。
- **交付话术**：「图片上加了推拉摇移（写成关键帧），在即剪里选中图片，在属性『基础』页的『推拉摇移』可以关掉看原图、换方式；竖图放横画布时背景是静止的模糊底。」
- **本地 `gtrk render` 与云端出片不呈现关键帧**（图片在这两条路上是静止的）：要用它们出片且要图片动起来，铺轨时加 `--image-motion video`（旧形态，见下）。
- **`gtrk patch` 认得运镜**：裁剪 / 分割带推拉摇移的图片时按计划重算（整条轨迹走完、分割两段各取一截），客户端打开不会标「已手动调整」；换素材（`patch replace`）去掉运镜。

### `--image-motion video`（旧形态：图片渲成运镜视频）

- **计费**：按张（运行前查价），铺轨前汇总确认（拒绝 `reason:"image_move_billing_declined"`）。

- **★ 本地素材铺轨现在默认走云端编排，也要钱（按「编排量」计）。** 你在**无 TTY** 的环境里跑，
  CLI 问不到人 ⇒ **整轮铺轨中止**（工程零改动、plan 照常可用）。本地编排那条路已关死，没有备用算法可退。
  所以：跑之前先把预估编排量与花费**告诉用户、拿到他的同意**，再带 `--yes` 重跑；
  **MUST NOT 未经同意就带 `--yes`**（那是替他花钱），也 **MUST NOT 看到回落告警就当没事发生**
  （那等于默默把他降级到冻结的本机算法）。想先看看要花多少，用 `--arrange-estimate-only` 单独估一次（零调用、零改动，数在 `lay.arrange.units`）；要兜上限用 `--arrange-cost-cap`。
- **缓存零重复计费**：产物落工程 `assets/broll-move/`（材料 id=`broll-local-<图hash>-mv<参数指纹>`），同图同参恒复用；跨工程会重新生成。
- **参数定死统一档**：duration 恒 5s（槽长 >5s 取 ceil，钳 [2,12]）、画布=工程 video_size、入轨按槽长裁剪——统一档就是为了缓存命中与重铺画面不跳。
- **失败降级=静态图片上轨**（不换内容不留黑），明细在 `lay.image_move_failures`；重铺自动重试运镜。
- **读结果**：`image_move_billing:{generated, reused, estimated_credits}`——`generated` 非零要如实告诉用户扣了多少积分；`estimated_credits` 为 null 表示单价没查到。

## 三条业务动线与层序铁律（多源分批铺轨必读）

**层序铁律（写死，无配置项）**：B-roll 轨按来源分三层带，渲染遮挡自上而下恒为 **本地（local）> 栏目概念（concept）> 通用（common）**，与铺轨先后无关。换层重跑他层轨号整体平移是预期行为，内容零扰动。

**不二用与宁空不重复（防审美疲劳铁律）**：单轮铺轨一个素材单元全局只用一次（云端按切片、本地视频按场景、图片按文件；`--dedup-scope material` 收严）。候选枯竭宁空不重复（留空走黑底），空洞数在 `lay.dedup.emptySlots`。**跳剪豁免**：同素材相邻槽位只有源画面头尾差 <2s 才避让；≥2s 属合法叙事照铺（`lay.dedup.adjacentWaived` 记枯竭放行数）。

**三条动线（分批执行，每层铺完停下让用户看）**：
1. **只铺本地**（个人创作者主线）：`--local` 铺 → 看效果 → 调参重跑，重铺只剥本地层。
2. **本地打底 + 通用垫底填空洞**：本地先铺（`--local --lay 2`）；空洞多 → 不动本地层，补跑一轮云端通用检索，自动垫到本地层之下。
3. **企业级三层**：即配方 E。

存量工程首次重铺的过渡口径：层带引入前的旧自产轨没层登记——`broll-local-` 前缀轨自动归 local 照剥；其余保守不剥并告警（指名 track_index）。

## 执行（每次都带 `--json`）

> **产物落点纪律（MUST · 全文见随包 `AGENT.md` 同名一节）**：交付物只写入工程目录或用户显式指定的输出路径；引用媒体用原路径，不复制到 agent 工作目录；不交付的临时文件放系统 temp，用完即删。
> 交付物 MUST NOT 先写 agent 自有目录再拷进工程；中转本身即违规，体积不是豁免理由。
>
> **在即剪内置 AI 里**：只能写当前工程目录——`matrix search` / `matrix material` 要落盘时 `--out` 指向工程目录里的文件，`matrix fetch` 缺省的 `./matrix-fetch/` 已在工程目录（工作目录就是工程目录）；`--out` 指到工程外会被宿主拒绝。搜到的配图要给用户看时，在回复里用 `![说明](相对工程目录的路径)`。

```bash
gtrk matrix --project "<split 产物目录>" [--lay N] [--score-floor F] [--top-k K] [--column <id>] --json
```

- `--json`：人读日志走 stderr，成功时 stdout 只有一行结果 JSON：
  `{ ok, mode:"plan", memberType, columnId?, planPath, lay:{ refused, laidTracks:[…], laidClips, removedTracks:[…], keptEditedTracks:[…], blackTrack, blackBedHoleSec, blackBedHoles:[…], dedup:{scope,emptySlots}（**调参仪表四件只在 `--explain` 时才出**）, signal_coverage?:{mark?:{hit,neutral,coverage},highlight?:{hit,neutral,coverage}}, pinned?:{requested,placed,yielded}, anchors?:{planned,pinned,degraded}, anchor_details?:[{beat,keyword,at_sec,track_st,clip_id,status,reason?}], arrange_run?:{calls,source,mode,fallback?,units_total,billed,idempotency_recorded?,diff_count?,diffs?:[…],rounds:[{round,mode,source,fallback?,units?,idempotent_replay?,idempotency_recorded?,diff_count?}], dump_request?, dump_request_files?}, downloads:{preview,raw,reused,failed} }, integrity:{…}, reprojection:{…}, counts:{ beats, queries, results, errors } }`
  （`--lay 0` 时无 `lay`；`search` 模式 `{ ok, mode:"search", results:[…], counts, outPath? }`；`matrix lay` 模式 `mode:"lay"` 且 `counts.queries` 恒 0——零检索；`matrix describe` 模式 `{ ok, mode:"describe", described, cached, called, failed, credits_estimated, exempt?, planPath?/injected?, describe_coverage?:{frames,segments,ratio,image_candidates}, items? }`）
- **拒铺结局**（候选轨已被用户编辑）：stdout 出 `{ ok:false, refused:[…], reason:"tracks_edited", planReusable:true, … }` 且非 0 退出——不是命令失败，plan 已产出，处置见下表。
- **命令失败**（缺派单、鉴权失败、全部 query 失败、参数越界、坏 plan 被 lay 拒）→ 非 0 退出、报错在 stderr、stdout 无 JSON。先看退出码，把 stderr 报错如实回给用户。
- 检索分钟级，耐心等返回。

## 跑完读结果、给用户交代

读 stdout 那行 JSON（字段按需读、读前判空），别只回「铺好了」：

- `counts`：几个 beat、几条检索（几条失败）、几条候选——一句话概括盘子大小。
- `memberType`：internal=矩阵成员口（栏目偏好/concept 生效）；external=通用口（固定 real_shot + 可商用）。
- `lay.laidTracks` / `lay.laidClips`：铺了几条候选轨、几个颗粒（不含空档补片 / 黑底轨）。
- `lay.bed`：底板形态——`fill`（缺省：候选片段自带纯黑底、空档在候选轨内补黑）/ `track`（`--black-bed` 旧形态）；`lay.bed_fill` = 补了几段、几秒。
- `lay.flash_gaps`（fill 形态口播工程才有）：短于 1.2s 的空档（片段间 1–2 帧缝、锚点前的空档）会在源窗余量内并进相邻片段，`absorbed` 是并掉的；`kept` 是余量不够、照旧补黑的——**成片里会闪**，非空就逐段报给用户（beat / 轨 / 区间 / 差多少余量）。
- `lay.blackTrack`：黑底垫轨轨号（只有 `--black-bed` 才有，缺省 null）。
- `lay.blackBedHoleSec` / `lay.blackBedHoles`：**纯黑时段**（没有任何 B-roll、靠黑片压住口播的段落；两种形态数值相同），恒全量不按阈值过滤——非零就主动报（哪个 beat、几秒、在哪），这是粗剪期既定取舍不是故障。
- `lay.removedTracks` / `lay.keptEditedTracks`：剥了哪些旧自产轨 / 因「你编辑过」保留未剥的轨。删了什么必须跟用户说。
- `lay.dedup`：`emptySlots`（宁空不重复的空槽数——多了是该补料或走动线②的信号）、`adjacentWaived`。
- `lay.pinned`（有钉选才出现）：`requested/placed/yielded`——三个数**按段计**（键 `<clip_id>@<段内锚点毫秒>`）且同分母，`placed + yielded === requested` 恒成立。整片单素材的工程（二创：一条长视频钉多处引用）全靠这个粒度才看得出「钉了 5 段只落了 1 段」。`yielded` 非空要**逐段指名**哪些没落上（stderr 也有告警）。
- `lay.signal_coverage`（开了 `--mark-weight` / `--highlight-weight` 才出现，**只出开了的那一维**）：`coverage = hit/(hit+neutral)`，分母是参与融合的候选**段**数。
  覆盖率低不等于「没 describe」——一个素材通常只有一个时间点有描述行，离它太远（>15s）的段就近命中不上，**素材越长覆盖率越低**。所以：`coverage` 为 0 ⇒ 本片确实没理解过，去跑 `matrix describe --plan`；`coverage` 偏低但非 0 ⇒ **重跑 describe 不会改善**，如实告诉用户「信号只对这 N% 的候选段起了作用，其余按中性、排序主要还是语义分」，别让他以为加权在全面生效。
- `lay.anchors` / `lay.anchor_details`（拆分稿圈了关键词锚才出现）：`planned` 钉位数 / `pinned` 用户钉选占锚槽数 / `degraded` 降级数——`degraded` 非零要按 `anchor_details` 指名哪个关键词没锚上及原因（无合格命中/文本漂移/窗口不足），提示用户该处「听到关键词看到画面」的卡点没兑现、可换 query 或补素材后重跑。
- `lay.downloads`：`raw` 原片回落 / `failed` 掉槽位非零时提一句。
- `lay.arrange_run`（**本地素材路**才出现；素材矩阵路与总闸压回本地时**整键缺席**）：这一轮**云端编排**的账与归因，MUST 主动读、别当噪声跳过。⚠️ 它与 `--arrange-estimate-only` 出的 `lay.arrange` **不是同一个东西**：那个是零调用的**本地预估**，这个是**服务端复算的实收量**，MUST NOT 拿去互相核账。
  - `fallback:"self_check_failed"` ⇒ **MUST 主动告诉用户**：这一轮云端产物被弃、已花掉 `units_total` 编排量、成片走的是本地编排；并把 `diffs` 前几条贴给他 / 反馈给我们（`diffs` 是**全量**，机读面不截断）。成片**没问题**（`ok` 仍是 `true`），但这笔钱花得不明不白。
  - `fallback:"decision_pin_mismatch"` ⇒ 两侧跑的**不是同一版决策算法**，产物不可比而非「算得不一样」。告诉用户服务端版本与本机期望版本这两个数，让他稍后重试；持续如此就反馈给我们。这一档**没有** `diffs`（根本没比过）。
  - `fallback:"unreachable"/"rejected"/"malformed"` ⇒ 没拿到可用的云端产物；`diff_count`/`diffs` 会**一起缺席**（那是「压根没对拍成」，不是「对拍过且一致」）。
  - `mode:"shadow"` ⇒ 成片走的**本来就是**本地产物（设计如此，不是回落、没出事），但云端那一次**照样计了费**⇒ MUST 如实报 `units_total`，**MUST NOT** 因为 `source:"local"` 就说「没走云端」。
  - `units_total > 0` ⇒ 如实报花了多少；`billed:false` ⇒ 全部命中服务端幂等回放，本轮**零新增计费**，别吓唬用户。
  - `idempotency_recorded:false` ⇒ 幂等登记没写成，**提示用户重发会重新计费**（别建议他「重跑一次试试」）。
  - `rounds` **恒在**（开 `--arrange-qc` 时不止一条）：逐轮的账在这里，`units_total` 已按轮累加并跳过回放轮。某轮的 `units` 缺席 = 那一轮「已计费但服务端没告诉我们计了多少」，**MUST NOT** 读成「那轮没花钱」。
  - `dump_request`（只在带了 `--dump-request` 时出）：上行请求体的落点。**服务端不留 plan 全文**，所以这份文件是复现这次调用的唯一凭据。写了不止一份时另出 `dump_request_files` 全量清单——**按它读，MUST NOT 自己按命名规则拼后几轮的路径**。
  - 服务端**频率保护**（按 key 限流 / 相似请求指纹，同回 HTTP 429）⇒ CLI 先按限流窗口对齐等待并重试，仍不通过才落到 `fallback:"unreachable"`，**零执行零计费**。此时报错原文里带的是服务端说法（「频率保护」而非「端点不可达」）——MUST 照那句转述：**不是余额问题、也不是请求写错了**，隔一会儿再来，或先用 `--arrange-estimate-only` 只看规模。⚠️ MUST NOT 建议用户立刻连着重跑（那只会把窗口撑得更满）。
- `integrity`（素材落盘自检，只在真写回过时出现）：`dangling` 悬空引用全量清单；`danglingReferenced`（时间线上没素材可放）与 `danglingOrphan`（只挂在 materials 里）严重度差一个量级，**分开说**；`external` 绝对路径找不到文件另一档。告知不拦阻，别自己删素材。
- 单 query 失败是局部化的（`counts.errors>0` 但 `ok:true`）：如实说哪几段没检到。
- 工程缺失/非 v1 → 告警跳过铺轨但仍产 plan（`lay` 字段缺失）。
- `reprojection.degraded:true` → 已降级至派单快照时码，照 `reason` 给出路（transcript 补回 / 工程放回 / 用户接受快照就照跑但要说明位置可能偏了）。
- describe 结果：`called` 非零如实报扣了多少积分（1 积分/张）；`cached` 命中说明零计费；`failed` 非零说明哪些帧没取到。

## 关键检查点：让用户在 opencut 里挑选/调整（别跳过）

**这是本步的核心，不是可选收尾。** 铺轨产出的是多条并列候选轨，不是定死的成片。铺完必须提示并**停下等确认**：

- 在同合云桌面客户端（opencut / OpenCut Gitruck Edition）里打开工程，候选轨已铺好。
- 用轨道头「小眼睛」逐条切换对比，留满意的、关不要的。
- 候选默认是 preview 代理；下载原片属挑选后的动作（客户端挑选 UI）。
- 候选片段**自带纯黑底**（片段级背景填充，客户端属性面板「基础 › 背景填充」可逐片段改），空档在每条候选轨上各补了纯黑片——所以**关掉某条候选轨的小眼睛会露口播**，那是用户主动切换。纯黑补片也是候选轨上的片段，换片拖到**候选轨颗粒**上替换即可。
- **旧工程**（之前按黑底垫轨铺的）可能还有一条纯黑底轨（`struct_meta.broll.black_track`）——别误删；重铺时它会被换成新形态。用户的客户端太旧、打开后 B-roll 黑边处露口播 ⇒ 让他升级客户端，或本次加 `--black-bed`。
- 觉得填充有问题（太杂/太空/漏段）→ 回来找我调参重铺（配方 B 的理解裁定也在这时上场）。

**用户明确说「B-roll 就这样」之后**，才往下走——先看 AI 情景片段腿（同属 ③），三源齐了再进 ④ 全局抽帧检查，过了才往 ⑤ 字幕 → ⑥ 合成 → ⑦ 铺 MG 走。详见末节「下一步」。

## 工程交给别的账号前：补检索授权码（`gtrk matrix grant`）

外网候选（`--online` 检索、`matrix source-import` 导入）只有**做检索的账号**能在客户端「加载更多外网候选」和「确认 B-roll」；工程换个账号打开，服务端会拒（6016）。检索授权码（候选的 `origin.search_grant`）把「这次检索交给你用」写进工程，拿到工程的账号凭它读候选、确认 B-roll。

- 新铺的外网候选：检索 / 导入完成后 CLI 自动取码，写进 plan 和工程，不用另跑。终端出现「当前服务端不支持检索授权码…」「服务端未启用检索授权码…」「检索授权码获取失败…」说明这次没带上码，铺轨与导入照常完成。
- **工程要交给别的账号（同事、客户）确认 B-roll 前**，用**做检索的那个账号**执行一次 `gtrk matrix grant --project <工程目录或 .gtrk> --json`。授权码上线前铺的老工程同样这样补。
- 读结果：`granted` 是这次补上的检索任务号，`existing` 是本来就有码的检索数，`failed` 是取不到的（`reason`：`not_owner` = 不是当前账号的检索或已删除，要换做检索的账号来跑；`unsupported` / `disabled` = 服务端还没上线或没启用；`network` = 稍后重跑；`error` = 回包无法识别）。有 `failed` 时退出码非 0，取不到的候选原样不动。
- 都已有码时不发请求、不改工程。会改工程时只动外网候选的 `origin`；客户端开着该工程的话，提醒用户保存前先确认已重载。

## 常见情况处置（据结果因势象形调整，同目录可反复重跑对比）

| 情况 | 怎么做 |
|---|---|
| 想在多个候选里挑 | `--lay N` 多铺几条候选轨。**只增加可选方案数，不扩大覆盖**——别把它当空洞的解药 |
| 填充太差 / 命中太杂 | 先看排序前几条质量再调 `--score-floor`（调高留空处补纯黑，必看空洞告警）；杂得可疑 → 走配方 B：describe top 候选，按 `usable_flags`+`desc` 剔除后 `matrix lay` |
| 「像但不能用」（水印/字幕/黑边混进候选） | 配方 B 的标准场景：`describe --plan` → 你删掉命中的 result → `matrix lay`。**CLI 不会自动剔**（零件不裁定），删不删你判断 |
| 某候选非用不可 | 编辑 plan：该 result 标 `pinned:true` → `matrix lay`。钉选是落位保证（免负词/地板/不二用抢占/紧邻避让），`lay.pinned.yielded` 非空说明确实钉多了在打架，名单逐段指名 |
| 想定先后顺序 / 想钉准轨上位置 | 钉选管不了第几槽（它只把整条 result 排到最前）。同分的段按数组顺序落槽，要调先后就调 `results` / `segments` 的数组顺序；要钉准轨上位置用 `arrange_mode:"direct"` + `direct_slots`（引用段、硬出处段的本职）；出片 QC 换段照「出片 QC 交回来的换段」第 4 步 |
| **出现空档补黑 / 黑底空洞告警** | 不是故障：照 `lay.blackBedHoles` 逐段报给用户，出路=调低 `--score-floor` / opencut 手动补片 / 动线②云端垫底 |
| **外网检索太慢** | 缺省已同时跑 3 单（`--online-concurrency <n>`，1–8；plan 与日志仍按派单顺序，进度日志带 beat 名）；服务端排队明显时调低，`1` = 一单跑完再提交下一单 |
| **`--online` 结果带 `plan_kept`** | 外网这轮零可铺候选，**既有 plan 没被覆盖**（`planPath` 仍是上一轮的，可直接 `matrix lay`）；本轮逐条报错与待核候选在 `plan_kept.online_attempt_path`，照它说明失败原因 |
| **外网「0 条自动候选，另有 N 条待人工确认」**（`counts.review_only` > 0） | 不是失败、也**不要重跑**（同参重跑结果不变，换描述 = 新建计费任务）：需求里写了地点 / 事件 / 年份 / 素材类型这类硬条件，服务端在画面上核实不了，整批进了 plan 的 `queries[].online.review_candidates`（铺轨后也进客户端候选池）。你按标题 / 片段裁定，把贴题的条目**原样搬**进同一 query 的 `results`（可加 `pinned:true`）后 `gtrk matrix lay --plan <plan>`。硬条件只写真正非满足不可的；只是偏好（「最好是日本的」）写进 `intent` / `visual_description` |
| 每段候选太少不够挑 | `--top-k` 调大重跑 |
| 某段有空槽 / 想补特定意象 | `gtrk matrix search "<英文长句场景描述>" --project <目录> --beat <id> --json` 补检并写进这个 beat 的候选池（不铺轨；客户端面板立刻可见，`patch add --candidate` 直接认得）；几个角度一次跑：`--query "<词1>" --query "<词2>"`（按 clip 合并）。影视解说类补检记得带 `--source-window` 保时序 |
| **plan 里有候选、客户端面板里没有**（`matrix status` 的 `plan.not_in_pool` > 0） | `gtrk matrix lay --project . --pool-only --beat <id> --json`：只登记候选池，**不铺轨、不新建轨、不下载**。不要为了「让面板看到」去跑局部 `matrix lay`——那会按铺轨口径另起一条候选轨 |
| **精修某个 beat / 用户指着某个空位** | 先 `gtrk matrix status --project . --beat <id> --json` 看现状（时间窗、候选池、轨上片段、空缺），再决定补候选还是直接放上轨；**不要**去翻 `split/broll-plan.json` 和 `.gtrk`（见「精修某个 beat 前」节） |
| **用户指着某个空位要换 / 补素材** | `matrix source-import`（用户给了链接）或 `matrix search`（要检索）拿到候选 → `gtrk patch add --project . --track video:<N> --to <空位起点> --candidate <clip_id> --json`（空位被黑底补片占着则 `gtrk patch replace --clip <补片 clip_id> --candidate <clip_id>`）。**不要** `--force-relay`，也不要手改 `.gtrk` |
| 只想先看清单不铺轨 | `--lay 0`（只产 plan）；之后铺 = `matrix lay`（不重新检索、不重新烧配额） |
| **报「候选轨已被你编辑过」拒铺** | 保护不是故障：工程零改动，plan 照常产出。① opencut 处置那条轨后重跑；② 用户明确点头 → `--force-relay`（raw 登记删除不可恢复，先说后果） |
| **`matrix lay` 报「plan 校验未通过」** | 你把不可编辑面改坏了（报错逐条指名字段）：按 §plan 编辑口径改回来重跑；`local_path 路径无效` 多半是可移动盘没挂载或真把路径改了 |
| **describe 明明跑过、这轮又扣费** | 多半是**服务端判据升级**：`describes` 缓存键并入判据版本（`DESCRIBE_CRITERIA_VERSION`），旧口径条目在新版本下不算命中，会重跑重计费。`--json` 的 `cached_stale_criteria` 就是这一栏的张数（是 `called` 的子集，不是额外开销）。旧产物不删、仍可读。**属预期，不是缺陷** |
| **`matrix index` / `--local --dirs` 报「一个素材都没枚举到」** | 先看两件事：① `--dirs` 的路径里有没有**英文半角逗号**——有就改成重复传（见文首前置）；② 素材夹里有没有**断链**（失效软链接）。两条都不是再查路径本身对不对 |
| 报「素材库不可用」（退出码 4） | 本地检索只走即剪素材库：请用户安装 / 打开最新版即剪客户端；机读行顶层 `code` 是 `engine_too_old` / `engine_db_mismatch` 时是登记的素材库命令行旧了，打开一次客户端即可。不要改去建旧索引绕过 |
| `--dirs` 只报估价、没检索 | 新加进素材库的素材要做完整理解（计费）：把估价转告用户，同意后加 `--yes` 再跑 |
| 预览看不了 / 想「重签」 | 别为此重跑铺轨：`preview_url`/`cover_url` 不带签名不过期；带签名 24h 过期的是原片 `url`——工程内走客户端「确认原片」重签；**脱离工程要原片落本地走 `gtrk matrix fetch <clip_id...>`（免费重签+下载，见「精剪补素材」节）** |
| raw 原片回落 / 体积大 | 提示用户；服务端 backfill 后重跑可换回轻量代理 |
| `reprojection.degraded:true` | 不是故障：命令算不出当刻窗口退回快照。`transcript_missing` → 补回 transcript.json 或新版 oralcut 重出；`no_project`/`gtrk_unreadable` → 工程放回位或 `--project` 指对 |
| 期望 concept 却报 external 限制 | 如实说明当前身份只出 real_shot 可商用素材，concept 需矩阵成员口 |
| describe 报 `describe_endpoint_unreachable` | 服务端未上线/网络/配置指错：查 `describeUrl` / `GITRUCK_DESCRIBE_URL`；缓存与 plan 都在，修好重跑。describe 走异步任务（提交后轮询取结果）：任务提交成功后即便中途断网结果也不丢（服务端照跑），可重新轮询/稍后重跑取回；上游失败服务端自动退款，只需重跑 |

> **搜词规范**（ad-hoc `search` 与理解派单 queries 通用）：英文长句场景描述（5–12 词，谁+在哪+做什么），一条只装一个场景意象，避多义/字面强的动词（"pointing"/"hunting" 会召回特写/猎人，改用 "giving suggestions in a meeting" 这类场景语义）。

## 下一步（别停在铺完，也别直接跳去铺 MG）

用户确认你这条腿的 B-roll 满意后，**先看 AI 情景片段腿有没有活**——它与你同属 ③ B-roll 底轨阶段，MUST 在合成与 MG 之前落位：

- **`dispatch.ai_drama` 非空** → 交棒 `/gtrk-ai-drama`（写人设与分镜稿 → 问走哪条路出片 → `gtrk ai-drama lay` 回填，打不成包才手动回铺）。一句话交代：「影视素材这腿定了，AI 情景片段还有 N 段要出，我先把人设和分镜稿写出来给你看」。
  ⚠️ **异步等待的口子**：AI 出片要等（内置流程每段都要等用户挑，走工作台或自己出可能拖几天），严格串行会把后续无限期卡住。故进 ⑥ 合成与 ⑦ MG 的硬门是「**AI 片段已回铺 ∨ 用户明示先跳过**」。走「明示跳过」时 MUST 把**与 AI beat 相邻或重叠区间的 MG 颗粒**（合成窗口同理）标记为「AI 回铺后待复查构图」并在收口时复述该清单，**MUST NOT 静默跳过**。
- **`dispatch.ai_drama` 为空** → 三源已齐，直接进 **④ 全局抽帧检查画面构图**：对最终底轨抽帧看主体位置 / 安全区 / 画面朝向 / 明暗，**停下等用户确认构图无误**（这与刚才「挑选 B-roll」那次确认是两次不同的确认），过了才往下：⑤ `gtrk subtitle lay` 上字幕 → ⑥ `/gtrk-composite`（`dispatch.composite` 非空时）→ ⑦ `/gtrk-mg`。
- `dispatch.composite` 与 `dispatch.mg` 都为空 → 没有版也没有叠，④ 检查、上完字幕后直接 `render` 收口。
### 逃生门：两种信号都要认（范围 + 节奏）

上面的往下走是**默认**，但**用户表达了范围保留或节奏保留时 SHALL 停在这一步、SHALL NOT 自动交棒**。
两者语义正交，认漏一个都会误冲：

- **范围信号 = 走多远**（我只要这一个产物）：「暂时只要 B-roll」「B-roll 就这样，先不往下」「先不出片」。
- **节奏信号 = 怎么走**（每步停等我）：**「逐步推进」**（本仓公约立法定名的正式模式名，
  定义就是「每步停等确认」，用户会照着这么说）、「一步步来」「先 X 然后我们再说」
  「我看看再定」「等我确认」。

⚠️ **词表只是举例、不是白名单**——判据是「**用户表达了节奏/范围保留**」，换个说法照样得听懂。
特别注意「先 X **然后**我们逐步推进」：用户明说了还要往下，**范围**逃生门逐字不成立，
但**节奏**逃生门成立 ⇒ **停**。

停下时**必须交代下一步是什么、他说一声就继续**（例：「B-roll 这腿定了。按你说的逐步来我先停在这，
下一步是 AI 情景片段 / 全局抽帧检查构图，你说一声我就接着做」），别退化成事事请示。

**没有这两类信号时不改默认**：仍按上文自动往下走。

> 原则：**agent 替用户跑 CLI / 接力 skill，用户只对话**——别让用户自己去终端敲下一条 gtrk 命令；但关键检查点务必停下等用户确认再进下一步——本车道涉及**两处**：① B-roll 铺完让用户挑选/调整；② ④ 全局抽帧检查后让用户确认构图。

---

## 出片 QC 交回来的换段（从 `/gtrk-mg` 回到底轨）

**场景**：成片已渲，`gtrk qc <成片> --gtrk <工程> --json <报告.json>` 报了画面级缺陷（段内跳切、判 `error` 的过短镜头），`/gtrk-mg` 转述后把可换段的那几处交回来。换段改的是本步的产物——B-roll 底轨，所以列方案、同意、副本、改 plan、重铺都在这里做；MG 那一步对底轨只读。

1. **读缺陷的坐标**：每条缺陷带 `beat` / 槽位序号 / `clip_id` / 源窗，定位到是哪个 beat 的第几槽、用的哪条 `clip_id` 的哪个源窗。
2. **读它给的排序备选**：段内跳切与判 `error` 的过短镜头条目带 `alternatives`——同 beat 里还没上轨的候选段（取自工程的 `split/broll-plan.json`，按段判、不按 `clip_id`），每条给 `clip_id`、段区间与排序依据，按「稳」排序（运动量升序 → 段内切点密度升序 → score 降序），实际参与排序的维度在 `alternatives_ranked_by`。候选缺运动或切点信号时 `alternatives_note` 会标注**口径受限**——那时别把第一名当定论。`alternatives: []` 只说明 plan 里这个 beat 的段都已上轨、没有备用段，不等于这处换不了：要换就先重新检索补候选（本 skill 的单独检索 `gtrk matrix search`），或在同一素材里另找避开切点的段，拟换方案照第 3 步列给用户；没有 `alternatives` 键、只有 note 是没读到 plan，同样别读成「没得换」。排序备选是**建议，不是授权**：它判的是晃不晃、切点多不多，不知道用户当初为什么选了现在这一段。
3. **先列给用户，等他同意**：把可换段的缺陷一次列成清单，每行一处——哪个 beat 第几槽、成片时码、现在用的段、拟换成的段及排序依据、它的原检索相似度（口径受限的照标；按第 4 步判出这处可能挪位的也照标）。清单后说清连带影响：
   - 该 beat 的 B-roll 按改过的 plan 重铺。本地素材的工程重铺要走云端编排、按编排量计费，而且全片 beat 都会重新编排、落点可能微挪，不只换的那几处；花多少先带 `--arrange-estimate-only` 估一次（零调用、零改动）；
   - 换完先请用户在客户端看新底轨，再回 `/gtrk-mg` 决定 MG 颗粒动不动：没指出问题的颗粒一颗不重铺，指出的那几颗重产重铺时，上面的手调会被覆盖；
   - 重渲时内容没变的颗粒命中缓存不计费，重新产过的那几颗按 `gtrk render` 的预估再确认一次。

   然后停下等答复：整批换、挑着换、都不换都行，只换用户同意的那几处。一次列全，别逐条碎问。**用户同意之前 MUST NOT 改 plan、跑 `gtrk matrix lay`、`gtrk mg --only` 或重渲。**
4. **留副本，再改 plan 换段**：先用同一个时间戳留两份副本——`split/broll-plan.json` 复制为同目录 `broll-plan.before-qc-<yymmdd-HHMMSS>.json`，`gtrk/project.gtrk` 复制为同目录 `project.before-qc-<yymmdd-HHMMSS>.gtrk`。告诉用户回退方法：把这两份副本拷回原文件名，就回到换段前的 plan 与时间线（MG 颗粒的落点一并回来），不再计费；别用副本再跑一次 `gtrk matrix lay` 回退，那要再付一次编排费，铺出来也不是原样。再把用户同意的槽位换成备选（他没另指就用第一名）。换的时候让换进段**占住被替换段的位置**，重铺后才只变用户同意的那几槽（落槽顺序见上文「plan 编辑口径」的池序）：
   - 段对象**原样搬**自检索结果，`start` / `end` / `best` / `cuts` / `motion` / `black` 一个不改（`cuts` / `motion` 就住在里面，重写即丢）；**只有 `score` 写成被替换段的 `score`**——被替换段原来是多少就写多少，不是一律 0.99。保留检索相似度会出两种事：本地 plan 段序不再降序，整单被拒；重排成降序再铺，换进段沉到池底，同 beat 其余槽整体挪位，还会挤进没上轨的备用段。
   - 同一素材文件（同 `clip_id`；本地素材 `local_path` 相同也算）：在被替换段所在的 result 里原地替换，下标不变。来自另一条素材：放进它自己素材的 result（段序保持 score 降序），被替换段从原 result 删掉，再按池序数一遍——同 query 里还有与它同分、排在被替换段之后的段，这处的位置就保不住，第 3 步列方案时说明哪几槽会跟着挪。**MUST NOT 为保位删掉别的段、拆分原 result 或复制 `clip_id`。**
   - 换进段是高运动段（`motion.p50` 超 0.05）、带判糊的 describe，或这次铺轨开了 `--mark-weight` / `--highlight-weight` 时，同样的 `score` 也可能挪位：第 3 步标「可能挪位」，**不补分**，别为保位把 `score` 改成别的值。
   - 逐槽把原检索相似度、检索词、检索结果里的 `clip_id`，连同被替换段与换进段的 `start` / `end` / `best` / `score`，记进同一时间戳的换段明细 `split/qc-swap-<yymmdd-HHMMSS>.json`。plan 里这一段的 `score` 从此不再是检索相似度，真值在明细里；继承的分也会越过 `--score-floor`，所以第 3 步要照写原相似度，不隐瞒。
5. **重铺**：`gtrk matrix lay --project <目录> --plan <path>` 消费改过的 plan 重铺 B-roll。本地素材工程的云端编排要计费：第 3 步还没报过编排量的，先 `--arrange-estimate-only` 估出来，等用户同意再带 `--yes`，照上文「本地素材铺轨现在默认走云端编排」那一条，**MUST NOT 未经同意就带 `--yes`**。重铺前先按池序把换过的 beat 推一遍，确认换进段排在被替换段原来的位次；有关键词锚的 beat，锚槽按原始 score 取第一名，继承的分可能改变锚取到谁，重铺后连同 `lay.anchor_details` 一起看。重铺后核对换的那几个槽位确实落在原位置（beat 与槽位序号和第 3 步清单一致），不对就如实报给用户，别当成换好了。
6. **列变化，等新底轨认可**：列出实际换了哪些槽位、各换成什么、其余 beat 的落点有没有挪（本地素材工程全片重排，可能有整帧级挪动），请用户在客户端看换过的那几处，一次确认两件事：新画面满不满意；上面已铺的 MG 颗粒有没有挡住新画面的主体。只看换过的位置，不重做全片 ④。**用户认可新底轨之前 MUST NOT 重铺 MG 颗粒，MUST NOT 重渲。** 不满意就回第 3 步再列一轮，或照第 4 步拷回副本回退。
7. **认可后交回 `/gtrk-mg`**：一句话交代「新底轨定了，我回 MG 那一步，<没要调的颗粒就直接重渲 / 先重产你点名的那几颗>」，走它的「从 `/gtrk-matrix` 回来续铺」。`matrix lay` 不动 `beat_track`，已铺的颗粒原样还在轨上，没点名的不重铺。

**事先授权的例外**：用户在本会话里事先明确说过「出片后 QC 报的画面问题你直接换」之类的话，第 3 步「换哪几处」可以不再征询；第 4 步照留副本，换完 SHALL 列出换了哪些槽位、换成了什么。⚠️ 这份授权**只免换不换段这一问，不免计费确认**：第 5 步本地素材工程的云端编排、回 MG 之后的颗粒重渲，照上文「本地素材铺轨现在默认走云端编排」那一条与 `/gtrk-mg` 的 render 口径先报预估、等同意，**MUST NOT 因为这句授权就自带 `--yes`**——除非用户明说了「花钱也不用问」。它**也不免第 6 步的新底轨认可**：用户授权的是挑段，不是替他看画面；只有他明说了「换完直接接着出片」才可以跳过。授权只在本会话有效。

🔴 **这是「换素材」而不是「调参数」**：QC 报的多数画面级缺陷（晃、糊、闪）根子在选中的那一段本身，调 `--score-floor` / 阈值只会连带影响全片其它槽位。先换段，换不动再谈调参。

---

## 精剪补素材：`gtrk matrix fetch`，两段式拉原片（脱离工程）

**场景**：粗剪已完成、工程已导剪映，用户在剪映精剪时说「这里想补一段 B-roll」——不回客户端、不重跑铺轨，把原片拉到本地直接拖进剪映。这是既有管线的**旁路补给口**（add-matrix-raw-fetch），与铺轨链路的「确认原片」（客户端挑选 UI）互不相扰。

动线恒为**两段式**（先看后拉，钱和磁盘都不失控）：

1. **search 挑定**：`gtrk matrix search "<词>"` 出候选（preview 可看）→ 用户/agent 挑定要的 `clip_id`。计费检索的每次成功返回都会**灌授予账本**——付费即持久授予。
2. **fetch 拉取**：`gtrk matrix fetch <clip_id...> [--out <dir>]` → 免费重签新鲜签名 → 原片按 `<clip_id>.<ext>` 落盘（缺省 `./matrix-fetch/`）→ 「拖进剪映即用」。
   想要命中镜头连同原片前后镜头：第 1 步加 `--neighbors <n>`，人读输出会直接给出按原片顺序的 fetch 命令（见配方 G）。落盘文件名仍是 `<clip_id>`，原片顺序以那一行为准，拖进剪映时照它排。

授权边界话术（MUST 如实、给出路）：

- **fetch 零计费**：重签是行使既有授予，免费无限次；**24h 过期签名不构成障碍**——三天前 search 出的 clip 照样 fetch（授予持久、签名现签）。
- **未购项逐条报因不连坐**：报「未购授予」的条目，出路 = 对该素材的关键词跑一次计费检索即获授予；其余命中项照常落盘，别把部分 missing 说成整批失败。
- **首发只覆盖视频 clip 原片**：图片/音频素材虽也落授予账本，但重签面未开——这类 id 会进 missing（透传报因并附提示），属「暂不支持」不是故障。
- **本地素材不走 fetch**：`--local` 域素材本就绝对路径直引——`matrix search --local --dirs` 出的就是本地路径，用户直接拖，**没有「拉取」这一步**。

工程分叉明示（与 `gtrk mg render` 同款话术）：用户在剪映里补的这段料**不会回流 `.gtrk`**（导出本就单向），回头从工程重导剪映不会带上它；要长期用提醒自存产物文件。原片体积可观（单条常见几十 MB 级），批量拉取前把量说清。

---

## 精修某个 beat 前：先 `gtrk matrix status` 看现状

```bash
gtrk matrix status --project . --beat B20 --json     # 一个或几个 beat（逗号分隔）
gtrk matrix status --project . --json                # 全部 B-roll beat，一行一个概要
```

只读、不联网、不写盘，读的是**盘上工程**（客户端里没保存的改动看不到）。怎么读：

- `beats[].window`：这个 beat 现在在时间线上的哪一段（现场重投影）。`source:"dispatch_snapshot"` 带 `degraded_reason` = 退回了派单快照，原因同上表 `reprojection.degraded` 一行。
- `beats[].candidates`：候选池（客户端候选面板那份）。`preview_landed` = 预览已落地，放上轨不用再下；`used_by` = 已经用在哪些片段上；`review_only` = 待核。**不带下载地址**，上轨按 `clip_id`。
- `beats[].plan`：plan 里不在候选池的还有几条、得分最高的 5 条（`present:false` = 没有 plan）。
- `beats[].clips`：时间窗内各视频轨上的片段，`category` 取 `broll` / `raw`（用户确认过原片）/ `black_fill`（自补的黑底补片）/ `user`（用户素材）/ `a_roll`（口播主轨）；`producer:true` = 本工具铺的那一颗。
- `beats[].gaps`：主轨之上没有画面的区间（短于一帧的缝不算）；`black_only` 是其中只盖着黑底补片的部分。
- 顶层 `revision` 可直接喂下一条 `gtrk patch --expected-revision`；`lay.relay_refused:true` = 现在整轮重铺会被 `tracks_edited` 拒——**精修期不要整轮重铺，更不要 `--force-relay`**。
- 非 B-roll 车道的 beat（MG / AI 情景片段）只给时间窗、车道与轨上片段，候选段为空并注明车道。

## 改工程：走 `gtrk patch`，不要裸手改 JSON

跑完之后要**微调某个片段**（挪位置 / 改时长 / 切开 / 改音量）、**把一条候选放进空位**或**原地换一条素材**时，一律用 `gtrk patch`：

```bash
gtrk patch move    --project <dir> --clip <clip_id> --to 5.0
gtrk patch trim    --project <dir> --clip <clip_id> --out -1s
gtrk patch add     --project <dir> --track video:2 --to 263.733 --candidate <clip_id> --json
gtrk patch replace --project <dir> --clip <clip_id> --candidate <clip_id> --json
```

- `add`：用 `--to` 指落点（不收 `--at`）；时长缺省 = 这个空位的长度，出点贴右邻；候选还没落地会顺手下载预览、登记素材；候选只在 plan 里时顺手登记进该 beat 的候选池（回执 `source.pooled`）。落点被占就拒（列出挡路片段），被黑底补片占着就改用 `replace`。
- 一次放多段：`--to A --candidate X --to B --candidate Y`（成对重复；只给一次的参数各段共用），一次下载一次写回；同轨缺省时长下前一段停在后一段起点。
- `remove`：`gtrk patch remove --clip <clip_id>` 删掉多铺的一段，原位置留空、后面不挪；镜像对一起删。
- `replace`：起点、轨、`clip_id` 不动，只换素材与源窗；新素材不够长会**如实缩短**、不拉伸——回执出 `replace_shortened` 时把前后时长告诉用户。
- 精修期**不要**整轮 `matrix lay` 或 `--force-relay`：`add` / `replace` 放上去的片段带 patch 自己的产出方身份，所在候选轨判「已编辑」——**同一层**再铺会被拒（`tracks_edited`，工程零改动；不剥你的精修、也不另起一条），**别的层**照常铺、这条轨随层带保留。确要丢掉精修重铺本层才加 `--force-relay`，先问用户。

`gtrk matrix` 铺的片段 `clip_id` 形如 `B05-local-broll-0-3`（beat-来源层-broll-轨内序-槽序；补黑片为 `-bedfill-`），
各层互不撞名，`--clip` 可直接寻址。

**MUST NOT 直接编辑 `.gtrk` 的 JSON。** 片段时码是两套并存的（`clip_st`+`clip_ed` 与
`clip_st`+`duration`）：改一份不改另一份，客户端优先读 `clip_ed`、后端又不强校验它 ⇒
**没人报错，成片却用了陈旧出点**。`gtrk patch` 替你做恒等式同步 + 帧对齐 + 写前全档校验。

> 参数手册在 `AGENT.md` 的「元素级编辑：`gtrk patch`」一节与 README 命令参考。
> 本节**只指路不搬手册** —— 搬过来就会长出会漂移的副本。
