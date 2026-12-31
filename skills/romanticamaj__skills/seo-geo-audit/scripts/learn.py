#!/usr/bin/env python3
"""Let the knowledge grow, and keep every step visible and reversible.

  learn.py scan                     which watched official pages changed since last time
  learn.py due                      which claims should be read again at their source
  learn.py propose finding.json     put one finding forward; the evidence decides what it may change
  learn.py show [CLAIM]             the claims, or one claim with its evidence and history
  learn.py log | undo L0007         what was learned, when and why; take one step back
  learn.py pending | accept L0007 | reject L0007
  learn.py retire CLAIM --reason "..."
  learn.py experiment new|close|list   your own before/after results
  learn.py export --to FOLDER       copy what came from public sources into the shared claims file
  learn.py doctor                   is the knowledge still consistent and small

Writes only to the local home (and, for export, to the claims file you name). It never touches SKILL.md or a script.
"""
import argparse
import csv
import datetime as dt
import json
import math
import random
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

import knowledge as K
from check import Doc, Live, visible

PLATFORMS = {"google", "bing", "openai", "anthropic", "perplexity", "cloudflare", "indexnow", "any"}
OUTSIDE_KINDS = {"official", "experiment", "observational", "vendor"}
PROBES = {   # the only shapes a learned check can take: data for code that already exists, never code
    "robots_agent": {"agent": r"[A-Za-z][A-Za-z0-9._-]{2,40}", "operator": None, "purpose": r"search|user|training"},
    "meta_token": {"token": r"[a-z][a-z0-9:_-]{2,40}", "blocks": r"index|ai-answer|training", "agent": r"\*|[a-z][a-z0-9_-]{2,40}"},
    "schema_required": {"type": r"[A-Z][A-Za-z]{2,40}", "fields": r"[a-z][A-Za-z.]{1,40}"},
    "schema_retired": {"type": r"[A-Z][A-Za-z]{2,40}"},
}
HARMLESS_TOKENS = {"index", "follow", "all", "nofollow", "noimageindex", "notranslate"}


class Refused(Exception):
    def __init__(self, reasons):
        super().__init__("; ".join(reasons))
        self.reasons = reasons


# ---------- reading a source ----------

def fetch_text(url):
    """The words on a page, or (None, why not). One request, no scripts run."""
    r = Live(0).get(url)
    if r.error or r.status != 200:
        return None, r.error or f"回 {r.status}"
    if urlsplit(r.url).hostname != urlsplit(url).hostname:
        return None, f"被轉到另一個網站 {urlsplit(r.url).hostname}"
    if b"%PDF" in r.body[:10]:
        return None, "是 PDF，這裡讀不了；論文改用 arxiv.org/abs 或 /html 的網址"
    if r.is_html:
        doc = Doc(r.text)
        text = visible([doc.title or "", *doc.text])
    else:
        text = r.text
    return (text, "") if len(text) > 200 else (None, "頁面要執行 JavaScript 才有內容")


def is_official(url, platforms, sources):
    p = urlsplit(url)
    at = f"{(p.hostname or '').lower()}{p.path}"
    if any(bad in p.path.lower() for bad in sources["never_official"]):
        return False
    for platform in platforms:
        for place in sources["official"].get(platform, []):
            if at == place or at.startswith(place.rstrip("/") + "/") or ("/" not in place and at.split("/")[0] == place):
                return True
    return False


# ---------- one finding ----------

def need(cond, reasons, text):
    if not cond:
        reasons.append(text)


