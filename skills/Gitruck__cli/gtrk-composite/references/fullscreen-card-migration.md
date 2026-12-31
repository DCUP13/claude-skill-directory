# 满屏卡迁移说明：栏目 MG 风格里的满屏卡写法 → 栏目 composite 风格

> 适用：栏目的 MG 风格 skill（`style.skills` 里 `produces: "MG"` 的条目）里写过满屏卡——标题牌、章节卡、数据卡、并置面板，
> 凡派单里是 `category: fullscreen`（或 `title`、遗留 `mg-fullscreen` / `op-ed-title`）的那些。
> 背景：满屏卡已并入合成（零槽位合成，`/gtrk-composite`「满屏卡（零槽位合成）」一节）：新拆分稿把它写成零槽位版式窗口，
> 旧稿里的满屏 MG beat 由 `gtrk split` 落地时自动转成满屏卡；满屏卡随合成在本机烘焙出片、不再云渲。

**不迁也能用**：旧派单里的满屏槽位照旧由 `gtrk mg` 产铺、云渲出片。但新稿的满屏卡会走合成——栏目没有 composite 风格时，
合成会先读同栏目 MG 风格 skill、以它为正本按它的硬规则定 `theme.css`（再没有才临场定一套，见 `/gtrk-composite`「风格」一节），
但 MG 风格写的是叠层，整幅版式的写法要合成自己推，可能与栏目的打算有出入。迁过来，满屏卡就和栏目其它合成同一套风格。

本说明只讲怎么迁；**CLI 不替栏目改它的 skill**，迁移由栏目自己做（`/gtrk-style-maker` 可以陪着做）。

## 1. 哪些要迁

在栏目 MG 风格 skill 里找这几类，它们都是「整幅纯排版、没有画面槽位」：

| 系统 | 常见写法 | 迁过去是 |
|---|---|---|
| 标题牌 / 片头标题 | 满屏实心底 + 大字逐字出 | 满屏卡：`.bed` + 标题元素 + `typeOn` |
| 章节卡 | 「第二部分 · 成本」整幅卡，常带进度条 | 满屏卡：`.bed` + `.kicker` / `.h1` + 进度条按 `prog` 走 |
| 数据卡 | 折线 / 柱状 / 数字翻牌，整幅白卡 | 满屏卡：SVG 路径 `draw` + 数字随锚点出 |
| 并置面板 | 「温柔—坚定 / 和善—有立场」两列对照 | 满屏卡：两列同基线 + 破折号 + 右列字重更重 |
| 幕间卡 / 梗卡 | 2–5 秒的整幅转场卡 | 满屏卡（零槽位窗口不告「短于 5 秒」） |

只在现有画面上点出一个对象的（点题词、单个数、印章、角标）是**叠层**，留在 MG 风格里，不迁。

## 2. 时间线写法：GSAP → `CP.render`

满屏 MG 是 GSAP 时间线（注册到 `window.__timelines`、靠 seek 驱动）；合成场景是**逐帧纯函数** `CP.render = (t) => { … }`（`t` = 窗口内局部秒），
同一帧号永远画出同一画面，MUST NOT 用 `Date` / `Math.random` / `requestAnimationFrame` / `setInterval` / `setTimeout`（lint 会拦）。
不要把整条 GSAP 时间线塞进场景再逐帧 seek——那会绕开合成的机检。对照着改写：

| GSAP 里 | 场景里 |
|---|---|
| `tl.from(el, { opacity: 0, y: 26, duration: 0.4 }, 0.2)` | `reveal(el, prog(t, 0.2, 0.4))`（淡入 + 上浮） |
| `tl.to(el, { width: 1200, duration: 0.5, ease: "power2.out" }, at)` | `el.style.width = 1200 * prog(t, at, 0.5, ease.out) + "px"` |
| 逐字出（SplitText / 自写循环） | `typeOn(el, 文本, prog(t, 起, 时长))` |
| 描边动画（`strokeDashoffset`） | `draw(pathEl, prog(t, 起, 时长))` |
| 擦出（`clipPath` 补间） | `wipe(el, prog(t, 起, 时长))` |
| 进、驻留、出（`.from` + `.to` 一对） | `span(t, 进, 出)` 或 `seq(t, 到点, 下一张到点)` |
| 按台词某个词的时刻触发 | 场景规格写锚点 `"anchors": { "名字": ["句 id", "关键词"] }`，场景里 `A("名字")` 取局部秒 |
| 结尾定格驻留到坑位末尾（铁律⑦） | 不用管：`CP.render` 每一帧都画，窗口多长就画多长 |

