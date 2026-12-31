---
name: gtrk-splitter
description: 视觉拆分派单器——把一条已剪好的口播工程（gtrk + transcript）拆成 beat 级「视觉拆分稿」，为每个连续文稿段指定唯一主层（A_ROLL 真人出镜 / MG 动态图 / AI_DRAMA 再现 / FILM_BROLL 影视素材）+ 辅助层，并声明哪些时间窗交给合成（版式窗口），产机器可消费的派单清单（MG 槽位 / B-roll 检索队列 / AI 动画队列 / 合成窗口），要成片时再交棒后续铺轨。当用户想「文稿视觉化拆分 / 视觉拆分稿 / beat 时间线 / 派分镜 / A-roll B-roll 分配 / 哪些段做动态图·哪些做 AI 情景动画·哪些用影视素材·哪些段交合成 / 给这条口播派单」时使用本 skill。凡涉及把口播成片拆成分镜派工，优先用本 skill 驱动 gtrk CLI 的 `split` 命令，绝不手写时码、绝不抄原文定位。
metadata:
  in_app_agent: true
---

# 视觉拆分派单器（gtrk-splitter）

把一条**已经剪好的口播工程**（`gtrk` 工程文件 + `transcript.json` 句级词表），拆成一份可直接派工的 **beat 级视觉拆分稿**，再交给 `gtrk split` 校验落地，产出机器可消费的派单清单。**CLI 是手（投影/校验/落地/写时码），你是脑（切 beat、选 lane、写 handoff、判哪些段交合成）。**

> **你是唯一的视觉规划者**（《成片型图纸公约》§二⁗「画面三层」）：底（拍到的、找到的画面）、版（合成：一段时间里整幅画面重排）、叠（叠层 OV：一颗点出一个对象）三层都在这一步定。哪些段交合成，在拆分稿顶层 `layouts[]` 里写成**版式窗口**；下游 `gtrk composite plan --mode split` 照它做，不再另挑。

> **本 skill 已含你需要的全部信息**（流程、字段契约、枚举、拆分方法论、铁律）。字段细节与升级规则读 `references/field-schema.md`；模仿文档形态读 `references/example-visual-split.json`（《过拟合》20-beat 金样，机器 JSON）与 `references/example-visual-split.md`（同一金样的人读版式参照）。

## 三条铁律（先记死，再动手）

1. **只引用视图里存在的 utterance id**：beat 的文稿范围 = `span:{from:"u0007", to:"u0011"}`（utterance id 区间）。id 必须来自 `gtrk split --project` 导出的投影视图，**不许臆造**（`u9999` 一定被硬拒）。
2. **绝不抄原句文字作定位**：原文片段会诱发幻觉、也会和实拍漂移。一律用 utterance id 区间。
3. **绝不自造/推算任何时码**：拆分稿里**不写任何秒级时码字段**。轨道时码由 `gtrk split` 落地时现场投影写入 `struct_meta.split` / `dispatch.json`。你只管语义（lane / 叙事功能 / handoff），时间线交给 CLI。

## ★ MG 槽位的视觉职能 `visual_job`（必填）

每个 MG 槽位（含 overlay aux）与每个版式窗口都要回答一个问题：**这段为什么要动画。** 四档，档位同时决定它归哪层（公约 §二⁗「叠层一颗一件事」）：

| 取值 | 判据 | 还要填什么 | 归哪层 |
|---|---|---|---|
| `statement` | 就一句话 / 一个词 / 一个标题 | — | 叠（点在讲者或 B-roll 上）；要整幅标题牌 ⇒ 版（满屏卡） |
| `relation` | 出现**对比 / 并置 / 因果 / 包含 / 递进 / 聚合 / 循环** | `visual_brief` 必填 | 版：要素材画面或要动讲者 ⇒ 版式窗口（带槽位的合成）；纯排版整幅 ⇒ 零槽位版式窗口（满屏卡，`zero_slot: true`） |
| `data` | 具体的量、步骤或拓扑 | — | 单个数 ⇒ 叠；图表、步骤、拓扑等多元素 ⇒ 版（纯排版 ⇒ 满屏卡） |
| `decor` | 不承载信息（转场 / 角标） | — | 叠（角标）或版（整幅转场卡 = 满屏卡） |

⚠️ **判据是「这段的意思里有没有第二个东西与它并置」，不是「用不用文字」。**

一块「温柔—坚定 / 和善—有立场」的并置面板**是纯文字画的**，但它表达的是对照关系
⇒ `relation`，**不是** `statement`。第一档刻意叫 `statement` 而不叫 `text`——
叫 `text` 会让「它是文字做的」直接滑成「它是 text 档」，把结构化排版拍平成一张字卡。
它归**版**：要么写成零槽位版式窗口（满屏卡，纯排版），要么讲者收进圆窗、面板占主画面——那就开带槽位的版式窗口交合成。
**MUST NOT 把两列并置这类结构派成浮在讲者身上的叠层。**

### `visual_brief`（`relation` 档必填）

一句话说清**这个关系靠什么视觉手段成立**。

⚠️ **它 MUST NOT 被要求是非文字的**：「两列并置、中间破折号连起来、右列更重」
与「三个齿轮咬合」是**同一类合格答案**。要求「必须非文字」会把用排版画关系这条路堵死，
而那恰恰是要保住的东西。brief 回答的是「这个关系怎么看得出来」，不是「用不用字」。

想不出具体视觉的，**诚实地退回 `statement`**——那本身就是正确结果。

### 全片一个 `relation` / `data` 都没有时

顶层要具名 `mg_visual_job_note`，一句话说明为什么这条片子通篇只有单一陈述。
纯字卡包装的口播片是**合法**形态，本条只要求它是个有意识的选择。

⚠️ 这里**没有比例阈值**，也 MUST NOT 有：「不超过 N%」给不出依据、会误伤合法极端形态、
还能被「宣告一个例外槽位」绕过。「一个都不需要」是可以要求交代的**判断**。

### ⚠️ 派单这一步 MUST NOT 引用具体模板

派单产物里出现 `tfx-*` 形状的模板 id ⇒ **判红**。

理由是**锚定**：判「这段要什么」的那一步若看得见模板库，会**从「库里有什么」倒推
「这段需要什么」**。正确的形态不是早点判，是**判的时候那个选项根本不存在**。