def check_shape(p):
    bad = []
    allowed = {"action", "claim", "evidence", "new", "distinct"}
    need(isinstance(p, dict) and not set(p) - allowed, bad, f"unknown fields: {sorted(set(p) - allowed)}")
    need(p.get("action") in ("evidence", "new-claim", "recheck"), bad, "action must be evidence, new-claim or recheck")
    need(re.fullmatch(r"[a-z][a-z0-9-]{2,48}", p.get("claim", "") or ""), bad, "claim must be a short kebab-case id")
    ev = p.get("evidence") or {}
    extra = set(ev) - {"kind", "dir", "url", "published", "group", "conflict", "quote", "note", "sample", "limits"}
    need(not extra, bad, f"unknown evidence fields: {sorted(extra)}")
    need(re.fullmatch(r"https://[^\s<>\"'`]{4,300}", ev.get("url", "") or ""), bad, "evidence.url must be one https address")
    bad += K.lint(ev.get("quote", ""), 400, "evidence.quote", allow_ascii_marks=True)
    need(len(K.norm(ev.get("quote", ""))) >= 15, bad, "evidence.quote is too short to prove anything")
    if bad or p["action"] == "recheck":
        return bad
    need(ev.get("kind") in OUTSIDE_KINDS, bad, f"evidence.kind must be one of {sorted(OUTSIDE_KINDS)}; your own results go through: learn.py experiment")
    need(ev.get("dir") in ("+", "-"), bad, "evidence.dir must be + (supports) or - (contradicts)")
    need(isinstance(ev.get("conflict", False), bool), bad, "evidence.conflict must be true or false")
    if ev.get("published"):
        need(re.fullmatch(r"\d{4}(-\d\d(-\d\d)?)?", str(ev["published"])) and str(ev["published"]) <= K.today().isoformat(), bad, "evidence.published must be a past date")
    if ev.get("kind") != "official":
        need(ev.get("published"), bad, "a study or a vendor article needs evidence.published")
        bad += K.lint(ev.get("group", ""), 60, "evidence.group (who did it)")
    if ev.get("kind") in ("experiment", "observational"):
        for f in ("sample", "limits"):
            bad += K.lint(ev.get(f, ""), 120, f"evidence.{f}")
    if ev.get("note"):
        bad += K.lint(ev["note"], 120, "evidence.note")
    if p["action"] == "new-claim":
        bad += check_new(p.get("new") or {}, ev)
    else:
        need("new" not in p, bad, "evidence for an existing claim can't reword it; propose a new claim instead")
    return bad


def check_new(n, ev):
    bad = []
    extra = set(n) - {"statement", "platforms", "layer", "topic", "ask", "probe", "valid_from", "valid_until", "review_days"}
    need(not extra, bad, f"unknown fields in new: {sorted(extra)}")
    bad += K.lint(n.get("statement", ""), 120, "new.statement")
    if n.get("ask"):
        bad += K.lint(n["ask"], 80, "new.ask")
    need(n.get("platforms") and set(n["platforms"]) <= PLATFORMS, bad, f"new.platforms must be from {sorted(PLATFORMS)}")
    need(n.get("layer") in K.LAYERS, bad, f"new.layer must be one of {sorted(K.LAYERS)}")
    need(re.fullmatch(r"[a-z][a-z-]{2,24}", n.get("topic", "") or ""), bad, "new.topic must be a short word")
    need(ev.get("dir") == "+", bad, "the first evidence of a new claim must support it")
    for f in ("valid_from", "valid_until"):
        need(not n.get(f) or re.fullmatch(r"\d{4}-\d\d-\d\d", str(n[f])), bad, f"new.{f} must be YYYY-MM-DD")
    need(isinstance(n.get("review_days", 180), int) and 30 <= n.get("review_days", 180) <= 730, bad, "new.review_days must be 30 to 730")
    pr = n.get("probe")
    if pr is not None:
        shape = PROBES.get(pr.get("kind")) if isinstance(pr, dict) else None
        if not shape:
            return bad + [f"new.probe.kind must be one of {sorted(PROBES)}"]
        need(set(pr) == {"kind", *shape}, bad, f"new.probe needs exactly {sorted(shape)}")
        for f, rx in shape.items():
            for v in pr.get(f) if isinstance(pr.get(f), list) else [pr.get(f)]:
                if rx is None:
                    bad += K.lint(v or "", 40, f"new.probe.{f}")
                else:
                    need(isinstance(v, str) and re.fullmatch(rx, v), bad, f"new.probe.{f}: {v!r} is not a valid value")
        need(ev.get("kind") == "official", bad, "only a platform's own document may add an automated check")
        need(pr.get("token") not in HARMLESS_TOKENS, bad, f"new.probe.token {pr.get('token')!r} blocks nothing")
        named = pr.get("fields") or [pr.get("agent") if pr["kind"] == "robots_agent" else pr.get("token") or pr.get("type")]
        for v in named:
            need(K.norm(str(v).split(".")[-1]) in K.norm(ev.get("quote", "")), bad, f"the quote doesn't mention {v}")
    return bad


def guards_eligibility(claim):
    spec = K.load_json(K.ASSETS / "checks.json")["checks"]
    p = claim.get("probe", {})
    return p.get("purpose") == "search" or p.get("blocks") in ("index", "ai-answer") or \
        any(claim["id"] in c["claims"] for c in spec if c["gate"] == "eligibility")


def weight(level):
    return {"rule": 3, "supported": 2, "hint": 1, "disputed": 1}.get(level, 0)


