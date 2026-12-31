# 拆分稿字段契约 v1（JSON）

`gtrk-splitter` 的产物是**机器 JSON 拆分稿**（不是 Markdown）——`gtrk split <拆分稿.json>` 校验落地。
目标：LLM 可稳定产出、校验器可硬拒、下游（matrix / mg / ai-drama）可直接消费。

> 时码零触碰：拆分稿里**不含任何秒级时码字段**。轨道时码由 `gtrk split` 落地时现场投影写入 `struct_meta.split` / `dispatch.json`。

## 顶层结构

```jsonc
{
  "contract_version": "v1",              // 固定 "v1"
  "transcript_hash": "<64 位 hex>",      // 必填：原样透传投影视图的 transcript_hash（hash 链，错版硬拒）
  "beats": [ /* Beat[]，见下 */ ],        // 必填非空
  "layouts": [ /* Layout[]，版式窗口，可选；见下「顶层 layouts」 */ ],
  "layout_note": "…",                     // layouts 为空数组时必填（三种理由之一，见「顶层配套字段」）
  "overlay_note": "…",                    // 派出的叠层为零时必填（三种理由之一，见「顶层配套字段」）
  "layout_density_note": "…",             // 可选：窗口总时长超全片 25% 时的交代
  "queues": { /* 人读派单汇总，可选；机器侧不消费，dispatch.json 由 beats 现场生成 */ }
}
```

- `transcript_hash` 不匹配当前 `transcript.json` 的 `text_hash` → **硬拒**（提示转写已变更、需重新导出视图重拆）。
- `queues` 是给人看的四车道汇总（`a_roll/mg/ai_drama/film_broll` 各 `[{beat, note}]`），**可选**；真正的机器派单 `dispatch.json` 由落地时按 beats 现场生成，不读 `queues`。

## Beat 字段

### 必填

| 字段 | 类型 | 取值 |
|---|---|---|
| `id` | string | `B` + 两位起序号（`B01`…）；同稿内唯一 |
| `span` | object | `{from, to}` 两端均为投影视图中存在的 utterance id；`from ≤ to`（id 序）；beats 间**不重叠**（允许留空隙） |
| `base_track` | enum | 口播底轨三态：`真人出镜` \| `口播继续` \| `旁白主导` |
| `lane` | enum | 主层四选一：`A_ROLL` \| `MG` \| `AI_DRAMA` \| `FILM_BROLL`（遗留 `RRV_MG` 读旧归一为 `MG`） |
| `narrative` | enum | 八枚举：`mirror-hook` \| `demolition` \| `container-translation` \| `abyssal-fall` \| `holding` \| `reversal-elevation` \| `callback-closure` \| `typography-emphasis` |
| `container_stage` | enum | 七枚举：`none` \| `seed` \| `expand` \| `translate` \| `rupture` \| `flip` \| `callback` |
| `rhythm` | string | 人读节奏标签（`快剪` / `平稳` / `渐升` / `停顿` / `悬停` / `回扣` 等）；**机器不消费**、只透传 |
| `visual_task` | string | 一句话：该 beat 让观众「看到什么变化」 |
| `irreplaceability` | enum | `必须真人出镜` \| `优先 MG` \| `可被 B-roll 替代` \| `可降级处理` |

### 可选

| 字段 | 类型 | 说明 |
|---|---|---|
| `handoff` | object | 按 `lane` 分型（见下）。`A_ROLL` 不应带，带了被警告忽略 |
| `aux_layers` | array | 辅助层（见下） |
| `fallback` | string | 预算/素材/AI 稳定性不足时的降级方案 |
| `callback_of` | string | 回扣对象 beat id（如 `B07`）；前文意象后文重调时**不合并 beat**，在后文 beat 写此字段 |
| `note` | string | 其他对制作有帮助的信息 |

## 顶层 `mg_visual_job_note`（条件必填）

全片 `visual_job` 为 `relation` 或 `data` 的槽位数为 **0** 时，顶层须具名
`mg_visual_job_note`：一句话说明为什么这条片子通篇只有单一陈述。