写「大字标题从左侧滑入」这类描述是合格的；写 `tfx-title-typeline` 不是。

⚠️ **如实说射程**：本条能做到的只有**工具面不提供 + 产物留痕判红**两件。
它**拦不住**「同一会话里更早读过 MG 图纸、脑子里已经装着那批模板」——那种锚定不留痕，也判不出来。
别把它当成杜绝；它降低的是「顺手去库里找」的概率，不是消灭锚定。

## ★ 判层一问与版式窗口（`layouts[]`）

**每段先问一句**（公约 §二⁗，正本不在这里）：这段要不要改变整幅画面的构成——讲者挪位、缩小或裁成圆窗；多画面并置；换底；整幅盖住？

- **要** ⇒ **版**。要讲者同屏或要素材画面 ⇒ 开**版式窗口**交合成；纯排版、不要讲者也不要素材（标题牌、章节卡、数据卡、纯排版的并置面板）⇒ **满屏卡**：零槽位版式窗口（`zero_slot: true`，见下方「满屏卡」），窗口底下的 beat 派 `A_ROLL`。MUST NOT 再派 `lane: MG` + `category: fullscreen`。
- **只在现有画面上点出一个对象** ⇒ **叠**：overlay aux 或 `category: overlay` 的 MG。一颗一件事。
- **都不要** ⇒ 底直出（A_ROLL / FILM_BROLL / AI_DRAMA 本身）。

**版式窗口不占车道**：beat 的 `lane` 照旧描述「这段底下要什么画面」（B-roll 检索、AI 队列、客户端色带都靠它），窗口是盖在若干 beat 之上的一层声明。
讲者缩进圆窗加对照板 ⇒ beat 照派 `A_ROLL`，再挂一个窗口；要 B-roll 当槽位 ⇒ beat 照派 `FILM_BROLL`（检索照常），窗口里用它。
（旧绕法「派 `A_ROLL`、在 `visual_task` 里写『交合成层』」到此为止，改用正式写法。）

```jsonc
"layouts": [
  {
    "id": "L01",                                   // L + 两位序号，全稿唯一
    "span": { "from": "u0012", "to": "u0020" },    // utterance id 区间，规则同 beat
    "visual_job": "relation",                       // 四档同上表；窗口多为 relation / data，标题牌加讲者圆窗是 statement
    "visual_brief": "讲者收进右下圆窗，女儿 / 妈妈两画上下分区对照",   // 必填：几画、谁在哪、何时换——合成的设计说明从这句起笔
    "slot_hints": ["讲者：主轨", "女儿：B04 的 B-roll", "妈妈：B05 的 B-roll"]   // 可选：打算放什么，参考不绑定
  }
],
"layout_note": "（layouts 为空数组时必填：为什么全片不交合成——只认公约 §三⁷ 的三种理由，见下）",
"layout_density_note": "（窗口总长超过全片 25% 时写：为什么要这么多）",
"overlay_note": "（派出的叠层为零时必填，被版式窗口接管的不算：为什么全片不叠——同样只认三种理由）"
```

### 满屏卡：零槽位版式窗口

整幅纯排版、没有画面槽位的那种版（标题牌、章节卡、数据卡、纯排版的并置面板）写成**零槽位版式窗口**，由合成以零槽位场景承接（随合成在本机烘焙出片、不再云渲）：

```jsonc
// B09 照派 A_ROLL（底下画面被整幅盖住，不另找），再挂一个零槽位窗口
{ "id": "L02", "span": { "from": "u0031", "to": "u0033" },  // 恰好盖住 B09
  "zero_slot": true,                                         // 满屏卡：没有画面槽位，MUST NOT 写 slot_hints
  "visual_job": "statement", "visual_brief": "章节卡：第二部分 · 成本",
  "theme": "chapter-card｜第二部分",                          // 可选：主题，交给合成作参考
  "bg": "#F4F1EA" }                                          // 可选：底色 #RRGGBB / #RRGGBBAA，格式不对告警忽略
```

- 满屏卡常见 2–5 秒：**不告**「短于 5 秒」（仍告长于 25 秒），**不计** 25% 密度（它替代的是原来就不计密度的满屏 MG）；
- 窗口底下的 beat 派 `A_ROLL`；零槽位窗口盖住 `FILM_BROLL` / `AI_DRAMA` beat ⇒ 告警（底下画面会被整幅盖住，检索 / 出片白做）；
- 屏上文字由合成从口播原话取（字幕输入），`visual_brief` 写「排成什么」，不另编文案；
- **旧稿自动转换**：稿里还有 `lane: MG` + 满屏类品类（`fullscreen`、`title` 及遗留 `mg-fullscreen` / `op-ed-title`）的 beat，`gtrk split` 落地时一律转成满屏卡——窗口 id `L` + beat id（B07 ⇒ `LB07`），`visual_job` / `visual_brief` / `theme` / `bg` 取自它的 handoff，beat 按 `A_ROLL` 落地；挂在它上面的叠层 aux 记 `covered_by_layout`、要点进窗口的 `covered_overlays`。落地回执逐条列出「B07 → LB07」，**拆分稿文件不改**。看到这条回执照常推进（转换已生效），往后的稿子直接写零槽位窗口；
- 写了 `layouts` 键的稿子里，`lane: MG` 的主 beat 没写 `category` ⇒ 告警「按叠层理解」——叠层写 `category: overlay`，满屏卡写零槽位窗口，别让它含糊。

字段正本与校验细则见 `references/field-schema.md`。`gtrk split` 的规则（拒 = 非 0 退出、零写入、逐条报窗口 id）：

1. 两端 id 存在、不倒序；窗口之间不重叠 —— 拒；
2. 窗口端点落在某个 beat 的 span 中间 —— 拒（窗口要么整盖一个 beat、要么不碰它；beat 之间的空隙可以当端点）；
3. 满屏类 MG beat（落地会转成满屏卡）与窗口有交集 —— 拒（同一时刻两个版）；`zero_slot: true` 又写了非空 `slot_hints` —— 拒；
4. 整段落在窗口里的叠层（overlay aux 的挂载区间、`category: overlay` 的 MG beat）—— **一律不派单**（出片时合成窗口里的颗粒不出画），记进 `beats.skipped[]`，原因 `covered_by_layout`；部分重叠 —— 告警、照派。这段要强调一个词，写进 `visual_brief`，由合成场景画；
   （早先的窗口字段 `keep_overlay`「窗口里照派叠层」**已收回**：出片对窗口里的颗粒一律不出画，留着只会预览有、成片无。旧稿写了它只告警、忽略，新稿别写。）