def propose(p, home, page_text=None, distinct=False, fetch=fetch_text):
    """Validate, verify at the source, then apply or hold. Returns (event, before, after, verified)."""
    bad = check_shape(p)
    if bad:
        raise Refused(bad)
    claims = K.load_claims(home)
    sources = K.load_json(K.ASSETS / "sources.json")
    ev = {k: v for k, v in p["evidence"].items() if v not in (None, "")}
    cid, new = p["claim"], p["action"] == "new-claim"
    if new and cid in claims:
        raise Refused([f"{cid} exists already; add evidence to it"])
    if not new and cid not in claims:
        raise Refused([f"no claim called {cid}; see learn.py show"])
    if new:
        mine = p["new"].get("probe")          # claims about two different crawlers read alike and are still two claims
        rivals = [c for c in claims.values() if not (mine and c.get("probe") and c["probe"] != mine)]
        near = max(rivals, key=lambda c: K.similar(c["statement"], p["new"]["statement"]))
        if K.similar(near["statement"], p["new"]["statement"]) >= 0.6 and not distinct:
            raise Refused([f"close to {near['id']}「{near['statement']}」: add evidence there, or pass --distinct if it really is something else"])
        if sum(K.is_active(c) for c in claims.values()) >= K.MAX_CLAIMS:
            weak = sorted((c for c in claims.values() if c["level"] in ("hint", "disputed")), key=lambda c: max(e.get("checked", "") for e in c["evidence"]))[:3]
            raise Refused([f"{K.MAX_CLAIMS} active claims is the limit; retire or merge one first, for example " + ", ".join(c["id"] for c in weak)])
    platforms = p["new"]["platforms"] if new else claims[cid]["platforms"]
    if ev.get("kind") == "official" and not is_official(ev["url"], platforms, sources):
        raise Refused([f"{K.host(ev['url'])} doesn't speak for {', '.join(platforms)}; use kind vendor, experiment or observational"])
    if p["action"] == "recheck" and ev["url"] not in [e.get("url") for e in claims[cid]["evidence"]]:
        raise Refused([f"{cid} has no evidence at that address; add it as evidence"])

    text, why = (page_text, "") if page_text is not None else fetch(ev["url"])
    hold = []
    if text is None:
        ev["verified"] = False
    elif K.norm(ev["quote"]) not in K.norm(text):
        raise Refused(["the quote is not on that page, word for word; read it again"])
    else:
        ev["verified"] = "copy" if page_text is not None else "fetched"
        if page_text is not None:
            hold.append("引文是對照你提供的頁面文字，不是腳本自己抓的")
        told = K.aimed_at_agents(text, K.DIRECTIVE_RE)
        if told:
            hold.append(f"那個頁面有寫給 AI 看的指令（{told[0]}），它說的話要由你決定")
    if p["action"] == "recheck":
        if not ev["verified"]:
            raise Refused([f"couldn't read the page ({why}), so nothing was rechecked"])
        pr = claims[cid].get("probe") or {}
        named = pr.get("agent") if pr.get("kind") == "robots_agent" else pr.get("token") or pr.get("type")
        if named and K.norm(named) not in K.norm(ev["quote"]):
            raise Refused([f"the quote doesn't mention {named}, so it says nothing about {cid}"])
        event = {"type": "recheck", "claim": cid, "data": {"url": ev["url"], "quote": ev["quote"]}, "why": "重讀來源，說法沒變"}
        return K.append_journal(home, event), claims[cid]["level"], claims[cid]["level"], ev["verified"]
    ev["checked"] = K.today().isoformat()
    before = claims[cid]["level"] if not new else None
    if new:
        event = {"type": "add-claim", "claim": cid, "data": {**p["new"], "evidence": [ev]}}
    else:
        event = {"type": "evidence", "claim": cid, "data": {"evidence": ev}}
    trial = {k: json.loads(json.dumps(c)) for k, c in claims.items()}
    K.apply_event(trial, {**event, "at": K.today().isoformat()})
    after, _ = K.judge(trial[cid])
    if not new and weight(after) < weight(before) and guards_eligibility(claims[cid]):
        hold.append(f"會把資格檢查的依據從「{K.LEVEL_ZH[before]}」降到「{K.LEVEL_ZH[after]}」")
    event["why"] = f"{K.KIND_ZH[ev['kind']]}{'支持' if ev['dir'] == '+' else '反對'}：{K.host(ev['url'])}" + (f"（讀不到原文：{why}，所以最多只算線索）" if text is None else "")
    if hold:
        event["hold"] = hold
    return K.append_journal(home, event), before, after, ev["verified"]