⚠️ **MUST NOT 实现成比例阈值。** 比例阈值（「模板占比 ≤ 60%」）是代理指标，两头都不成立：
误伤合法形态（纯字卡包装的口播片本来就该全是模板），又可被「宣告一个例外槽位」绕过，
且任何具体的 N 都给不出依据。「一个都不需要」是可以要求交代的**判断**；「不超过 N%」不是。

纯字卡片是**合法**形态，本条只要求它是个有意识的选择。
版式窗口（见下）里声明了 `relation` / `data` 的，也算这条片子有关系型视觉——关系段按画面三层交给合成，不必再为 MG 槽位补这句。

## 顶层 `layouts`（版式窗口，可选）

版式窗口声明「这个时间窗里整幅画面交给合成（版）」：讲者挪位或缩进圆窗、多画面并置、换底、整幅盖住。
它是**盖在若干 beat 之上的一层声明，不占车道**——beat 的 `lane` 仍写这段底下要什么画面（B-roll 检索照常），
窗口只说这段怎么排。「beat 照派 `A_ROLL` + 在 `visual_task` 里写『交合成层』」的绕法，正式写法就是 beat 照派 `A_ROLL`、再挂一个窗口。

```jsonc
"layouts": [
  {
    "id": "L01",                                   // 必填：L + 两位起序号，全稿唯一
    "span": { "from": "u0042", "to": "u0045" },    // 必填：utterance id 区间，规则同 beat
    "visual_job": "relation",                      // 必填：四档同 MG 槽位（statement | relation | data | decor）
    "visual_brief": "讲者收进右下圆窗，主画面左右两画并置「死循环」与「螺旋上升」",  // 必填：一句话说这段怎么排（几画、谁在哪、何时换）
    "slot_hints": ["讲者：主轨，右下圆窗", "死循环：纯排版的闭环线条"]   // 可选：每个槽位打算放什么（参考，不是绑定）
  },
  {
    "id": "L02",                                   // 满屏卡：零槽位版式窗口（整幅纯排版，没有画面槽位）
    "span": { "from": "u0039", "to": "u0041" },    // 窗口底下的 beat 派 A_ROLL
    "visual_job": "data",
    "visual_brief": "满屏卡：一条双重下降曲线，三个术语随口播依次标在曲线上",
    "zero_slot": true,                             // 可选，缺省 false；true 时 MUST NOT 写 slot_hints
    "theme": "overfitting｜双重下降",              // 可选：主题，原样交给合成作参考
    "bg": "#F4F1EA"                                // 可选：底色 #RRGGBB / #RRGGBBAA（骨架 .bed 用它）
  }
],
"layout_note": "整条是访谈直出，没有要重排整幅画面的段"   // layouts 为 [] 时必填
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | `L` + 两位起序号（`L01`…），全稿唯一 |
| `span` | 是 | utterance id 区间：两端 id 在视图里存在、`from ≤ to`（id 序） |
| `visual_job` | 是 | `statement` \| `relation` \| `data` \| `decor`；版式窗口多为 `relation` / `data`，标题牌加讲者圆窗这类是 `statement` |
| `visual_brief` | 是 | 非空一句话：这段怎么排。合成的设计说明从它起笔（`gtrk composite plan --mode split` 把它作窗口理由） |
| `slot_hints` | 否 | 字符串数组：每个槽位打算放什么；原样写进合成场景的上下文文件，选片时参考 |
| `zero_slot` | 否 | 布尔，缺省 false。true = **满屏卡**（零槽位合成：标题牌、章节卡、数据卡、纯排版的并置面板）——没有画面槽位，与非空 `slot_hints` 并存即拒；不告「短于 5 秒」、不计 25% 密度；窗口底下的 beat 派 `A_ROLL` |
| `theme` | 否 | 非空字符串：满屏卡的主题（`<系统>｜<内容>` 写法照收），原样交给合成作参考 |
| `bg` | 否 | 颜色 `#RRGGBB` / `#RRGGBBAA`：满屏卡的底色（合成骨架 `.bed` 用它）；格式不对告警并忽略 |