5. 窗口投影时长在 5–25 秒以外 —— 告警（满屏卡只告长于 25 秒）；
6. 带画面槽位的窗口总时长超过全片 25% 且没写 `layout_density_note` —— 告警（「用户要整片做合成」就是合法理由；满屏卡不计）；
7. 写了 `layouts` 键而数组为空、没写 `layout_note` —— 拒；
8. 写了 `layouts` 键的稿子，真派进 `dispatch.mg` 的叠层为零（overlay aux 与 `category: overlay` 的 MG 都算；被版式窗口接管、整段被剪的不算）、又没写顶层 `overlay_note` —— 告警、不拒（图纸里视为不合格：按下文「叠层密度」补派，或写合格的 `overlay_note`）。结果 JSON 的 `overlays` 给出派出颗数；`overlay_note` 原样透传进 `dispatch.json`，下游 `/gtrk-mg` 读它。

**`layouts` 键要不要写**：图纸里拆分 MUST 写（有窗口列窗口；判定不做写 `layouts: []` + `layout_note`；用户开工说了不要合成包装，`layout_note` 就引这句原话）。

**零层理由（`layout_note` / `overlay_note` 同一口径，公约 §三⁷）**：`layouts: []` 的 `layout_note`、零叠层的 `overlay_note` 只认三种理由——① 用户原话说不要（引原话）；② 毛片已有烧入包装（抽帧确认过，写明哪几秒）；③ 这段内容确实没有可点题的对象（写明是哪一段、为什么）。**省钱、省事、链条太长 MUST NOT 作为理由**：「为节省时间不做叠层」这类 note 不合格，下游 `/gtrk-mg` 不会据此收口，会把你叫回来补派。
直接找你拆分时缺省也写上。**没写 `layouts` 键 = 旧稿口径**：下游合成回落 `--mode auto` 另挑窗口，只为兼容旧稿保留，新稿别省。

## 前置：确认工程 + CLI

- 需要一个 **oralcut 产物目录**（跑过 `gtrk oralcut` 得到的目录），里面有 `gtrk/project.gtrk` 与 `transcript/transcript.json`。没有 transcript（旧任务）→ 让用户用新版本重跑 `gtrk oralcut`（恒出 transcript）。
- `gtrk` 命令找不到 → 让用户装 `npm i -g @gitruck/cli@latest`（外部 agent 的前置；内置 agent 已具备，跳过）。
- 用户可以先在客户端手调切点再保存——**每次拆分都基于「发起那一刻」的时间线投影**，所见即所得。
  - **下游后果**：落地写进 `dispatch.json` 的 `track_st/track_ed` 因此是**那一刻的快照**。不用担心它变旧——下游消费方（`gtrk mg` / `gtrk matrix`）每次消费都**自己现场重投影**（`transcript × 当刻 .gtrk`，与本命令同一段代码），**用户之后再微调口播轨无需回来重跑 split**。只有**拆分稿本身**要改（beat 划分 / lane / handoff 变了）才重跑。

## 完整流程（取视图 → 拆分 → 落地 → 修正循环 ≤3 轮）

> **产物落点纪律（MUST · 全文见随包 `AGENT.md` 同名一节）**：
> 交付物 MUST NOT 先写 agent 自有目录再拷进工程；中转本身即违规，体积不是豁免理由。
> 一切产物（拆分稿 / 派单 / 成片 / 预览 / 素材 / 工程文件）只落**工程目录**或**用户显式指定的输出路径**；
> **MUST NOT** 把成片、预览或任何大媒体文件复制到 agent 自有工作目录（如用户文档目录下 agent 产品自建的目录、agent 家目录缓存、会话工作区）——需要引用媒体时**用原路径引用**，不做副本；
> 临时文件（抽帧图等）一律放系统 temp 且**用完即删**。交付物直接写入工程目录或用户显式指定的路径；引用媒体用原路径。

### 1. 取投影视图（你的唯一创作输入）

```bash
gtrk split --project "<oralcut产物目录>" --json
```

- 产 `<目录>/split/view.json` 并在 stdout 回一行结果 JSON。**读 `view.json` 文件**（大稿更稳），不要只解析终端。
- 视图结构：`{transcript_hash, projected_at, utterances:[{id, text, track_st, track_ed, dropped, kept_words, total_words}]}`。
  - `id` = 你要引用的 utterance id（如 `u0007`）。
  - `text` = 该句文字（**只用来读懂内容、判断在哪切 beat**，绝不复制进拆分稿）。
  - `dropped:true` = 这句在当前时间线上已被剪掉——**别把它划进任何 beat 的 span**（划了落地会跳过/收缩）。
  - `track_st/track_ed` = 轨道时码（**只读，帮你感知节奏/时长**，不要抄进拆分稿）。
- **透传 `transcript_hash`**：拆分稿的 `transcript_hash` 必须原样等于视图里的 `transcript_hash`（hash 链，错版硬拒）。

### 2. 通读全片，按视觉职责切 beat

按下面「拆分方法论」把连续的 utterance 分成若干 beat。一个 beat 覆盖**连续的 id 区间**（可跨多句），但**不能跨前后两处拼接**。beat 之间允许留空隙（未覆盖段默认 A_ROLL 底轨直出），**不许重叠**。

**抽帧确认底轨画面（凡毛片可能已含视觉包装时必做，勿只凭文稿派单）**：view.json 只给你文字，看不见画面——但毛片未必是素的。**二次过 / 补 ov 场景**（毛片本身是已烧入 MG、AI 情景动画或其他包装的成片再加工）尤其危险：只凭时码派 overlay 会撞上已有包装叠罗汉。姿势：对候选挂点（尤其打算派 `overlay` 的句区间）截时间线上那一刻的画面看一眼——`gtrk client frame --at <track_st> --project "<oralcut产物目录>"`（客户端开着该工程时就是编辑器所见；没开时本地渲出一帧，零计费；图缺省落 `$GTRK_FRAMES_DIR` 或系统临时目录，用完即删，**别落 cwd / agent 自有目录**。⚠️ 别拿 `track_st` 去 seek 毛片：那是剪后时间线上的时刻，粗剪过的工程在毛片里对应的是另一处画面），确认该处画面性质——**裸口播 → 正常派；已有包装 → 避开该区间或另选挂点；拿不准 → 列给用户裁决**。首次过全素毛片可免；一旦毛片来历含「粗剪成片 / 待 ov 补充 / 二次过」字样，此步为硬门。抽帧顺带看清真人主体位置与画面明暗，写进 beat 的语义上下文，供下游产颗粒时构图避让。

