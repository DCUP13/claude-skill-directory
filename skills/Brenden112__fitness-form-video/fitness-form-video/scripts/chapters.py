"""Build a local chapter player next to the MP4. No CDN or external scripts."""
import argparse
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote, urlsplit

from check import probe
import movekit


def exercise_info(tags, plan):
    linked = movekit.reviewed(plan or {})
    match = re.search(r'\bFFV-MoveKit/(\d+) Exercise data by MoveKit ', tags.get("comment", ""))
    if not match:
        if linked:
            raise ValueError("Plan has MoveKit data but this MP4 has no matching credit")
        return ""
    row = movekit.lookup(match[1])
    meta = movekit.catalog()["metadata"]
    if (plan is not None and linked != row) or meta["source"] not in tags["comment"]:
        raise ValueError("Check the scene plan, MP4 and MoveKit snapshot")
    labels = movekit.labels(row)
    primary = escape("、".join(labels["primaryMuscles"]))
    secondary = escape("、".join(labels["secondaryMuscles"]) or "未标注")
    return f"""<section><h2>动作资料 · {escape(row['zh'])}</h2>
<p>主练标签　{primary}　 /　 协同标签　{secondary}</p>
<p>这些标签用于识别动作和部位，录像无法测出个人肌肉激活比例。</p>
<p>动作数据摘编自 <a href="https://movekit.com/exercises/{escape(row['slug'])}" target="_blank" rel="noreferrer">MoveKit #{row['id']}</a>
<a href="{meta['license']}" target="_blank" rel="noreferrer">CC BY 4.0</a>
<a href="{meta['source']}" target="_blank" rel="noreferrer">中英文数据来源</a></p></section>"""


def create(video, output, sources=(), plan=None):
    video = Path(video).resolve(strict=True)
    output = Path(output).resolve()
    if output.parent != video.parent or output.suffix.lower() != ".html":
        raise ValueError("Use a new .html file in the video folder")
    data = probe(video)
    if not data["chapters"]:
        raise ValueError("Expected a chaptered review")
    title = escape(data["format"].get("tags", {}).get("title", video.stem))
    exercise = exercise_info(data["format"].get("tags", {}), plan)
    buttons = []
    for i, ch in enumerate(data["chapters"], 1):
        start = float(ch["start_time"])
        mm, ss = divmod(int(start), 60)
        name = escape(ch.get("tags", {}).get("title", str(i)))
        buttons.append(f'<button data-time="{start:.6f}"><time>{mm:02}:{ss:02}</time>{name}</button>')
    links = []
    for source in sources:
        url = source["url"]
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
            raise ValueError("Provide a public HTTPS reference")
        links.append(f'<li><a href="{escape(url)}" rel="noreferrer" target="_blank">'
                     f'{escape(source["title"])}</a></li>')
    with output.open("x", encoding="utf-8") as f:
        f.write(f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body{{max-width:1400px;margin:4vw auto;padding:0 3vw;color:#edf7f5;background:#09171b;font:17px/1.7 system-ui}}
main{{display:grid;grid-template-columns:3fr minmax(280px,1fr);gap:20px}}
video{{width:100%}}nav{{overflow:auto;max-height:40vw}}
button{{display:block;width:100%;font:inherit;color:inherit;background:#10272d;text-align:left;border:0;padding:10px;cursor:pointer}}
button:hover,button[aria-current]{{background:#21554f}}time,a{{color:#55e4ba;margin-right:15px}}
@media(max-width:850px){{main{{display:block}}nav{{max-height:320px}}}}
</style><h1>{title}</h1>
<main><video controls playsinline preload="metadata" src="{quote(video.name)}"></video>
<nav>{''.join(buttons)}</nav></main>""")
        if exercise:
            f.write(exercise)
        if links:
            f.write("<h2>训练依据</h2><ul>" + "".join(links) + "</ul>")
        f.write("""<script>
const v = document.querySelector("video"), chapters = Array.from(document.querySelectorAll("button"));
function update(){
 const active = chapters.filter(b => Number(b.dataset.time) <= v.currentTime + .001).pop();
 for(const b of chapters){
   if(b === active) b.setAttribute("aria-current", "true");
   else b.removeAttribute("aria-current");
 }
}
for(const b of chapters) b.onclick = () => {v.currentTime = Number(b.dataset.time); v.play().catch(()=>{});};
v.addEventListener("timeupdate",update);
update();
</script></html>""")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--plan", type=Path, help="Read optional sources from the scene plan")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8-sig")) if args.plan else {}
    create(args.video, args.output, plan.get("sources", []), plan if args.plan else None)
