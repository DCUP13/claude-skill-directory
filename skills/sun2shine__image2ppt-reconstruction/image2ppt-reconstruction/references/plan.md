# 运行与计划格式

在项目里创建独立工作目录，先把读取的原图放在眼前。需要本机中文 OCR 时使用带 Pillow、OpenCV、NumPy、rapidocr-onnxruntime 的 Python，例如按仓库说明安装了 requirements-ocr.txt 的独立环境。未安装 OCR 组件可直接看图编排。构建需要 Codex 自带 Node、@oai/artifact-tool、sharp 与带 lxml 的 Python。通过 load_workspace_dependencies 获取当前版本的运行时路径。使用本机 PowerPoint 进行编辑验证。

```powershell
$env:PYTHONUTF8 = '1'
$skill = Join-Path $HOME '.agents\skills\image2ppt-reconstruction'
# $node, $env:RUNTIME_NODE_MODULES, $env:RUNTIME_PYTHON 使用工作区依赖返回值
# $py 是 OCR Python，$source 为原图完整路径
& $py "$skill\scripts\scan.py" $source -o ocr.json
# 看图后根据下方格式编写 plan.json
& $node --check "$skill\scripts\build.mjs"
& $node "$skill\scripts\build.mjs" plan.json draft.pptx
& "$skill\scripts\render.ps1" -Deck draft.pptx -Directory renders -Width 1600
# 在项目根目录执行最终导出。SKILL_DIR 为当前 Presentations 技能目录，工作路径与输出均在项目内
$env:SKILL_DIR = $presentationSkill
& $node "$skill\scripts\finalize.mjs" plan.json draft.pptx output\final.pptx
& $env:RUNTIME_PYTHON "$skill\scripts\structure.py" audit output\final.pptx plan.json
& "$skill\scripts\render.ps1" -Deck output\final.pptx -Directory checked -Width 1600
```

每次用新的输出名和渲染目录。用 $env:IMAGE2PPT_PYTHON 可指定另一带 lxml 的解释器。PowerPoint 脚本只操作未保存的副本，输出正常图和以 -native 结尾的隐藏图片预览。需要复现改字、改线和移动时运行 edit_probe.ps1，传入顶层组及其直接子项名称。示例命令为 `& "$skill/scripts/edit_probe.ps1" -Deck output/final.pptx -Directory probe -Group 进度组 -Text 进度文字 -Frame 进度外框 -Delta 12`。Delta 以磅计，靠近页边的组件可用较小值或负值。遇到资源受限可先按页验证。

## 最小计划

```json
{
  "width": 1280, "height": 720, "font": "Microsoft YaHei",
  "pages": [{
    "background": "#F7FBFE",
    "elements": [
      {"name": "进度组", "children": [
        {"name": "进度外框", "box": [60,60,350,145], "fill":"#FFFFFF", "radius":16, "stroke":"#027B85", "weight":2},
        {"name": "进度文字", "box":[75,80,320,68], "text":[{"s":"当前进度"},{"s":" 85%","color":"#027B85","bold":true}], "px":30}
      ]},
      {"name":"后续方向","shape":"rightArrow","box":[423,114,72,32],"fill":"#147599"}
    ]
  }]
}
```

- 页内元素按绘制顺序排列。box 为 [左,上,宽,高]，全局像素坐标，子元素也用全局坐标。尺寸固定，原图尺寸不同时做等比缩放和居中，crop 仍用原图像素。每页 source 指向原图绝对路径或相对计划文件的路径，建议提供 scan 输出中的 sha256 以防串页。
- 形状支持 rect、roundRect、ellipse、parallelogram、rightArrow、chevron 等 PowerPoint 预设。fill 支持 none、十六进制和 linear(90deg, #ffffff 0%, #cfeffc 100%)。radius 只用于矩形，stroke 为线色，weight 为像素线宽。shadow 例如 0px 2px 4px #102848/20。可选 rotate 为角度。
- 异形对象用 path 数组，坐标相对 box 左上角。例 [["M",0,20],["C",12,0,68,0,80,20],["L",80,30],["L",0,30],["Z"]]。支持 M、L、Q、C、Z，曲线控制点按 SVG 顺序。开放线设置 fill 为 none。
- text 为字符串或多个 {s,color,bold,italic,px,tracking}。字号 px 为像素，导出时四舍五入到半磅，tracking 为字距。默认无内边距、居中、单行，align 支持 left、center、right，valign 支持 top、middle、bottom。可用 wrap:true。长句先核对逐行文本，再看实际渲染。新计划可用 JS 函数生成重复结构，源图文字与 OCR 之间的修正保留在项目中。
- 图片用 crop:[左,上,宽,高] 取自该页 source，保持与 box 比例一致。可选 ellipse:[cx,cy,rx,ry] 为裁剪区域内部的椭圆蒙版，mask 可选 light 提取白色图标，bright 适合浅黄图标，cool 适合蓝白图标，color 提取高饱和区域，dark 提取深色区域，nonpaper 去浅底。没有可靠背景分离依据时直接使用矩形小图。避免携带标题框线、卡片边缘或重复箭头。
- 结构审查会对比组、名称和文字，并检查整页背景图与单张覆盖 80% 以上的位图。必须额外看图检查拼接式底图和缺失部件。