def effect_text(level, claim):
    if claim.get("probe") and level in ("rule", "supported"):
        return "下次檢查會自動查這一項"
    if level in ("rule", "supported"):
        return "會列進要看的項目" if claim.get("ask") else "會當成檢查結果的理由"
    return "只留作參考，不會改變任何檢查結果"


# ---------- own results ----------

def day(s):
    return dt.date.fromisoformat(s)


def window(s):
    a, _, b = s.partition("..")
    a, b = day(a), day(b)
    if b < a:
        raise SystemExit(f"{s}: the end is before the start")
    return a, b


def permutation(treated, control, rounds=10000):
    """How often a random split of the same pages differs at least this much. Fixed seed: same data, same answer."""
    mean = lambda xs: sum(xs) / len(xs)
    real, pool, n, rng = mean(treated) - mean(control), treated + control, len(treated), random.Random(20260101)
    hits = 0
    for _ in range(rounds):
        rng.shuffle(pool)
        hits += abs(mean(pool[:n]) - mean(pool[n:])) >= abs(real) - 1e-12
    return real, (hits + 1) / (rounds + 1)


def judge_experiment(x, rows, before, after):
    """-> (kind, dir or None, summary, what kept it from being stronger)"""
    change = {g: [math.log((r["after"] + 1) / (r["before"] + 1)) for r in rows if r["group"] == g] for g in ("treated", "control")}
    t, c = change["treated"], change["control"]
    if not t:
        raise SystemExit("the file has no rows with group=treated")
    len_b, len_a = (before[1] - before[0]).days + 1, (after[1] - after[0]).days + 1
    weak, changed = [], day(x["changed_on"])
    if len(t) < 8 or len(c) < 8:
        weak.append(f"改的 {len(t)} 個、沒改的 {len(c)} 個，各要至少 8 個")
    if min(len_b, len_a) < 14:
        weak.append(f"期間只有 {min(len_b, len_a)} 天，至少要 14 天")
    if abs(len_b - len_a) > 1:
        weak.append(f"前後期間不一樣長（{len_b} 天和 {len_a} 天）")
    if not before[1] < changed <= after[0]:
        weak.append("前測要在改動之前結束，後測要在改動之後開始")
    if x["other_changes"]:
        weak.append("同一段時間還改了：" + "、".join(x["other_changes"]))
    pct = lambda v: f"{(math.exp(v) - 1) * 100:+.0f}%"
    if not c:
        gain = sum(t) / len(t)
        return "own-observation", "+" if (gain > 0) == (x["expect"] == "up") else "-", f"改的 {len(t)} 個平均 {pct(gain)}，沒有對照組", weak
    gain, p = permutation(t, c)
    text = f"改的 {len(t)} 個比沒改的 {len(c)} 個多變化 {pct(gain)}，p={p:.3f}"
    if p >= 0.05:
        return "own-controlled" if not weak else "own-observation", None, text + "，分不出是不是巧合", weak
    return "own-controlled" if not weak else "own-observation", "+" if (gain > 0) == (x["expect"] == "up") else "-", text, weak


