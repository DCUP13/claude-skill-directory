"""Reconstruct a native group tree, then independently inspect the saved package."""

from pathlib import Path
import sys, json, re, zipfile, collections
from lxml import etree as ET

P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def label(el):
    return el.find("./*/" + P + "cNvPr")


def get_box(el):
    xf = el.find("./*/" + A + "xfrm")
    return [
        int(xf.find(A + t).get(a)) for t, a in [("off", "x"), ("off", "y"), ("ext", "cx"), ("ext", "cy")]
    ]


def group(plan, flat, dest):
    doc = json.loads(Path(plan).read_text(encoding="utf-8-sig"))
    updates = {}
    with zipfile.ZipFile(flat) as src:
        for number, page in enumerate(doc["pages"], 1):
            key = f"ppt/slides/slide{number}.xml"
            root = ET.fromstring(src.read(key))
            tree = root.find(".//" + P + "spTree")
            children = [v for v in tree if v.tag in (P + "sp", P + "pic", P + "cxnSp")]
            items = {label(v).get("name"): v for v in children if v.tag != P + "pic"}
            pics = iter([v for v in children if v.tag == P + "pic"])
            ident = max(int(v.get("id")) for v in root.iter(P + "cNvPr"))
            for el in children:
                tree.remove(el)

            def build(o):
                nonlocal ident
                if "children" not in o:
                    if "crop" in o:
                        el = next(pics)
                        label(el).set("name", o["name"])
                        label(el).set("descr", o["name"])
                    else:
                        el = items.pop(o["name"])
                    if "text" in o:
                        for rp in el.iter(A + "rPr"):
                            rp.set("lang", doc.get("lang", "zh-CN"))
                            ea = rp.find(A + "ea")
                            if ea is None:
                                ea = ET.Element(A + "ea")
                                latin = rp.find(A + "latin")
                                if latin is None:
                                    rp.append(ea)
                                else:
                                    latin.addnext(ea)
                            ea.set("typeface", doc.get("font", "Microsoft YaHei"))
                    return el
                nodes = [build(v) for v in o["children"]]
                coords = [get_box(el) for el in nodes]
                x = min(v[0] for v in coords)
                y = min(v[1] for v in coords)
                w = max(a + c for a, b, c, d in coords) - x
                h = max(b + d for a, b, c, d in coords) - y
                if min(w, h) <= 0:
                    raise ValueError(o["name"])
                ident += 1
                el = ET.Element(P + "grpSp")
                nv = ET.SubElement(el, P + "nvGrpSpPr")
                ET.SubElement(nv, P + "cNvPr", id=str(ident), name=o["name"])
                ET.SubElement(nv, P + "cNvGrpSpPr")
                ET.SubElement(nv, P + "nvPr")
                xf = ET.SubElement(ET.SubElement(el, P + "grpSpPr"), A + "xfrm")
                for tag in ("off", "ext", "chOff", "chExt"):
                    attrs = (
                        {"x": str(x), "y": str(y)}
                        if tag.lower().endswith("off")
                        else {"cx": str(w), "cy": str(h)}
                    )
                    ET.SubElement(xf, A + tag, **attrs)
                el.extend(nodes)
                return el

            for obj in page["elements"]:
                tree.append(build(obj))
            if items or next(pics, None) is not None:
                raise ValueError("Unexpected objects in flat export")
            updates[key] = ET.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        with zipfile.ZipFile(dest, "x", compression=zipfile.ZIP_DEFLATED) as out:
            for entry in src.namelist():
                out.writestr(entry, updates.get(entry, src.read(entry)))


def audit(pptx, plan=None):
    doc = json.loads(Path(plan).read_text(encoding="utf-8-sig")) if plan else None
    with zipfile.ZipFile(pptx) as f:
        assert f.testzip() is None
        size = ET.fromstring(f.read("ppt/presentation.xml")).find(P + "sldSz")
        area = int(size.get("cx")) * int(size.get("cy"))
        keys = sorted(
            (k for k in f.namelist() if re.fullmatch("ppt/slides/slide[0-9]+.xml", k)),
            key=lambda k: int(re.search("[0-9]+", k).group()),
        )
        if doc and len(keys) != len(doc["pages"]):
            raise ValueError("Page count changed")
        output = []
        for i, k in enumerate(keys):
            root = ET.fromstring(f.read(k))
            counts = collections.Counter()
            names = {}
            regions = []
            for obj in root.iter():
                if obj.tag not in [P + "sp", P + "pic", P + "grpSp", P + "cxnSp"]:
                    continue
                name = label(obj).get("name")
                if name in names:
                    raise ValueError("Duplicate name " + name)
                names[name] = obj
                if obj.tag == P + "pic":
                    x, y, w, h = get_box(obj)
                    regions.append({"name": name, "area": round(w * h / area, 4)})
                    counts["picture"] += 1
                elif obj.tag == P + "grpSp":
                    counts["group"] += 1
                elif obj.tag == P + "cxnSp":
                    counts["connector"] += 1
                else:
                    pr = obj.find("./" + P + "spPr/" + A + "prstGeom")
                    kind = pr.get("prst") if pr is not None else "custom"
                    if list(obj.iter(A + "t")):
                        counts["with_text"] += 1
                    else:
                        counts[kind] += 1
            if doc:
                required = set()

                def check(obj):
                    name = obj["name"]
                    required.add(name)
                    saved = names[name]
                    tag = P + ("grpSp" if "children" in obj else "pic" if "crop" in obj else "sp")
                    if saved.tag != tag:
                        raise ValueError("Unexpected type " + name)
                    if tag == P + "sp" and obj.get("stroke") and obj["stroke"] != "none":
                        line = saved.find("./" + P + "spPr/" + A + "ln")
                        if (
                            line is None
                            or line.find(A + "noFill") is not None
                            or int(line.get("w", "1")) <= 0
                        ):
                            raise ValueError("Missing stroke " + name)
                    if (
                        tag == P + "sp"
                        and "path" in obj
                        and saved.find("./" + P + "spPr/" + A + "custGeom") is None
                    ):
                        raise ValueError("Lost editable path " + name)
                    if "text" in obj:
                        text = obj["text"]
                        if isinstance(text, list):
                            text = "".join(p["s"] for p in text)
                        actual = "".join(v.text or "" for v in saved.iter(A + "t"))
                        if actual != text.replace(chr(10), ""):
                            raise ValueError(f"Text changed {name}: {actual}")
                    for child in obj.get("children", []):
                        check(child)
                        if names[child["name"]].getparent() != saved:
                            raise ValueError("Wrong parent " + name)

                for v in doc["pages"][i]["elements"]:
                    check(v)
                if set(names) != required:
                    raise ValueError("Unplanned elements")
                if root.find(".//" + P + "bg//" + A + "blip") is not None or any(
                    z["area"] >= 0.8 for z in regions
                ):
                    raise ValueError("Page-sized image")
            output.append(dict(page=i + 1, counts=dict(counts), pictures=regions))
        print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if sys.argv[1] == "group":
        group(*sys.argv[2:])
        audit(sys.argv[4], sys.argv[2])
    elif sys.argv[1] == "audit":
        audit(*sys.argv[2:])
    else:
        raise SystemExit("use audit <deck> [plan] or group <plan> <flat> <dest>")