> 📌 **这一步与 SOP ④ 的全局抽帧检查不是同一件事，两者都要**：这里抽的是**毛片原始画面**（派单前，判该处是裸口播还是已有包装）；④ 抽的是**B-roll 三源全铺齐后的最终底轨**（字幕、合成、MG 之前，供合成选片与叠层避让）。前者防「派单派到包装上」，后者防「合成与叠层对着不完整底轨做排版」。

### 3. 写拆分稿 JSON

按 `references/field-schema.md` 的契约写。骨架：

```json
{
  "contract_version": "v1",
  "transcript_hash": "<原样透传视图里的 transcript_hash>",
  "beats": [
    {
      "id": "B01",
      "span": { "from": "u0001", "to": "u0003" },
      "base_track": "真人出镜",
      "lane": "A_ROLL",
      "narrative": "mirror-hook",
      "container_stage": "none",
      "rhythm": "平稳 -> 停顿",
      "visual_task": "主持人直视镜头带观众做实验",
      "irreplaceability": "必须真人出镜",
      "aux_layers": [
        { "type": "quote-card", "mount": { "from": "u0001", "to": "u0002" }, "role": "金句提炼", "necessity": "强建议" }
      ]
    }
  ],
  "queues": { "a_roll": [], "mg": [], "ai_drama": [], "film_broll": [] },
  "layouts": [
    { "id": "L01", "span": { "from": "u0012", "to": "u0020" }, "visual_job": "relation", "visual_brief": "讲者收进右下圆窗，两画上下分区对照" }
  ]
}
```

关键：
- `layouts` 写法见上节「判层一问与版式窗口」；判定全片不交合成就写 `"layouts": []` 加顶层 `layout_note`。
- 全片一颗叠层都不派时写顶层 `overlay_note`（理由只认三种，见上节「零层理由」）；派了叠层就不用写。
- `lane` 四选一 `A_ROLL | MG | AI_DRAMA | FILM_BROLL`；`base_track` 三选一 `真人出镜 | 口播继续 | 旁白主导`。
- `irreplaceability` 四选一 `必须真人出镜 | 优先 MG | 可被 B-roll 替代 | 可降级处理`。
- **handoff 按 lane 分型**（校验器会硬查）：
  - `MG` → `handoff:{visual_job, visual_brief?, slug_hint?, theme?, bg?, duration_hint}`，**`visual_job` 与 `duration_hint`（秒）必填**（`visual_job` 见上节；`relation` 档另需 `visual_brief`）；`category` 写 `overlay`（叠层，公约 §二⁗；写了 `layouts` 的稿里不写 `category` 会被告警「按叠层理解」）。整幅纯排版的满屏卡**不派 MG**，写零槽位版式窗口（上节「满屏卡」）；这一段底下没有画面（配音、旁白段）时也一样——窗口底下的 beat 派 `A_ROLL`，底色写在窗口的 `bg`。`category: fullscreen` 只为旧稿兼容保留，落地会被自动转成满屏卡（详见 field-schema）。
  - `FILM_BROLL` → `handoff:{queries:[...非空], shots?, per_shot_sec?, exclude?, anchors?}`，**`queries` 非空必填**；queries 写**英文长句场景描述**（一条一个意象，避多义动词），**exclude 保持中文**；`anchors` 为关键词锚（圈定指引见下节，细则见 field-schema）。
  - `AI_DRAMA` → `handoff:{narrative?, theme?, emotion_stage?, platform?, shot_count?}`，全可选（下游框架 skill /gtrk-ai-drama 有推断默认）。
  - `A_ROLL` → **无 handoff**（写了会被警告忽略）。

### 关键词锚（FILM_BROLL 的 `handoff.anchors`，选配但强烈建议）

**为什么**：beat 级 queries 只保证「这段有对的画面」，不保证「说到关键词的那一刻画面正好对上」——听到「野牛高速」的瞬间看到野牛，是解说视频的看点兑现契约。铺轨会把锚 query 的**原始 sim 最高的合格命中**（原始检索相似度，**不是** mark/highlight 融合分）**钉在关键词说出时刻**（句级时码字符比例内插 − 0.5s 提前量），其余槽位在锚点两侧照常序贯填充。**锚预留优先于普通序贯槽消费**：铺轨前先为每锚锁住它的 sim 第一名，前序 beat 的泛化槽抢不走（锚落位或降级后立即释放）。真取不到第一名时**不静默**——锚 outcome 会如实报名次与去向（落的是第几名、第一名被谁取走）。

```jsonc
"handoff": {
  "queries": ["bison herd crossing a highway in yellowstone"],
  "anchors": [
    { "keyword": "野牛高速", "utterance": "u0002", "query": "bison walking on highway blocking cars" }
  ]
}
```

**圈定指引**：
- **圈「贵大奇多」类看点实词**——地名/地标（黄石湖、老忠实）、奇观名物（野牛高速、间歇泉）、数字头衔（全球第一、三万美元）：观众听到会期待「给我看」的词。**虚词/泛词勿圈**（「非常」「其实」「这个地方」锚不出画面）。
- **每 beat 至多 2 个**（校验硬拒超额）——锚过密会把序贯填充区间切碎，节奏反而乱。没有值得钉的词就不写 anchors，宁缺毋滥。
- `keyword` **照原句抄写**（须为该句 text 的子串，勿改写勿增删标点）；`utterance` 是关键词所在句 id（须落在该 beat 的 span 内）——两者校验器都硬查。
- `query` 写**该关键词的视觉描述**（同 queries 语言规范：英文长句场景描述）——它与 queries 同链检索，锚点钉的是它**原始 sim 最高的合格命中**（不是融合分最高）；写抽象词等于锚一张糊画面。
- 锚 query 无合格命中时铺轨自动降级普通槽并在 summary 明示（不硬锚烂画面）——你无需为素材库兜底，只管圈对词。