满屏卡的屏上文字由合成从口播原话（字幕输入）取，`visual_brief` 写排成什么，不另编文案。
零槽位窗口盖住 `FILM_BROLL` / `AI_DRAMA` beat ⇒ 告警（底下画面会被整幅盖住，检索 / 出片白做；改派 `A_ROLL`）。

**满屏 MG 自动转满屏卡**（merge-fullscreen-mg-into-composite）：`lane: MG` 且品类为满屏类（`fullscreen`、`title`，遗留 `mg-fullscreen` / `op-ed-title`——
即 `CATEGORY_EXPECTED_OPAQUE` 为 true 的四个值；期望透明的 `subtitle` / `explain-subtitle` 不算）的 beat，`gtrk split` 落地时一律转成零槽位窗口：
窗口 id `L` + beat id（B07 ⇒ `LB07`，永不与 `L01` 这类显式 id 相撞），`span` 同 beat，`visual_job` / `theme` / `bg` 取自它的 handoff（`bg` 不合法不写），
`visual_brief` 取 handoff 的 `visual_brief`、没有就取 beat 的 `visual_task`，另带 `converted_from: <beat id>`；该 beat 不进 `dispatch.mg`，在
`struct_meta.split.beats[]` 里按 `lane: A_ROLL` 落地、带 `converted: <窗口 id>`、不带 `category` / `handoff`；挂在它上面的叠层 aux 记 `covered_by_layout`。
新旧拆分稿同一套处理，**拆分稿文件不改**；重跑幂等。落地回执逐条列出转换（人读告警与 `--json` 的 `layouts.converted: [{ beat, layout_id }]`）。
新稿请直接写零槽位窗口。

窗口里不留叠层：出片时整段落在合成窗口里的叠层颗粒一律不出画（合成车道在最上层），要强调的词句由合成场景自己画。
旧稿里写过的 `keep_overlay` 已不支持——校验只告警、忽略，不拒。

顶层配套字段：

| 字段 | 何时必填 | 说明 |
|---|---|---|
| `layout_note` | `layouts` 为空数组时 | 一句话说明为什么这条片子不开版式窗口（「不做合成」也是要交代的判断），只认三种理由之一：① 用户原话说不要（引原话）；② 毛片已有烧入包装（抽帧确认过，写明哪几秒）；③ 这段内容确实没有可点题的对象（写明哪一段、为什么）；省钱、省事、链条太长不算（公约 §三⁷）；合成在空队列时引述它 |
| `overlay_note` | 写了 `layouts` 键、派进 `dispatch.mg` 的叠层为零时（被版式窗口接管、整段被剪的不算） | 一句话说明为什么这条片子不叠，与 `layout_note` 同一口径：三种理由之一：① 用户原话说不要（引原话）；② 毛片已有烧入包装（抽帧确认过，写明哪几秒）；③ 这段内容确实没有可点题的对象（写明哪一段、为什么）；省钱、省事、链条太长不算（公约 §三⁷）；写了就原样带进 `struct_meta.split` 与 `dispatch.json` 顶层，`/gtrk-mg` 派单为空时据它判断能不能收口 |
| `layout_density_note` | 不强制 | 窗口总时长超过全片 25% 时写一句交代（如「用户要整片做合成」）；不写只告警 |

**校验（`gtrk split` 硬查；拒 = 进程非 0、零写入、逐条列出窗口 id 与原因）**：