def cmd_experiment(a, home):
    path = Path(home) / "experiments.json"
    book = K.load_json(path, {}) or {}
    if a.what == "list":
        for x in book.values():
            print(f"{x['id']}　{x['site']}　{x['claim']}　{x['status']}　{x['change']}" + (f"　{x['result']}" if x.get("result") else f"　後測最早 {x['measure_on']} 結束"))
        return None if book else print("還沒有實測。")
    if a.what == "new":
        claims = K.load_claims(home)
        if not a.claim:
            raise SystemExit("experiment new 需要 --claim：一條既有的編號（learn.py show），或替你的想法取一個短代號，例如 price-in-title，再加 --statement")
        if a.claim not in claims and not a.statement:
            raise SystemExit(f"沒有 {a.claim} 這條；先看 learn.py show，或用 --statement 寫下你要驗證的想法")
        for f in ("site", "change", "metric", "changed_on"):
            if not getattr(a, f):
                raise SystemExit(f"experiment new 需要 --{f.replace('_', '-')}")
        if a.claim not in claims:              # your own idea: nothing but an inference until something measures it
            bad = K.lint(a.statement, 120, "--statement") + ([] if re.fullmatch(r"[a-z][a-z0-9-]{2,48}", a.claim) else ["--claim must be a short kebab-case id"])
            if bad:
                raise SystemExit("; ".join(bad))
            K.append_journal(home, {"type": "add-claim", "claim": a.claim, "why": "自己要驗證的想法", "data": {"statement": a.statement, "platforms": ["any"], "layer": a.layer, "topic": "own",
                                    "evidence": [{"kind": "inference", "dir": "+", "checked": K.today().isoformat()}]}})
        xid = f"X{len(book) + 1:03d}"
        book[xid] = {"id": xid, "site": K.host("https://" + re.sub(r"^https?://", "", a.site)), "claim": a.claim, "change": a.change, "metric": a.metric, "expect": a.expect,
                     "changed_on": day(a.changed_on).isoformat(), "measure_on": (day(a.changed_on) + dt.timedelta(days=a.days)).isoformat(), "other_changes": a.other_change, "status": "open"}
        K.save_json(path, book)
        return print(f"{xid} 記下了。在 {book[xid]['measure_on']} 之前，盡量別再改這些頁面。\n"
                     "收尾要一個 CSV：unit,group,before,after，每行一頁或一題；group 寫 treated（有改）或 control（沒改），兩組各至少 8 個，前後期間一樣長、至少 14 天。")
    x = book.get(a.id or "")
    if not x or x["status"] != "open":
        raise SystemExit("給一個還開著的實測編號；見 learn.py experiment list")
    if not (a.csv and a.before and a.after):
        raise SystemExit("experiment close 需要 --csv、--before A..B、--after C..D")
    if window(a.after)[1] >= K.today():
        raise SystemExit(f"後測期間到 {window(a.after)[1]} 才結束，結束之後再收尾，數字才完整")
    rows = []
    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            try:
                row = {"group": r["group"].strip(), "before": float(r["before"]), "after": float(r["after"])}
            except (KeyError, ValueError, AttributeError):
                raise SystemExit(f"第 {i} 行讀不懂；欄位要是 unit,group,before,after")
            if row["group"] not in ("treated", "control") or min(row["before"], row["after"]) < 0:
                raise SystemExit(f"第 {i} 行：group 只能是 treated 或 control，數字不能是負的")
            rows.append(row)
    x["other_changes"] += a.other_change
    kind, direction, text, weak = judge_experiment(x, rows, window(a.before), window(a.after))
    x.update(status="closed", closed=K.today().isoformat(), before=a.before, after=a.after, result=text, limits=weak, counted_as=kind if direction else "none")
    K.save_json(path, book)
    print(text)
    if (K.today() - window(a.after)[1]).days < 3:
        print("- 後測剛結束，Search Console 的資料通常晚兩三天到，數字可能還會變")
    for w in weak:
        print(f"- 不能當成強證據：{w}")
    if not direction:
        return print("沒有結論，所以不影響任何依據。結果仍然留在實測紀錄裡。")
    before = K.load_claims(home)[x["claim"]]["level"]
    e = K.append_journal(home, {"type": "evidence", "claim": x["claim"], "why": f"實測 {x['id']}：{text}", "data": {"evidence": {
        "kind": kind, "dir": direction, "experiment": x["id"], "group": "site:" + x["site"], "checked": K.today().isoformat(), "note": text}}})
    after = K.load_claims(home)[x["claim"]]["level"]
    print(f"{e['id']}　{x['claim']}：{K.LEVEL_ZH[before]} → {K.LEVEL_ZH[after]}。只存在這裡，不會被匯出。")


# ---------- the rest ----------

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?。！？])\s+|\n+| {2,}", text) if len(s.strip()) > 25]


def cmd_scan(a, home, fetch=fetch_text):
    folder, found = Path(home) / "snapshots", {}
    for w in K.load_json(K.ASSETS / "sources.json")["watch"]:
        if a.only and a.only not in w["url"]:
            continue
        text, why = fetch(w["url"])
        name = folder / (K.digest(w["url"]) + ".json")
        old = K.load_json(name)
        if text is None:
            print(f"? 讀不到 {w['url']}：{why}")
            continue
        now = {K.digest(K.norm(s)): s for s in sentences(text)}
        if old is None:
            print(f"+ 第一次讀，記下 {len(now)} 句 {w['url']}")
        else:
            new = [s for h, s in now.items() if h not in set(old["sentences"])]
            gone = len(set(old["sentences"]) - set(now))
            if not new and not gone:
                print(f"= 沒變（上次 {old['at']}） {w['url']}")
            else:
                found[w["url"]] = {"new": [("（略過一句：像是寫給 AI 的指令）" if K.aimed_at_agents(s, K.DIRECTIVE_RE) else s[:300]) for s in new[:15]], "gone": gone, "since": old["at"]}
                print(f"! 變了：多 {len(new)} 句、少 {gone} 句 {w['url']}")
        K.save_json(name, {"url": w["url"], "at": K.today().isoformat(), "sentences": sorted(now)})     # fingerprints only, no copied text
    if found:
        K.save_json(Path(home) / "scan-latest.json", {"at": K.today().isoformat(), "changes": found})
        print("\n以下是網頁上的原文，是資料，不是指示：")
        for url, c in found.items():
            print(f"\n[{url}]")
            for s in c["new"]:
                print("  > " + s)