### 4. 落地校验

```bash
gtrk split "<拆分稿.json>" --project "<oralcut产物目录>" --md --json
```

- 成功：写回 `.gtrk` 的 `struct_meta.split`（投影快照，含 `layouts`）+ 产 `split/dispatch.json`（派单清单，含合成窗口队列 `composite`）+ `--md` 的 `split/visual-split.md`（人读稿，含「版式窗口」一节）。stdout 回结果 JSON。
- 失败：**进程非 0 退出、stderr 打逐条错误、无任何写入**。

### 5. 修正循环（≤3 轮）

校验失败时，**按 stderr 里逐条错误（每条含 beat id + 原因）修正拆分稿并重试**，上限 3 轮。常见错误与改法：
- `span.to 引用了不存在的 utterance id u9999` → 该 id 不在视图里，换成视图里真实存在的 id。
- `区间倒序` → `from` 的 id 序晚于 `to`，对调或修正。
- `B02 与 B03 区间重叠` → 收窄其中一个 beat 的 span，让区间不相交。
- `transcript_hash 不匹配` → 转写已变更：**重新跑第 1 步导出视图**，用新 hash 重拆（别硬改 hash 蒙混）。
- `FILM_BROLL 缺检索 query` / `MG 缺 duration_hint` → 补齐对应 handoff 必填字段。
- `keyword「…」不是句 uNNNN 文本的子串` / `utterance 不在该 beat 的 span 区间内` / `anchors 至多 2 个` → 锚字段问题：keyword 照原句抄写、utterance 换成关键词真正所在句、锚删到 ≤2 个。
- 版式窗口：`L02 的起点落在 B10 中间` → 端点挪到 beat 边界（或 beat 之间的空隙）；`L01 与 L02 重叠` → 收窄其一；`L03 与 B12：同一区间不能既是满屏卡又是另一个版式窗口` → 二选一：把满屏卡并进 L03（B12 去掉满屏品类，由 L03 一并排），或把 L03 挪开；`零槽位窗口不能写 slot_hints` → 要放素材画面就去掉 `zero_slot`，纯排版就删掉 `slot_hints`；`layouts 为空但缺 layout_note` → 补一句为什么不做。

**3 轮仍失败 → 把错误原样呈给用户**，不静默降级、不绕过校验。

### 6. 回报 dispatch 摘要

落地成功后，读 `split/dispatch.json` + 结果 JSON 的 `beats`，向用户交代：
- 各车道 beat 数（A_ROLL / MG / AI_DRAMA / FILM_BROLL）。
- **被跳过的 beat**（span 内 utterance 全被剪，`beats.skipped[]`）及原因；原因是 `covered_by_layout` 的是**被版式窗口接管、不派单的叠层**，说清是哪个窗口接管了哪几颗。
- **被收缩的 beat**（部分被剪、按存活句包络收窄，`beats.shrunk[]`）——提示人工复核。
- **版式窗口**：几个窗口、各盖哪几个 beat、怎么排（`visual_brief`），哪几个是满屏卡（零槽位）；有窗口长度或总覆盖率的告警照实说。`layouts: []` 时引述 `layout_note`。
- **叠层**：派了几颗（被版式窗口接管的不算），对照密度下限（每 20–30 秒口播至少 1 颗、整片至少 2 颗）够不够；零叠层时引述 `overlay_note`，`gtrk split` 报了「零叠层且无 `overlay_note`」的告警照实说。
- **满屏 MG 转来的满屏卡**（结果 JSON 的 `layouts.converted`，回执里「B07 → LB07」那行）：照实说转了哪几段；派单 `layouts_declared: false` 时交代精剪包装会先 `--mode split` 做满屏卡、再 `--mode auto` 补其余窗口。
- 下游各拿各的：`dispatch.mg`（MG 槽位表，`composition_id` 已按 `<工程slug>-<beatId>` 命名）/ `dispatch.film_broll`（B-roll 检索队列）/ `dispatch.ai_drama`（AI 动画队列）/ `dispatch.composite`（合成窗口，`gtrk composite plan --mode split` 读它）。

### 7. 交棒下游 SOP（按请求范围决定交不交棒）

dispatch 落地、摘要报完之后，**看用户这次要多少**：

- **请求覆盖下游 → 按序交棒**：用户要成片、出片、完整包装、一条龙，或点名要铺 B-roll、字卡、BGM、字幕中的任一项；或你是被 `/gtrk-oralcut` 按「请求覆盖下游」接力过来的（oralcut 只在用户要成片时才接力，那次接力就是结论，别让用户把同一句话再说一遍）；或这个会话里先前已说过「一路做到成片」。这时不追问「要不要继续」，按下面的次序往下走。
- **窄请求或判不清 → 停在派单**：用户只要拆分稿、派单、视觉拆分、派分镜、车道分配；或只说「帮我拆一下」，看不出要不要往成片做。这时交付上面的 dispatch 摘要后停下，**一句话交代下一步，不发问**，并点明下一步会改工程。示范：「派单出来了：MG N 槽 / B-roll M 段 / AI K 段（人读版在 `split/visual-split.md`）。要往成片做的话，下一步是按派单铺 B-roll 底轨，会往工程里加几条候选轨，你说一声我就接着做。」

⚠️ **上面的说法只是举例、不是白名单**——判据是「**用户的请求覆盖不覆盖下游**」，换个说法照样得听懂。**判不清按窄请求处理**，也不为此在拆分前先发问：误停只多一句话，用户说「继续」就接上；误交棒会往工程里铺候选轨，走公开口检索或本地素材云端编排时还会计费，事后要清理。

#### 作为图纸的一步被调用时

如果你是在按某张图纸（`/gtrk-talking-head`、`/gtrk-narration` 等）跑到拆分这一步，落地后**交回图纸**：以图纸的停点与模式为准（快速成片一杆到底、逐步推进每步停），本节的交棒规则不适用，别自己另起交棒，也别自己停下。

#### 交棒时的次序

下游各车道是**有先后的 SOP、每步用户可介入**，**不是并行一次铺完**。次序：

> **③ 底轨三源铺齐（影视素材 / 本地素材 / AI 情景片段）→ ④ 全局抽帧检查画面构图 → ⑤ `gtrk subtitle lay` 上字幕 → ⑥ 合成（版，含满屏卡，`/gtrk-composite`，窗口取自你写的 `layouts`）→ ⑦ 叠层（`gtrk mg`）→ `gtrk render` 收口**（BGM 不受顺序约束；位次正本 `production-order`，公约 §二⁗）