1. 两端 id 存在、不倒序；窗口之间不重叠 —— 拒；
2. 窗口端点落在某个 beat 的 span 中间 —— 拒（窗口要么整盖一个 beat、要么不碰它；beat 之间的空隙可以作端点）；
3. `lane: MG` 且品类为满屏类（上一段四个值）的 beat 与窗口有交集 —— 拒（它落地会转成满屏卡，同一时刻两个版）；`zero_slot: true` 与非空 `slot_hints` 并存、`zero_slot` 不是布尔、`theme` 为空串 —— 拒；
4. 叠层（`overlay` aux 的挂载区间、`category: overlay` 的 MG beat）**整段**落在窗口内（含满屏 MG 转来的满屏卡）—— 一律不派单，记入结果 `beats.skipped[]`，原因 `covered_by_layout`；它们的 id、`visual_job`、`visual_brief` 记进该窗口的 `covered_overlays`；部分重叠 —— 告警照派；
5. 窗口投影后时长在 5–25 秒以外 —— 告警不拒（零槽位窗口只告长于 25 秒）；
6. 带画面槽位的窗口总时长超过全片 25% 且顶层没有 `layout_density_note` —— 告警不拒（零槽位窗口不计）；
7. `layouts` 为空数组且没有 `layout_note` —— 拒；
8. 写了 `layouts` 键而 `lane: MG` 的主 beat 没写 `category` —— 告警「按叠层理解」（叠层写 `overlay`，满屏卡写零槽位窗口）；
9. 写了 `layouts` 键、派进 `dispatch.mg` 的叠层为零而没有 `overlay_note` —— 告警不拒（结果 JSON 的 `overlays: {dispatched, note?, warning?}` 给出派出颗数；图纸里视为不合格，回头按密度补派或写合格理由）。

**没写 `layouts` 键 = 旧稿**：以上规则全部跳过；稿里也没有满屏类 MG beat 时，落地与本键之前逐字一致（`dispatch.json` 仍为三桶，精剪包装照旧 `--mode auto`）。
有满屏类 MG beat 的旧稿照样转出满屏卡：派单多出 `composite` 队列与 `layouts_declared: false`，精剪包装先 `--mode split` 取满屏卡、再 `--mode auto` 补其余窗口。
写了键（哪怕是 `[]`）= 拆分已经替合成定了窗口，精剪包装用 `gtrk composite plan --mode split`，不再跑 `auto` 另挑。

## handoff 按 lane 分型（校验器硬查）

