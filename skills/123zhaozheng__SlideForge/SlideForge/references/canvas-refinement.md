# 可视化蓝图画布工作台（SlideForge Canvas Studio）

在 **模式 B（先用绘图模型生成整页高定蓝图 → 确认后再 1:1 复刻为原生可编辑 PPTX）** 中，用户看完蓝图如果觉得某块布局、图表或配图想微调，纯文字描述位置（例如“把右下角卡片稍微调窄一点”）往往说不清也容易误改其他区域。

**SlideForge Canvas Studio** 提供一套零外部依赖的轻量本地可视化画布，让用户直接在蓝图上**框选（①②③）、自由画笔涂改、画箭头、贴字/贴图**，点一下右下角**「复制涂改图给 Agent」**按钮，即可把带标注的高清图一键写入系统剪贴板——回到对话框 `Ctrl+V` / `⌘V` 粘贴发送给 Agent，所见即所得精准精修！

---

## 一、启动画布工作台

```bash
uv run --with pillow --with requests --with python-dotenv python "{SKILLDIR}/scripts/canvas_studio.py" \
  --session "{session}" --slide 1
```

- 自动识别 `{session}/blueprints/`（也兼容 `rendered/`、`images/` 或 `--dir` 指定的目录）并读取 `blueprint_manifest.json` 里的页标题。
- 默认监听本地空闲端口（首选 `127.0.0.1:8765`）并自动打开浏览器，**100% 离线可用**（零 CDN 依赖）。
- 顶部支持顶部分段控件快速切页、缩放适配、撤销/重做与修改前后的滑动卷帘对比。

---

## 二、核心交互：圈画涂改 → 右下角一键复制给 Agent

1. **左侧悬浮工具栏**：
   - `B` **框选编号批注（①②③）**：拉出虚线高亮框并自动编号，右侧输入简短修改意见；
   - `P` **自由画笔涂改**：平滑曲线随手圈出要改的位置或画布局草图；
   - `A` **指引箭头**：标明元素移动方向或流程流向；
   - `I` / `E` / `T` / `M`：吸管取色、同色遮盖、直接贴字、插入真实截图/贴图。
2. **勾选「复制图上同步印出批注文字」**（默认开启）：会把右侧填写的简短批注以深色毛玻璃小标签叠印在编号旁，Agent 一眼看懂每处圈选的意图。
3. **点击右下角主按钮「复制涂改图给 Agent」**（或快捷键 `Ctrl+Shift+C`）：
   - 优先调用浏览器原生剪贴板 API 毫秒级写入高清 PNG，若受浏览器权限限制则自动触发服务端本地剪贴板兜底（Windows PowerShell / macOS AppleScript / Linux `wl-copy` & `xclip`）；
   - 同时静默备份标注图与归一化坐标 JSON 到 `{session}/canvas_edits/`；
   - 按钮变为绿色确认状态，用户切回 Agent 对话框直接 `Ctrl+V` / `⌘V` 粘贴发出即可！

---

## 三、当 Agent 收到用户粘贴的画布涂改图时

收到用户发来的带框选/画笔标注的蓝图后：
1. 先仔细读懂图中的编号红框、自由画笔圈选与批注文字，确认用户只改哪些区域、哪些区域严禁改动；
2. 如需更新蓝图，优先使用 `scripts/edit_blueprint.py` 做**双图视觉锚定局部精修**（原蓝图作为图片 1、用户涂改图作为图片 2），自动备份原图并彻底清除标注痕迹：
   ```bash
   uv run --with requests --with pillow --with python-dotenv python "{SKILLDIR}/scripts/edit_blueprint.py" \
     --session "{session}" \
     --slide 2 \
     --annotated "{annotated_png}" \
     --instruction "按图中标注修改，其余区域像素级不变，清除所有红框与画笔标注"
   ```
3. 也可在画布页面内直接点击「**✦ 页内 AI 精修**」（直接调用上述引擎并支持顶部「前后对比」与一键版本回滚）或「**⚡ 像素直修保存**」（针对遮盖/贴字/贴图 0% AI 漂移 1 秒生效）。
4. 待蓝图微调满意后，即进入 Step 2 拆组件 1:1 复刻为 100% 原生可编辑 PPTX！