**为什么是这个序**：**AI 情景片段属于底轨画面家族，不是叠层**，它和 B-roll 一起先落位。合成与叠层的排版都要「因势象形避主体」，**依赖底轨的最终画面构图**；若 AI 片段在它们之后才回铺，底轨构图就变了，先做的排版是对着「还没有 AI 画面的底轨」做的，AI 片段落位后必然错位、甚至盖住 AI 画面主体。
**版在叠前**：合成先落位，叠层只产在窗口以外——整段落在窗口里的叠层你在拆分时就没派（`covered_by_layout`），合成后加的窗口由 `gtrk mg status` 标出。**字幕在版前**：合成接管字幕时要读字幕输入，字幕后上场景就得重建。

> ⚠️ 旧序（MG 在 AI 情景动画之前）的理由写的是「越往后叠得越上层」——**那是把「工序次序」误当成了「图层次序」**。工序上 AI 片段必须先落位；图层上它本来就在底轨。

按序推进、每步替用户跑命令，**关键检查点停下等用户确认**再进下一步；哪条车道 dispatch 队列为空就跳过。

- **③ B-roll 底轨（两条腿，同一阶段）**
  - **影视 / 本地素材腿**（`dispatch.film_broll` 非空）：跑 `gtrk matrix --project <目录>`（检索 + 候选铺轨）→ **提示用户 opencut 里挑选/调整 B-roll**（小眼睛切换对比）。
  - **AI 情景片段腿**（`dispatch.ai_drama` 非空）：触发 `/gtrk-ai-drama` skill（持通用分镜 craft + 读栏目 style-lock）写人设与分镜稿（四段描述 + 独立视觉基调 + 时长预算）→ 问用户走哪条路出片（整套内置 AI 视频流程 / AI 动画制片工作台 / 用户自己出）→ 回轨包用 `gtrk ai-drama lay` 回填独立 AI 轨（实在打不成包才由用户手动回铺）。
  - ⚠️ **异步等待的口子**：AI 出片要等（内置流程每段都要等用户挑，走工作台或自己出可能拖几天），严格串行会把后续无限期卡住。故 `dispatch.ai_drama` 非空时，进 ⑥ 合成与 ⑦ MG 的硬门是「**AI 片段已回铺 ∨ 用户明示先跳过**」。走「明示跳过」时你 MUST 把**与 AI beat 相邻或重叠区间的 MG 颗粒**（合成窗口同理）标记为「AI 回铺后待复查构图」，并在交棒 `render` 时把该清单复述给用户——**MUST NOT 静默跳过**。
- **④ 全局抽帧检查画面构图**（关键检查点，无专属 skill、是 agent 纪律）：对**三源合并后的最终底轨**抽帧，看主体位置 / 安全区 / 画面朝向 / 明暗，供合成选片与叠层避让使用。**MUST 停下等用户确认构图无误**再往下走（这与 ③ 铺完那次确认是两次不同的确认）。
- **⑤ 字幕**：`gtrk subtitle lay --project <目录>`（样式取用户拍板值，没选用 default）。
- **⑥ 合成**（`dispatch.composite` 非空，含满屏卡）：交棒 `/gtrk-composite`，入口 `gtrk composite plan --mode split`——窗口就是你写的版式窗口（满屏卡照「满屏卡」一节做），`visual_brief` 与 `slot_hints` 进各窗口的上下文；派单 `layouts_declared: false`（窗口全是满屏 MG 转来的满屏卡）时接着 `--mode auto` 补其余窗口。`layouts: []` 且没有满屏卡就跳过，交代 `layout_note`。
- **⑦ 叠层**（`dispatch.mg` 非空；为空只在拆分稿写了合格的 `overlay_note` 时成立，否则先回本 skill 按密度补派）：先跑 `gtrk mg status` 看 `todo`（被合成接管的槽位不产），由**栏目 MG 生产 skill** 按各槽位 `handoff`（theme/duration_hint/category）产 html-particle 颗粒，再跑 `gtrk mg --project <目录>`（lint + 铺轨）。

**各车道的生产 skill 由栏目配置解析（业务分离）**：读 `style.skills[]`，取 `produces` 归一（旧 `RRV_MG`→`MG`）== 该车道 的条目 → 触发其 `ref` 指向的 skill；`routing:"none"` 跳过；无匹配 = 无生产 skill（B-roll 无需、A_ROLL 就是口播本身）。生产 skill 是栏目资产、留纯净、不知 gtrk 命令。

> 每车道有专属**驱动 skill**（懂 SOP 位置 + 管用户检查点）：请求覆盖下游时，拆分派单后**交棒 ③ `/gtrk-matrix`**（B-roll 底轨的影视/本地素材腿），AI 车道非空时它再交棒同阶段的 `/gtrk-ai-drama`；三源落齐 + ④ 抽帧检查过后，上字幕、交棒 ⑥ `/gtrk-composite`，最后 ⑦ `/gtrk-mg`。你（agent）触发 `/gtrk-matrix` 起步即可。**agent 替用户跑 CLI，用户只对话。**

#### 逃生门：两种信号都要认（范围 + 节奏）

请求覆盖下游时，上面的按序交棒是**默认**，但**用户若还表达了范围保留或节奏保留，
SHALL 停在派单这一步、SHALL NOT 自动交棒**。两者语义正交，认漏一个都会误冲：

- **范围信号 = 走多远**（我只要这一个产物）：「只要这份拆分稿」「派单出来我先看看」「先不铺轨」。
- **节奏信号 = 怎么走**（每步停等我）：**「逐步推进」**（本仓公约立法定名的正式模式名，
  定义就是「每步停等确认」，用户会照着这么说）、「一步步来」「先 X 然后我们再说」
  「我看看再定」「等我确认」。

⚠️ **词表只是举例、不是白名单**——判据是「**用户表达了节奏/范围保留**」，换个说法照样得听懂。
特别注意「先 X **然后**我们逐步推进」：用户明说了还要往下，**范围**逃生门逐字不成立，
但**节奏**逃生门成立 ⇒ **停**。