```jsonc
// lane === "MG"（遗留 "RRV_MG" 读旧兼容）
"handoff": { "visual_job": "relation", "visual_brief": "两列并置、破折号连起来、右列更重",
             "category": "overlay", "slug_hint": "neural-overfit", "theme": "overfitting", "bg": "paper", "duration_hint": 12 }
//   duration_hint（秒）必填；visual_job 必填（见下）；slug_hint / theme / bg / category 可选（bg 底色可由底轨态推导）
//
//   ★ visual_job（必填，gate-mg-visual-job）：这段**为什么要动画**。四档：
//     statement 单一陈述（一句话 / 一个词 / 一个标题）
//     relation  有关系（对比 / 并置 / 因果 / 包含 / 递进 / 聚合 / 循环）—— 须同时填 visual_brief
//     data      具体的量、步骤或拓扑
//     decor     不承载信息（转场 / 角标）
//   ⚠️ **判据是「这段的意思里有没有第二个东西与它并置」，不是「用不用文字」。**
//     一块「温柔—坚定 / 和善—有立场」的并置面板是纯文字画的，但它表达的是对照关系
//     ⇒ relation，**不是** statement。第一档刻意叫 statement 而不叫 text——
//     叫 text 会让「它是文字做的」直接滑成「它是 text 档」，把结构化排版拍平成字卡。
//   ⚠️ 本字段 MUST 必填、MUST NOT 有缺省值：可选字段在存量派单与偷懒路径上都会走缺省，闸等于没开。
//
//   visual_brief（relation 档必填）：一句话说清**这个关系靠什么视觉手段成立**。
//   ⚠️ **MUST NOT 被要求是非文字的**：「两列并置、破折号连起来、右列更重」与「三个齿轮咬合」
//     是同一类合格答案。要求「必须非文字」会把**用排版画关系**这条路堵死，而那恰恰是要保住的东西。
//
//   ⚠️ 派单阶段 MUST NOT 引用具体模板 id（`tfx-*`）：判「这段要什么」的那一步不该看见模板库，
//     否则会从「库里有什么」倒推「这段需要什么」。产物里出现模板 id ⇒ 判红。
//   ⚠️ duration_hint 语义（2026-07-24 主理人硬性规定）：只是「动画主叙事时长」参考，供生产 skill 排布节奏；
//   落轨 clip 恒占满槽位包络（track_ed − track_st），颗粒 tl 总长须 ≥ 包络、终态定格或有限循环驻留、
//   禁全局渐隐退场（gsap-emit v1 铁律⑦）。别把 duration_hint 当颗粒寿命写短。
//   category（颗粒品类子类型，裁决⑩）：overlay（透明叠加,叠在 A-roll/B-roll 上,不挡主体）——MG 车道只派叠层，写它。
//     fullscreen（不透明满屏）：**已并入合成，落地自动转换**——整幅纯排版写零槽位版式窗口（满屏卡，见上「顶层 layouts」），
//     不再派 MG；旧稿里的 fullscreen / title（及遗留名）beat 落地转成满屏卡、不进 dispatch.mg。
//     缺省=下游按颗粒 HTML 根 background 反推透明度；写了 layouts 键的稿里缺省会告警「按叠层理解」。
//     二期扩 subtitle/title。供剪辑器色带按品类分层(叠加/满屏 各一行)。
//     读旧兼容：遗留品牌值 rrv-overlay/mg-fullscreen/explain-subtitle/op-ed-title 仍认。

// lane === "FILM_BROLL"
"handoff": { "queries": ["lonely person in a city apartment at night", "exhausted commuter on a crowded subway train"], "shots": 6, "per_shot_sec": 2, "exclude": ["卡通", "水印"] }
//   queries（非空字符串数组）必填；shots / per_shot_sec / exclude 可选
//   queries 语言规范（经真机中英 A/B 校准）：
//   - 用**英文长句场景描述**（5-12 词，谁+在哪+做什么），不是关键词堆叠——检索后端向量模型英文场景级命中明显更准
//   - 每条 query 只装一个场景意象，多意象拆成多条
//   - **避多义/字面义强的动词**（"pointing" 会召回手指特写、"hunting" 召回猎人——改用 "giving suggestions in a meeting" 这类场景语义）
//   - **exclude 保持中文**：负向过滤匹配的是服务端返回的中文 note，写英文会失效
//   anchors（可选，关键词锚 · add-keyword-anchored-broll）：[{ keyword, utterance, query }] ≤2 个/beat——
//   - keyword 照原句抄写（须为所在句 text 子串）；utterance 为该句 id（须在本 beat span 内）；query 写该词的英文视觉描述
//   - 语义：铺轨把锚 query **原始 sim 最高的合格命中**（原始检索相似度，不是 mark/highlight 融合分）
//     钉在关键词说出时刻（句级时码内插 −0.5s 提前量）；无合格命中自动降级普通槽
//   - 锚预留**优先于**普通序贯槽消费（铺轨前先为每锚锁住 sim 第一名，落位或降级后立即释放）；
//     取不到第一名时锚 outcome 如实报名次与去向（第几名 / 第一名被谁取走），不静默当成钉准
//   - 圈「贵大奇多」类看点实词（地名/奇观/数字头衔），虚词泛词勿圈；圈定指引见 SKILL.md「关键词锚」节

// lane === "AI_DRAMA"  —— 全可选（下游框架 skill /gtrk-ai-drama 有推断默认）；platform 只是给 /gtrk-ai-drama 的出片偏好提示，写不写都会问用户走哪条路
"handoff": { "narrative": "trauma-repetition", "theme": "freud-fort-da", "emotion_stage": "abyssal", "platform": "video-gen", "shot_count": 5 }

// lane === "A_ROLL"  —— 无 handoff
```

## 辅助层字段（aux_layers[]）

```jsonc
{
  "type": "quote-card",                        // 八类：quote-card | term-callout | network-diagram
                                               //       | archive-caption | pause-card | data-annotation | timeline-tag | overlay
  "mount": { "from": "u0001", "to": "u0002" }, // 挂载范围三型："same_beat" | {from,to} | {trigger:"uNNNN"}
  "role": "金句提炼",                           // 职责：金句提炼/术语解释/关系表达/证据标注/停顿加压/情绪聚焦/回扣提示
  "necessity": "强建议",                        // 可选：必须 | 强建议 | 建议 | 可省略
  "note": "为什么加它",                         // 可选
  "promote_condition": "若连续承担主要理解职责，则升级为下一个 beat 主层",  // 可选
  "fallback": "该辅助层不可做时的替代方式"       // 可选
}
```