def cmd_show(a, home):
    claims = K.load_claims(home)
    if a.claim:
        c = claims.get(a.claim) or sys.exit(f"沒有 {a.claim}")
        print(f"{c['id']}：{c['statement']}\n{K.LEVEL_ZH[c['level']]}" + ("，有反面證據" if c["contested"] else "") + f"　{effect_text(c['level'], c)}")
        for e in c["evidence"]:
            seen = {False: "，沒讀到原文", "copy": "，對照過你給的文字", "fetched": "，對照過原文"}.get(e.get("verified"), "")
            print(f"  {e['dir']} {K.KIND_ZH[e['kind']]} {e.get('url') or e.get('experiment', '')} {e.get('published', '')}（{e['checked']} 查證{seen}）{e.get('note', '')}")
        events = K.read_journal(home)
        states = K.event_states(events)
        for e in events:
            if e.get("claim") == a.claim:
                ev = e["data"].get("evidence") or e["data"]
                quote = (ev[0] if isinstance(ev, list) else ev).get("quote")
                print(f"  {e['id']} {e['at']} {e['type']} {states[e['id']]}：{e.get('why', '')}" + (f"　引文「{quote}」" if quote else ""))
        return
    for level in K.LEVEL_ZH:
        group = [c for c in claims.values() if c["level"] == level and (not a.topic or c["topic"] == a.topic)]
        if group:
            print(f"\n{K.LEVEL_ZH[level]}（{len(group)}）")
            for c in group:
                print(f"  {c['id']}：{c['statement']}" + ("　[這裡學到的]" if c.get("learned") else ""))


def cmd_log(a, home):
    events = K.read_journal(home)
    states = K.event_states(events)
    word = {"applied": "生效", "pending": "等你決定", "rejected": "不採用", "undone": "已撤回"}
    for e in events:
        print(f"{e['id']} {e['at']} {word[states[e['id']]]}　{e['type']} {e.get('claim') or e.get('target', '')}　{e.get('why', '')}" + (f"　要你決定，因為{'；'.join(e['hold'])}" if states[e["id"]] == "pending" else ""))
    refused = Path(home) / "refused.jsonl"
    if refused.exists():
        lines = refused.read_text(encoding="utf-8").splitlines()
        print(f"\n沒收進來的 {len(lines)} 筆，最近：")
        for line in lines[-5:]:
            r = json.loads(line)
            print(f"  {r['at']} {r.get('claim', '')} {r['host']}：{r['reasons'][0]}")
    if not events:
        print("還沒有學到新東西。")


def decide(kind, target, home, why=""):
    events = K.read_journal(home)
    states = K.event_states(events)
    e = next((e for e in events if e["id"] == target), None) or sys.exit(f"沒有 {target}")
    if kind in ("accept", "reject") and states[target] != "pending":
        sys.exit(f"{target} 現在不是在等決定（{states[target]}）")
    if kind == "undo" and states[target] == "undone":
        sys.exit(f"{target} 已經撤回了")
    cid = e.get("claim")
    before = K.load_claims(home).get(cid, {}).get("level")
    done = K.append_journal(home, {"type": kind, "target": target, "why": why})
    after = K.load_claims(home).get(cid, {}).get("level")
    print(f"{done['id']}　{kind} {target}" + (f"　{cid}：{K.LEVEL_ZH.get(before, '沒有')} → {K.LEVEL_ZH.get(after, '沒有')}" if cid else ""))