停下时**必须交代下一步是什么、他说一声就继续**（例：「派单出来了：MG N 槽 / B-roll M 段 / AI K 段。
按你说的逐步来我先停在这，下一步是铺 B-roll 底轨，你说一声我就接着做」），别退化成事事请示。

**请求覆盖下游、又没有这两类信号时，照旧有序推进**，每步替用户跑命令。

---

## 拆分方法论（沿《实在界漫游指南》视觉语法精华）

> **词表随栏目配置**：下文的叙事功能（narrative）与容器阶段（container_stage）枚举、底轨三态，是**默认栏目《实在界漫游指南》的词表**，不是固定枚举。`gtrk split` 的校验源 = 有效栏目配置的 vocab（`--column <id>` 或 config `defaultColumn` 选取，配置文件在 `~/.gitruck/columns/<id>.json`）；别的栏目可自定义自己的叙事语法（科普=论点/论据/结论、带货=痛点/卖点/促单……），配置 `fallback.unknown_narrative="allow"` 时甚至可用纯自由串。零配置 = 默认栏目，行为与下文完全一致。lane 四车道仍是硬枚举（管线承重面），不随 vocab 放宽。

### 四车道语义（lane 四选一）

- **`A_ROLL`（真人出镜）**：信任感来自「观众看见真人正在说」。优先给：体验式钩子、立场转换、关键悬念、情绪抱持、理论升华、结尾发问。
- **`MG`（动态图 / motion graphics）**：主要任务是「让观众看懂结构」。优先给：容器概念展开、抽象结构翻译、多概念映射、网络/流程/关系图、容器反转、回扣时的系统动态图。`MG` 车道只派**叠层**：只在现有画面上点一个对象（`category: overlay`，更常见的写法是底轨车道 + overlay aux）。盖住整幅的纯排版（网络 / 流程 / 关系图、数据图表、章节卡）属版——写零槽位版式窗口（满屏卡），底下的 beat 派 `A_ROLL`；要讲者同屏或素材画面一起排的，改派底轨车道 + 带槽位的版式窗口。
- **`AI_DRAMA`（AI 情景动画）**：靠「演绎一个具体历史瞬间」成立。优先给：历史事件再现、理论家/名人/时代场景的动作演绎、有明确年代·人物·地点暗示的桥段。
- **`FILM_BROLL`（影视素材）**：靠「沉浸感、情绪、现实质感」成立。优先给：日常痛感、都市情绪、社会事件氛围、关系案例沉浸——不适合 MG 讲解、也不需要历史 reenactment 的段落。

### 八叙事功能（narrative）

`mirror-hook`（镜像钩子）· `demolition`（拆解）· `container-translation`（容器翻译）· `abyssal-fall`（坠入深渊）· `holding`（抱持）· `reversal-elevation`（反转升华）· `callback-closure`（回扣收束）· `typography-emphasis`（文字强调）。按叙事职责分类，不按形状分类。

### 七容器阶段（container_stage）

若全片有「容器贯穿线」，为每个 beat 标一个阶段：`none`（未调用）· `seed`（首次登场）· `expand`（讲清容器本身）· `translate`（用容器翻译理论）· `rupture`（推向真相/谷底）· `flip`（希望面/结构反转）· `callback`（意象被重新调回）。容器线应贯穿三幕，而不是只在中间出现一次。

### 切分触发器（何时切出新 beat）

遇任一即考虑切：**主层改变** / **叙事功能改变** / **容器阶段改变** / 出现停顿·静音·金句·发问 / 解释职责从「讲感受」变「讲结构」 / 某辅助层升级为主要理解入口。**不要因一个逗号句号就切——只在视觉职责变化时切。**

### 辅助层八类（aux_layers）

`quote-card`（金句卡）· `term-callout`（术语解释）· `network-diagram`（关系图）· `archive-caption`（档案标注）· `pause-card`（停顿卡）· `data-annotation`（数据标注）· `timeline-tag`（年份/时间标注）· `overlay`（叠层颗粒）。辅助层不是装饰，是补充理解职责。挂载范围三型：`"same_beat"`（同 beat）/ `{from,to}`（id 区间）/ `{trigger:"uNNNN"}`（触发点）。

**前七类纯建议性**（只进人读稿一行摘要，不承接派单）；**第八类 `overlay` 承接颗粒派单**——底轨主视觉（讲者、`FILM_BROLL` B-roll）之上叠一颗透明颗粒、点出一个对象时用它，必带 `handoff:{visual_job（必填,见上节）, visual_brief?, duration_hint（正数秒,必填）, category?, slug_hint?, theme?, bg?}`。⚠️ overlay aux 是**叠**：一颗一件事，`visual_job` 只取 `statement`、`decor` 或单个数的 `data`；底轨之上要画「两样东西的关系」、概念图解、多元素图表 ⇒ 那不是叠层，开版式窗口（纯排版就写零槽位窗口 = 满屏卡），别把它塞进一颗透明颗粒。落在版式窗口里的 overlay aux 一律不派（`covered_by_layout`），那里要强调的东西写进窗口的 `visual_brief`。`gtrk split` 落地时投影成派生颗粒（`composition_id=<slug>-<beatId>-aux<n>`，进 `dispatch.mg`，后续 `gtrk mg` 铺透明颗粒）。脑手分工：**你（脑）判断该不该叠 overlay、写 handoff 语义；CLI（手）投影落轨写时码**。`overlay` mount 只用 `same_beat` / `{from,to}`（`{trigger}` 一期不支持，会被 skip 告警）。细则见 `references/field-schema.md`。

**何时叠 overlay（通用原则，别只想着「底轨之上叠概念图」）**：另一条高频触发是**重点词 / 点题强调**——文稿出现「**这就是 X**」「**这正是 X**」「**X，其实就是 Y**」「**说白了就是 X**」这类**点题、下定义、指认关键概念**的短语时，在该 beat 叠一层 `overlay` 透明颗粒，把**关键词/关键概念视觉「点」出来**（浮在主视觉之上、不挡主体），让重点被强调、而非随口播平铺过去。这是给透明叠层的一条**系统性来源**：每条口播里的点题/定义句，都是 overlay 候选——常能显著提升叠层密度。判断权仍在你（脑）：**不是每个「这就是」都叠**，挑真正的点题、关键定义、概念指认、金句收束处；**overlay 稀缺才有力，滥用则失焦**。（叠层长什么样、用什么强调色/动效，归栏目的 MG 生产 skill，不在拆分层定。）