- `mount` 里的所有 id（`from`/`to`/`trigger`）MUST 为视图中存在的 utterance id，否则硬拒。
- 辅助层是补充理解职责，不是装饰。满足升级规则时**切出新 beat 升级为主层**，别硬塞辅助层。
- 前七类是**纯建议性**（人读稿一行摘要，不承接派单）；第八类 `overlay` 是**承接颗粒派单**的叠层类型（见下）。

### `overlay` 叠层颗粒 aux（第八类，承接派单）

`overlay` = 与底轨主视觉（如 `FILM_BROLL` 电影感 B-roll）**同段共存的透明概念颗粒**——想「底轨放实拍情绪镜头、其上叠一层 MG 透明图解/金句」时用它。与前七类不同，`overlay` aux 必带 `handoff`，由 `gtrk split` 落地投影成派生颗粒（进 `dispatch.mg` + 合成 `struct_meta.split.beats`），后续 `gtrk mg` 铺出透明颗粒盖在底轨上。

```jsonc
{
  "type": "overlay",
  "mount": "same_beat",                        // same_beat（复用当前 beat 落轨区间）| {from,to}（子区间）；{trigger} 一期不支持
  "role": "概念叠层图解",
  "handoff": {                                 // overlay 必带（镜像 MG lane 的 handoff）
    "duration_hint": 6,                        //   必填正数秒（该 aux 要生成颗粒，无时长不成立；缺/非正数硬拒）
    "category": "overlay",                     //   可选品类（软校验，非法只告警不拒；派生颗粒实际 category 恒 "overlay"）
    "slug_hint": "overfit-mirror",             //   可选：颗粒 slug 提示
    "theme": "overfitting",                    //   可选：主题
    "bg": "transparent"                        //   可选：底色（叠层通常透明）
  }
}
```

- **mount 投影**：`same_beat` → 复用当前 beat 的 `track_st/track_ed`；`{from,to}` → 取该子区间存活实例的包络（全被剪则计入 `skipped` 不落）。**`{trigger}` 点挂载一期不支持**（无干净源区间，`duration_hint` 是时间线秒非源秒 → 跟随会不准）：遇到计入 `skipped` + 告警，二期再补。
- **composition_id 命名**：派生颗粒 = `<工程slug>-<beatId>-aux<n>`（`n` 从 1，位置计数）；同 beat 主颗粒仍是 `<工程slug>-<beatId>`。「一 beat 一 composition_id」松绑为「`composition_id` 全局唯一，一 beat 可派生主 + N 个 `-aux<n>` 颗粒」。
- **一期约束**：`FILM_BROLL` 主（底轨不产 MG 颗粒）+ 一颗 `overlay` aux 同段安全；`MG` 主 beat 再挂 `overlay` aux 会同段两颗撞一轨（后续拆轨），先避开。

## 落地产物（CLI 写，供参照）

- **`.gtrk` 的 `struct_meta.split`**：`{contract_version, transcript_hash, projected_at, material_id, beats:[{id, lane, span, track_st, track_ed, source_ranges, narrative, container_stage, visual_task, shrunk?, handoff}]}`——投影时刻快照。
  **谁负责重投影**：CLI 的消费方命令（`gtrk mg` / `gtrk matrix`）**每次消费都自己现场重投影**（`transcript × 当刻 .gtrk`，与 `gtrk split` 落地同一段代码），所以**用户在 split 之后继续微调口播轨是常态、无需重跑 split**；只有**拆分稿本身**变了才要重跑 `gtrk split`。快照只在重投影不可行时（transcript 缺失 / 工程定位不到 / 主轨查不到口播素材）作回退值，届时命令会显式告警并在 `--json` 里标注降级。
  - `material_id`：口播素材 id（= transcript.material_id），消费方脱离 transcript 文件即可定位素材。
  - `beats[].source_ranges`：`[{st, ed}]` 源时基秒（v1 恒单元素 = span 源包络，含句间静默与被剪词）——**源时基不随时间线编辑漂移**，消费方以「源区间 ∩ 当刻颗粒源窗口」投影可得实时覆盖（客户端色带跟随模式即此）。