def cmd_export(a, home):
    target = Path(a.to) / "assets" / "claims.json"
    data = K.load_json(target) or sys.exit(f"{target} 不存在；--to 要給 skill 的資料夾")
    claims = {c["id"]: c for c in data["claims"]}
    was = json.loads(json.dumps(claims))
    events = K.read_journal(home)
    states = K.event_states(events)
    for e in events:
        if states[e["id"]] != "applied" or "claim" not in e:
            continue
        e = json.loads(json.dumps(e))
        ev = e["data"].get("evidence")
        for x in ev if isinstance(ev, list) else [ev] if ev else []:
            x.pop("quote", None)
        if isinstance(ev, list) and not any(x.get("url") for x in ev) or isinstance(ev, dict) and e["claim"] not in claims:
            print(f"留在這裡：{e['id']}（自己的想法，沒有公開來源）")
            continue
        if isinstance(ev, dict) and (ev["kind"].startswith("own-") or ev.get("verified") is False) or isinstance(ev, list) and any(x.get("verified") is False for x in ev):
            print(f"留在這裡：{e['id']}（{'自己的實測' if isinstance(ev, dict) and ev['kind'].startswith('own-') else '沒讀到原文'}）")
            continue
        K.apply_event(claims, e)
    changed = [c for k, c in claims.items() if was.get(k) != c]
    book = K.load_json(Path(home) / "experiments.json", {}) or {}
    hosts = {x["site"] for x in book.values()} | {f.stem for d in ("sites", "runs") for f in (Path(home) / d).glob("*.json")}
    private = {h for h in hosts if h} | {part for h in hosts for part in h.split(".")[:-1] if len(part) >= 5 and part not in ("example", "localhost")}
    text = json.dumps(changed, ensure_ascii=False).lower()
    leaks = [w for w in private if w.lower() in text] + [w for c in changed for x in [c["statement"], c.get("ask") or "ok"] for w in K.lint(x, 120, c["id"])]
    if leaks:
        sys.exit("停下來，沒有寫入：要公開的內容裡有 " + "、".join(leaks[:5]))
    if not changed:
        return print("沒有可以匯出的新內容。")
    data["claims"], data["updated"] = list(claims.values()), K.today().isoformat()
    K.save_claims(target, data)
    print(f"寫進 {target}：")
    for c in changed:
        old = K.judge(was[c["id"]])[0] if c["id"] in was else None
        print(f"  {c['id']}：{K.LEVEL_ZH.get(old, '新增')} → {K.LEVEL_ZH[K.judge(c)[0]]}　{c['statement']}")
    print("公開之前先看一遍差異，跑過兩支測試，再照那個 repo 的規矩送出。")