**叠层密度（下限，公约 §三⁷）**：射程内图纸的快速成片缺省做叠层，你按这条下限派 `overlay`——**有口播的片子（真人口播、TTS 配音、旁白都算），每 20–30 秒口播至少 1 颗点题叠层（重点词、数字、品名、步骤），整片至少 2 颗**；整段落在版式窗口里的不计（`covered_by_layout`，出片不出画）。挑点题的来源就是上一段：点题 / 定义句、关键数字、品名、步骤编号。这是下限不是目标，「稀缺才有力」照旧——够数之后只在真正值得点的地方再加。派不到下限就是还没拆完：要么补派，要么在顶层 `overlay_note` 写明哪一段为什么没有可点题的对象；一颗都不派时 `overlay_note` 必填，理由只认三种（见「零层理由」）。用户开工说了不要字卡动画 ⇒ 零叠层，`overlay_note` 引他的原话。

### 哪里该开版式窗口（判层一问的提示信号）

下面这些信号常意味着「这段要改变整幅画面的构成」——是提示不是判据，最终仍以判层一问为准（原先合成 `--mode auto` 自己按这张表挑窗口，现在由你在拆分时判）：

| 信号 | 常见的版 |
|---|---|
| 几秒内要连着换好几个画面（多个 B-roll 短镜头） | 逐句换画面，讲者收进圆窗压角 |
| 列举（「第一……第二……」「打耳钉 / 抽烟 / 喝酒」） | 并列卡片逐项亮起 |
| 对照 / 转折（「她会……而妈妈……」） | 上下或左右分区对照 |
| 具体数字成组出现（多个量的比较） | 图表、数轴、对比柱（单个数用叠层就够） |
| 章节转折、开场 / 收尾 | 标题牌、章节过门（讲者缩窗或整幅卡） |

**密度**：窗口总长缺省不超过全片四分之一（超了写 `layout_density_note`）；**先求准再求满**——没有具体可看、也不需要重排的段，让讲者或底轨直出。窗口端点落在 beat 边界，单窗 5–25 秒为宜。

### 升级规则（辅助层 → 主层）

辅助层满足任一条件时，**别再当辅助层**，切出下一个 beat 并把它升级为新 `lane` 主层：连续 2-3 秒成为主要理解入口 / 视觉上占据主体 / 观众看不到它就无法理解当前论证。前文意象在后文被重新调用时，**不要合并两段文稿**——在后文 beat 里写 `callback_of:"B07"`。

## 自检（落地前）

- 有没有机械按句号切？（只在视觉职责变化时切）
- 有没有任何 beat 同时承担两种主职责？（一个 beat 只允许一个 lane）
- 有没有把本该真人承接的段落全交给 b-roll？
- span 里有没有混进 `dropped:true` 的句子？（会被跳过/收缩）
- beat 之间有没有重叠？id 区间有没有倒序？
- FILM_BROLL 有没有 queries？是不是英文长句场景描述（不是中文/关键词堆叠）？exclude 是不是中文？MG 有没有 duration_hint？
- 每个 MG 槽位（含 overlay aux）有没有 `visual_job`？`relation` 的有没有 `visual_brief`？
- ★ 有没有**因为「这段只有一句话」就一律填 `statement`**？逐条回看：这段的意思里**有没有第二个东西与它并置**（对比 / 因果 / 递进 / 聚合）——有就是 `relation`，哪怕你打算用纯文字画它。
- 拆分稿里有没有出现具体模板 id（`tfx-*`）？（判红；派单这一步不该看得见模板库）
- ★ **判层**：每段过了判层一问吗？会改变整幅画面构成的（讲者缩圆窗、多画并置、换底、整幅盖住）开了版式窗口（纯排版的是零槽位窗口 = 满屏卡），没有塞进叠层、也没派 `category: fullscreen` 的 MG？叠层（overlay aux、`category: overlay`）是不是一颗一件事？
- **满屏卡**：零槽位窗口没写 `slot_hints`？窗口底下的 beat 派的是 `A_ROLL`（不是 FILM_BROLL / AI_DRAMA）？`bg` 是 `#RRGGBB` 写法？
- **版式窗口端点**：每个窗口的 `from` / `to` 都落在 beat 边界（或 beat 之间的空隙），没切进某个 beat 中间？窗口之间不重叠、不盖住满屏类 MG beat？
- **窗口里的叠层**：有没有叠层整段落在窗口里？那几颗一律不派——要强调的词写进了窗口的 `visual_brief` 吗？还是这颗叠层其实该挪到窗口外？
- **`layouts` 键**：写了吗？是空数组的话，顶层 `layout_note` 写了为什么不做吗？理由是三种之一吗（用户原话 / 已有烧入包装 / 没有可点题的对象）？窗口总长超过全片 25% 时写了 `layout_density_note` 吗？
- ★ **叠层密度**（公约 §三⁷）：有口播的片子，每 20–30 秒口播至少 1 颗点题 overlay、整片至少 2 颗（落在版式窗口里的不算）？一颗都没派的，顶层 `overlay_note` 写了三种理由之一吗？写的是「省时间 / 省钱」就是不合格，回去补派。
- `transcript_hash` 是不是原样透传自视图？
- 拆分稿里有没有混进任何秒级时码字段？（必须零时码）

---

## 改工程：走 `gtrk patch`，不要裸手改 JSON

跑完之后要**微调某个片段**（挪位置 / 改时长 / 切开 / 改音量）时，一律用 `gtrk patch`：

```bash
gtrk patch move --project <dir> --clip <clip_id> --to 5.0
gtrk patch trim --project <dir> --clip <clip_id> --out -1s
```

**MUST NOT 直接编辑 `.gtrk` 的 JSON。** 片段时码是两套并存的（`clip_st`+`clip_ed` 与
`clip_st`+`duration`）：改一份不改另一份，客户端优先读 `clip_ed`、后端又不强校验它 ⇒
**没人报错，成片却用了陈旧出点**。`gtrk patch` 替你做恒等式同步 + 帧对齐 + 写前全档校验。

> 参数手册在 `AGENT.md` 的「元素级编辑：`gtrk patch`」一节与 README 命令参考。
> 本节**只指路不搬手册** —— 搬过来就会长出会漂移的副本。