屏上的字**只用口播原话**：从字幕输入 `subs` 取——`cueAt("subs", t)` 取当前这一条、`cues("subs")` 取窗口内全部、`caption(…)` 直接排一行字幕。
满屏卡的骨架只有这一个输入，**不用也要留着**（合成颗粒要求槽位非空，由它满足）。

## 3. 实心底：`.bed` 与 `--bg`

- 满屏 MG 要在根下第一个全幅子层写实心底（契约铁律 4）；合成场景里**底就是 `.bed`**：骨架已写 `<div class="bed"></div>`，
  拆分稿窗口带 `bg` 时骨架写成 `<div class="bed" style="background:<bg>"></div>`。
- 全片统一的底色写进栏目风格的 `--bg` / `--bg2` 变量（见下），卡与卡之间不用各写各的。
- 深色底用 `.bed.dark`。合成颗粒本来就盖满整幅、合成车道在最上层，不存在「底没落地、底轨透出来」的问题。

## 4. 配色与字体：`theme.css` 变量

合成工具箱的配色与字体全是 CSS 变量，栏目风格写在工程的 `composite/theme.css`（构建时接在工具箱样式之后）：

```css
:root {
  --bg: #F4F1EA; --bg2: #E8E2D6;          /* 底色 */
  --ink: #1D1D1F; --muted: #6B6B70;       /* 正文 / 次要文字 */
  --line: #CFCFCB;                         /* 分隔线 */
  --accent: #E4572E; --accent2: #2E86AB; --accent3: #F2A541; --alert: #C0392B;
  --font: "Source Han Sans SC", sans-serif;
  --font-serif: "Source Han Serif SC", serif;
}
```

把 MG 风格 skill 里写死在颗粒里的色值与字体搬成这组变量；场景里用 `.kicker` `.h1` `.h2` `.body` `.num` `.tag` `.card` `.rule` 这些工具箱样式，
颜色自动跟变量走。需要栏目特有的纹理（纸纹、网点）就在 `theme.css` 里给 `.bed` 加背景图——图要内联或登记成素材，别外链。

## 5. 栏目配置登记

1. 新建（或扩写）一个栏目 composite 风格 skill，产物是 `theme.css` 与满屏卡的版式写法（这张表里的几类各一段）；
2. 在栏目配置 `style.skills` 里登记它：`{ "produces": "composite", "ref": "<skill 路径或名字>" }`；
3. MG 风格 skill 里原来的满屏卡几节改成一句「满屏卡归合成，见 <composite 风格 skill>」，MG 风格只留叠层；
4. 有内置 AI 的栏目，登记完后它做满屏卡时就会读这份 composite 风格。

## 6. 迁移前后对照

迁之前从旧工程里挑一张代表性的满屏 MG（标题牌、数据卡各一张），记下它的静帧；迁之后在同一段写一张满屏卡：

```bash
gtrk composite plan --project <工程> --range <同一段的起止>     # 或重跑拆分后 --mode split 取转来的满屏卡
gtrk composite review --project <工程> --approve W01
gtrk composite scaffold --project <工程>
#（照本说明改写场景）
gtrk composite build --project <工程>
gtrk composite lint --project <工程> --stills <段内某一秒>
```

把两张静帧并排看：配色、字体、底色、文字层级是否一致；不一致就回 `theme.css` 调变量，而不是在场景里写死色值。

## 7. 旧工程怎么切过来

- 重跑 `gtrk split`（拆分稿文件还在就能直接重跑）：满屏 MG beat 转成满屏卡，回执逐条列出「B07 → LB07」；
- 精剪包装：派单 `layouts_declared: false` 时先 `gtrk composite plan --mode split` 做满屏卡，再 `--mode auto` 补其余窗口；
- 满屏卡做成合成之前，`gtrk mg` 会先留着对应的旧满屏颗粒（回执 `kept_superseded`）；做成之后再跑 `gtrk mg`，旧颗粒才剥（`removed_superseded`）。