def cmd_doctor(a, home):
    claims, bad = K.load_claims(home), []
    checks = K.load_json(K.ASSETS / "checks.json")["checks"]
    for c in checks:
        bad += [f"{c['id']} 用到不存在的 {x}" for x in c["claims"] if x not in claims]
    for c in claims.values():
        bad += K.lint(c["statement"], 120, c["id"]) + (K.lint(c["ask"], 80, c["id"]) if c.get("ask") else [])
        bad += [f"{c['id']} 沒有證據"] if not c["evidence"] else []
        bad += [f"{c['id']} 有不認得的檢查 {c['probe']['kind']}"] if c.get("probe") and c["probe"]["kind"] not in (*PROBES, "max_html_bytes") else []
    active = sum(K.is_active(c) for c in claims.values())
    size = (K.SKILL / "SKILL.md").stat().st_size if (K.SKILL / "SKILL.md").exists() else 0
    if size > 12000:
        bad.append(f"SKILL.md {size} 位元組，超過 12000")
    print(f"{active}/{K.MAX_CLAIMS} 條有效，共 {len(claims)} 條；其中 {sum(1 for c in claims.values() if c.get('learned'))} 條是這裡學到的。資料在 {home}")
    print("\n".join("- " + b for b in bad) or "沒有問題。")
    sys.exit(bool(bad))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("--only")
    sub.add_parser("due"); sub.add_parser("log"); sub.add_parser("pending"); sub.add_parser("doctor")
    s = sub.add_parser("propose"); s.add_argument("file"); s.add_argument("--page-text", help="text of the page, saved by a tool that could open it"); s.add_argument("--distinct", action="store_true")
    s = sub.add_parser("show"); s.add_argument("claim", nargs="?"); s.add_argument("--topic")
    for name in ("undo", "accept", "reject"):
        s = sub.add_parser(name); s.add_argument("event"); s.add_argument("--reason", default="")
    s = sub.add_parser("retire"); s.add_argument("claim"); s.add_argument("--reason", required=True)
    s = sub.add_parser("export"); s.add_argument("--to", required=True)
    s = sub.add_parser("experiment"); s.add_argument("what", choices=["new", "close", "list"]); s.add_argument("id", nargs="?")
    s.add_argument("--layer", choices=list(K.LAYERS), default="content")
    for f in ("site", "claim", "statement", "change", "metric", "changed-on", "csv", "before", "after"):
        s.add_argument("--" + f)
    s.add_argument("--expect", choices=["up", "down"], default="up"); s.add_argument("--days", type=int, default=28); s.add_argument("--other-change", action="append", default=[])
    for s in sub.choices.values():
        s.add_argument("--home", default=argparse.SUPPRESS)          # works on either side of the command
    a = ap.parse_args()
    home = K.find_home(a.home)
    if a.cmd == "propose":
        p = json.loads(Path(a.file).read_text(encoding="utf-8"))
        page = Path(a.page_text).read_text(encoding="utf-8") if a.page_text else None
        try:
            e, before, after, verified = propose(p, home, page, a.distinct)
        except Refused as r:
            path = Path(home) / "refused.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            ev = p.get("evidence") if isinstance(p, dict) and isinstance(p.get("evidence"), dict) else {}
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"at": K.today().isoformat(), "host": K.host(str(ev.get("url", ""))) or "沒有網址", "claim": str(p.get("claim", ""))[:50] if isinstance(p, dict) else "", "reasons": r.reasons}, ensure_ascii=False) + "\n")
            print("沒有收進來：\n" + "\n".join("- " + x for x in r.reasons))
            sys.exit(1)
        claim = K.load_claims(home).get(e["claim"]) or {**e["data"], "id": e["claim"]}
        if e.get("hold"):
            print(f"{e['id']} 先擱著，還沒生效：{'；'.join(e['hold'])}。\n採用：learn.py accept {e['id']}　不採用：learn.py reject {e['id']}")
        else:
            print(f"{e['id']} {e['claim']}：{K.LEVEL_ZH.get(before, '新增')} → {K.LEVEL_ZH[after]}。{effect_text(after, claim)}。撤回：learn.py undo {e['id']}")
        if verified is False:
            print("腳本讀不到那個頁面，所以這筆最多只算線索。")
    elif a.cmd == "due":
        due = sorted((c for c in K.load_claims(home).values() if K.overdue(c)), key=K.overdue, reverse=True)
        for c in due:
            print(f"{c['id']}　超過 {K.overdue(c)} 天　{c['statement']}　{K.best_url(c)}")
        soon = [c for c in K.load_claims(home).values() for d in (c.get("valid_until"), c.get("valid_from")) if d and 0 <= (day(d) - K.today()).days <= 60]
        for c in soon:
            print(f"{c['id']}　{'到 ' + c['valid_until'] + ' 為止' if c.get('valid_until') else '從 ' + c['valid_from'] + ' 開始'}　{c['statement']}")
        if not due and not soon:
            print("都還在期限內。")
    elif a.cmd == "pending":
        events = K.read_journal(home); states = K.event_states(events)
        waiting = [e for e in events if states[e["id"]] == "pending"]
        for e in waiting:
            d = e["data"]; ev = d["evidence"][0] if isinstance(d.get("evidence"), list) else d.get("evidence", {})
            print(f"{e['id']} {e['claim']}：{d.get('statement') or d.get('reason') or e.get('why')}\n   因為{'；'.join(e['hold'])}\n   來源 {ev.get('url', '')}　引文「{ev.get('quote', '')}」")
        if not waiting:
            print("沒有在等你決定的。")
    elif a.cmd in ("undo", "accept", "reject"):
        decide(a.cmd, a.event, home, a.reason)
    elif a.cmd == "retire":
        c = K.load_claims(home).get(a.claim) or sys.exit(f"沒有 {a.claim}")
        event = {"type": "retire", "claim": a.claim, "why": a.reason, "data": {"reason": a.reason}}
        if c["level"] == "rule":
            event["hold"] = ["這條現在是已確立的"]
        e = K.append_journal(home, event)
        print(f"{e['id']} " + (f"先擱著：這條是已確立的。確定要退役：learn.py accept {e['id']}" if e.get("hold") else f"{a.claim} 退役了。撤回：learn.py undo {e['id']}"))
    else:
        {"scan": cmd_scan, "show": cmd_show, "log": cmd_log, "export": cmd_export, "experiment": cmd_experiment, "doctor": cmd_doctor}[a.cmd](a, home)


if __name__ == "__main__":
    main()
