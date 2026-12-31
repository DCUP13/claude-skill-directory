# 修好的帧另存回帧图工具

三个修帧技能（去染绿、补画布外帧、去特效）最后都用帧图工具的 `Library.save_as` 另存一个新的待确认版本。它会核对来源、校验帧和事件标记，并把逐帧时长、来源帧号、远程属性、攻击位移和事件音效一起带过去。不要手改 `asset.json`，也不要用 `import_generated` 重新登记修好的 WebP——那样会丢掉标记和动作设置。

```python
import base64
import sys
from pathlib import Path

REPO = Path("<ai-sprite-pipeline 仓库根目录>")
sys.path.insert(0, str(REPO / "frame_tool"))
from library import ACTIONS, Library, library_root

root = library_root()          # 默认库；也可以写 Path("你的动画库")
lib = Library(root / "pending", root / "official")
folder, source = lib.find("<动画ID>")        # asset.json 里的 id；正式包也能直接找到

editor = "editor_frames" in source          # “完整选帧包”要连未勾选帧一起提交
rows = source["editor_frames"] if editor else source["frames"]
replacements = {5: Path("work/fixed/frame_005.png")}   # 键：rows 中的序号，从 1 开始

frames = []
for index, row in enumerate(rows, 1):
    png = replacements.get(index, folder / row["file"])
    item = {"png": base64.b64encode(Path(png).read_bytes()).decode(),
            "duration_ms": row["duration_ms"], "source_number": row.get("source_number", index)}
    if editor:
        item["selected"] = row["selected"]
    frames.append(item)

name = f'{source["creature_id"]}号_{ACTIONS[source["action"]]}_<版本说明>'
data = lib.save_as(source["id"], name, frames, markers=source.get("markers", {}))
print(data["name"], data["id"])
```

要点：

- **帧号**：上面的序号按 `rows` 计算。普通包就是播放顺序；完整选帧包包含未勾选的帧，和工具里帧卡的顺序一致。和用户沟通帧号时先确认用的是同一套编号。
- **标记**：来源有事件标记时必须显式传 `markers`，否则会被拒绝。只替换图片、不改帧序时原样传回即可。
- **画布**：另存时所有帧必须同一尺寸，且宽高都不小于原画布；要扩边就把每一帧（包括没修的）都用透明像素扩到同一画布、同一偏移，原像素不缩放。覆盖保存（`overwrite=True`）不能改尺寸，扩边结果只能另存。
- **名称**：必须以 `<编号>号_<动作中文>_` 开头，版本说明不超过 80 字、不含路径符号；同名已存在会被拒绝，换一个说明即可。
- 另存只生成待确认版本，不会确认为正式资产。是否采用由用户在帧图工具里播放后决定。