- **`split/dispatch.json`**：`{mg:[{beat, composition_id, duration, visual_job, visual_brief?, category?, theme, bg, slug_hint, track_st, track_ed, span}], film_broll:[{beat, queries, shots, per_shot_sec, exclude, track_st, track_ed, span}], ai_drama:[{beat, ...handoff, track_st, track_ed, span}]}`（去品牌化前 `mg` 键为 `rrv_mg`，消费方 `mg ?? rrv_mg` 双读）。
  - **`span:{from,to}`**：该条目对应的 utterance 区间——派单**自述「派什么」**，消费方据它现场重投影，时码不再是派单唯一的权威内容。**aux 派生条目写的是 aux 自己的 span**（`mount` 为子区间时 ≠ 主 beat span）；注意 aux 条目的 `beat` 字段记的仍是**主 beat id**，所以按 `beat` 回查 `struct_meta.split` 会把 aux 错算成主 beat 的整段窗口——要回查一律用 `composition_id`。
  - **`track_st/track_ed` 是快照**：投影那一刻的值。老档（无 `span`）消费方会回落到 `struct_meta.split.beats[].span` 定位，照样重投影。`composition_id` = `<工程slug>-<beatId>`（MG 颗粒 `data-composition-id` 直接用它，打通 beat↔颗粒命名）；`overlay` aux 派生颗粒 = `<工程slug>-<beatId>-aux<n>`（`n` 从 1）——`composition_id` 全局唯一，一 beat 可派生主 + N 个 `-aux<n>` 颗粒。
  - **`composite:[{layout_id, span, track_st, track_ed, source_ranges, visual_job, visual_brief, slot_hints, zero_slot?, theme?, bg?, converted_from?, covered_overlays?}]`**（拆分稿写了 `layouts` 键、或满屏 MG 转出了满屏卡时出现，`[]` 也照写；顶层另带 `layout_note` 与 `layouts_declared`，拆分稿写了 `overlay_note` 时也一并带上）：版式窗口派给合成的队列。时码同为快照——`gtrk composite plan --mode split` 与 `gtrk mg` 的接管判定都按 `span` 现场重投影，与 `dispatch.mg` 同一套投影代码。`slot_hints` 缺省 `[]`；`zero_slot` 只在满屏卡时出现（`true`）；`converted_from` 只在由满屏 MG 转来时出现；`covered_overlays: [{id, visual_job?, visual_brief?}]` 只在接管了叠层时出现。有转换窗口时按时间先后排。
  - **`layouts_declared`**：只要写了 `composite` 就写——拆分稿有 `layouts` 键为 `true`（精剪包装只跑 `--mode split`）；没有、只因满屏 MG 转换才出现窗口为 `false`（先 `--mode split` 再 `--mode auto`）。
- **`struct_meta.split.layouts`**：与 `dispatch.composite` 同形的快照（与 `composite` 同时出现）；`struct_meta.split` 其余键不变。由满屏 MG 转来的 beat 在 `beats[]` 里按 `lane: A_ROLL` 落地、带 `converted: <窗口 id>`、不带 `category` / `handoff`。
- **结果 JSON `beats.skipped[]`**：被版式窗口整段接管的叠层记 `{ beat: "<beatId>" | "<beatId>-aux<n>", reason: "covered_by_layout", layout: "L01", note }`——它们不进 `dispatch.mg`、也不合成 `struct_meta.split` beat（出片时窗口里的叠层本就不出画，派了是白产）。
- **`split/visual-split.md`**（`--md`）：由机器 JSON 单向渲染的人读稿，不回读。写了 `layouts` 键时多一节「版式窗口」：窗口、覆盖的 beat、怎么排、被接管而不派的叠层。

## 落地时的 dropped 处理（你要知道）

- beat 的 span 内 utterance **全部** dropped（在当前时间线被剪光）→ 该 beat 被**跳过**（不写标注、不进派单），进 result 报告。
- **部分** dropped → beat 轨道区间按存活 utterances 的包络**收缩**、标 `shrunk:true`，进报告提示人工复核。
- 所以：别把 `dropped:true` 的句子划进 span；想让某段进画面，先让用户在客户端恢复它（拉长 clip）再重导视图。
