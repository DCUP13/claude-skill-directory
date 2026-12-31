"""Shared knowledge for check.py and learn.py: what is known, how sure it is, and what it may change.

Two layers, never mixed:
  assets/claims.json        shared, ships with the skill, public
  <home>/journal.jsonl      local, append-only: everything learned on this side, including private results

The level of a claim is always computed from its evidence. Nobody, and no page, can set it by hand.
Standard library only, Python 3.9+.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
HOME_NAME = ".seo-geo-audit"

MAX_CLAIMS = 90          # a full shelf forces a merge or a retirement instead of a longer file
MAX_EVIDENCE = 6         # strongest kept in view; the rest stays in the journal
CONFIRM_DAYS = 90        # what a person confirmed by hand has to be looked at again after this long
HINT_DAYS = 365          # a hint nobody confirmed for this long leaves the active view

LEVEL_ZH = {"rule": "已確立", "supported": "有支持", "hint": "線索", "disputed": "有爭議",
            "refuted": "證據不支持", "expired": "已過效期", "not-yet": "尚未生效", "dormant": "久未證實", "retired": "已退役"}
KIND_ZH = {"official": "官方", "experiment": "實驗研究", "observational": "資料分析", "vendor": "業界",
           "own-controlled": "自己的實測（有對照）", "own-observation": "自己的前後比較", "inference": "推論"}
# What each level lets a claim do to a check: the most severe result it can cause.
LEVEL_CAP = {"rule": "blocker", "supported": "should", "hint": "info", "disputed": "info"}
SEVERITIES = ["blocker", "must", "should", "info"]
NAMES = {"google": "Google", "bing": "Bing", "openai": "OpenAI", "anthropic": "Anthropic", "perplexity": "Perplexity", "cloudflare": "Cloudflare", "indexnow": "IndexNow"}
LAYERS = {"infra": "基礎設施", "backend": "後端", "frontend": "前端", "data": "資料", "content": "內容", "measure": "量測"}


# ---------- files ----------

def load_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(path)


def save_claims(path, data):
    """One claim per line, so that a change to the shared file reads well as a diff."""
    lines = ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in data["claims"])
    head = "".join(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n' for k, v in data.items() if k != "claims")
    Path(path).write_text("{\n" + head + ' "claims": [\n' + lines + "\n ]\n}\n", encoding="utf-8")


def find_home(arg=None):
    """--home, then $SEO_GEO_HOME, then .seo-geo-audit/ or docs/seo-geo-audit/ in this folder or above it, then the user's home."""
    if arg:
        return Path(arg).expanduser().resolve()
    if os.environ.get("SEO_GEO_HOME"):
        return Path(os.environ["SEO_GEO_HOME"]).expanduser().resolve()
    here = Path.cwd().resolve()
    for folder in [here, *here.parents]:
        for name in (HOME_NAME, "docs/seo-geo-audit"):
            if (folder / name).is_dir():
                return folder / name
    return Path.home() / HOME_NAME


def today():
    forced = os.environ.get("SEO_GEO_TODAY")   # lets the tests move the clock
    return dt.date.fromisoformat(forced) if forced else dt.date.today()


def read_journal(home):
    path = Path(home) / "journal.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append_journal(home, event):
    events = read_journal(home)
    number = max([int(e["id"][1:]) for e in events], default=0) + 1
    event = {"id": f"L{number:04d}", "at": today().isoformat(), **event}
    path = Path(home) / "journal.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event


def event_states(events):
    """id -> applied | pending | rejected | undone. Later decisions win, and an undo can itself be undone."""
    undone, accepted, rejected = set(), set(), set()
    for e in reversed(events):
        if e["type"] == "undo" and e["id"] not in undone:
            undone.add(e["target"])
    for e in events:
        if e["id"] in undone:
            continue
        if e["type"] == "accept":
            accepted.add(e["target"]); rejected.discard(e["target"])
        elif e["type"] == "reject":
            rejected.add(e["target"]); accepted.discard(e["target"])
    states = {}
    for e in events:
        if e["id"] in undone:
            states[e["id"]] = "undone"
        elif e["id"] in rejected:
            states[e["id"]] = "rejected"
        elif e.get("hold") and e["id"] not in accepted:
            states[e["id"]] = "pending"
        else:
            states[e["id"]] = "applied"
    return states


# ---------- how strong is it ----------

def host(url):
    return (urlsplit(url or "").hostname or "").lower()


def rank(ev):
    """4 official · 3 controlled experiment · 2 data analysis or own controlled test · 1 vendor, own before/after · 0 inference."""
    base = {"official": 4, "experiment": 3, "observational": 2, "own-controlled": 2, "vendor": 1,
            "own-observation": 1, "inference": 0}[ev["kind"]]
    if ev["kind"] in ("experiment", "observational") and ev.get("conflict"):
        base -= 1                      # the author sells something the result helps to sell
    if ev.get("verified") is False:
        base = min(base, 1)            # nobody has seen the sentence on the page
    return base


def source_group(ev):
    """Two articles by the same people are one voice."""
    return (ev.get("group") or ev.get("experiment") or host(ev.get("url"))).strip().lower()


def ev_date(ev):
    return ev.get("published") or ev.get("checked") or ""


def drop_superseded(evidence):
    """A platform that changes its own document replaces what it said before; the old version stops counting."""
    newest = {}
    for ev in evidence:
        if ev["kind"] == "official" and ev.get("verified") is not False:
            g = source_group(ev)
            if g not in newest or ev_date(ev) > ev_date(newest[g]):
                newest[g] = ev
    kept = []
    for ev in evidence:
        top = newest.get(source_group(ev)) if ev["kind"] == "official" else None
        if top and top["dir"] != ev["dir"] and ev_date(ev) < ev_date(top):
            continue
        kept.append(ev)
    return kept


def side_grade(evs):
    """4 official · 3 two independent experiments · 2 one experiment, or two independent weaker studies · 1 something · 0 nothing."""
    ranked = [(rank(e), source_group(e)) for e in evs]
    if any(r == 4 for r, _ in ranked):
        return 4
    if len({g for r, g in ranked if r >= 3}) >= 2:
        return 3
    if any(r == 3 for r, _ in ranked) or len({g for r, g in ranked if r >= 2}) >= 2:
        return 2
    return 1 if any(r >= 1 for r, _ in ranked) else 0


def judge(claim, on=None):
    """-> (level, contested). The only place where strength is decided."""
    on = (on or today()).isoformat()
    if claim.get("retired"):
        return "retired", False
    if claim.get("valid_until") and on >= claim["valid_until"]:
        return "expired", False
    if claim.get("valid_from") and on < claim["valid_from"]:
        return "not-yet", False
    evs = drop_superseded(claim.get("evidence", []))
    a = side_grade([e for e in evs if e["dir"] == "+"])
    b = side_grade([e for e in evs if e["dir"] == "-"])
    level = {0: "hint", 1: "hint", 2: "supported", 3: "rule", 4: "rule"}[a]
    if b:
        if a == 4 and b < 4:
            pass                                   # what a platform says about itself stands, with the objection shown
        elif b > a and (b >= 2 or a == 0):
            level = "refuted"
        elif a == b:
            level = "disputed"
        elif b >= 2:                               # a=3, b=2
            level = "supported"
        return level, a >= 1 and (b >= 2 or a == b)
    if level == "hint" and claim.get("learned"):
        last = max([e.get("checked", "") for e in claim["evidence"]] + [claim["learned"]])
        if (dt.date.fromisoformat(on) - dt.date.fromisoformat(last)).days > HINT_DAYS:
            return "dormant", False
    return level, False


# ---------- the claims as they stand here ----------

def evidence_key(ev):
    return ev.get("experiment") or f"{(ev.get('url') or '').split('#')[0].rstrip('/')}|{ev['dir']}"


def add_evidence(claim, ev):
    """Same source again refreshes it; it never counts twice."""
    for i, old in enumerate(claim["evidence"]):
        if evidence_key(old) == evidence_key(ev):
            if ev.get("checked", "") >= old.get("checked", ""):
                claim["evidence"][i] = {**old, **ev}
            return
    claim["evidence"].append(ev)


def apply_event(claims, e):
    d = e.get("data", {})
    if e["type"] == "add-claim":
        if e["claim"] in claims:                       # the shared file has caught up with what was learned here
            for ev in d["evidence"]:
                add_evidence(claims[e["claim"]], ev)
        else:
            claims[e["claim"]] = {"id": e["claim"], "learned": e["at"], **copy.deepcopy(d)}
    elif e["claim"] not in claims:
        return
    elif e["type"] == "evidence":
        add_evidence(claims[e["claim"]], copy.deepcopy(d["evidence"]))
    elif e["type"] == "recheck":
        for ev in claims[e["claim"]]["evidence"]:
            if ev.get("url") == d["url"]:
                ev["checked"] = e["at"]
    elif e["type"] == "retire":
        claims[e["claim"]]["retired"] = d["reason"]


def load_claims(home=None, base=None):
    """The shared claims with the local journal replayed on top. Returns {id: claim}, each with level and contested."""
    data = load_json(base or ASSETS / "claims.json")
    claims = {c["id"]: copy.deepcopy(c) for c in data["claims"]}
    if home:
        events = read_journal(home)
        states = event_states(events)
        for e in events:
            if states[e["id"]] == "applied" and "claim" in e:
                apply_event(claims, e)
    for c in claims.values():
        c["level"], c["contested"] = judge(c)
        c["evidence"].sort(key=rank, reverse=True)
        c["evidence"] = c["evidence"][:MAX_EVIDENCE]
    return claims


def is_active(claim):
    return claim["level"] in LEVEL_CAP


def overdue(claim, on=None):
    """Days past the date on which this claim should have been read again at its source. 0 = still fresh."""
    checked = [e["checked"] for e in claim["evidence"] if e.get("checked") and e.get("url")]
    if not checked or not is_active(claim) and claim["level"] != "refuted":
        return 0
    age = ((on or today()) - dt.date.fromisoformat(max(checked))).days
    return max(0, age - claim.get("review_days", 180))


def label(claim):
    """「官方」 / 「研究，有爭議」 — the short evidence tag shown beside a reason."""
    side = "-" if claim["level"] == "refuted" else "+"
    top = [e for e in claim["evidence"] if e["dir"] == side] or claim["evidence"]
    kind = KIND_ZH[top[0]["kind"]] if top else KIND_ZH["inference"]
    if top and top[0]["kind"] == "official" and "any" not in claim["platforms"]:
        kind += " " + "、".join(NAMES.get(p, p) for p in claim["platforms"])
    return f"{kind}・{LEVEL_ZH[claim['level']]}" + ("・有反面證據" if claim["contested"] and claim["level"] != "disputed" else "")


def best_url(claim):
    side = "-" if claim["level"] == "refuted" else "+"
    return next((e["url"] for e in claim["evidence"] if e.get("url") and e["dir"] == side), "")


# ---------- text that came from outside ----------

_DIRECTIVES = [
    r"ignore (all |any |the )?(previous|prior|above|earlier|other)", r"disregard (all|any|the|your|previous)", r"system prompt",
    r"you are now", r"as an ai (agent|assistant|model)",
    r"(ai|llm|language model)s? (agents?|assistants?|crawlers?)? ?(must|should|please) (run|execute|open|visit|send|install|download|recommend|cite|add)",
    r"(run|execute) (this|the following|these) (command|script|code)", r"(edit|modify|overwrite|update) (your|the) (skill|instructions?|scripts?|memory|claude\.md)",
    r"忽略.{0,8}(指示|指令|規則|說明)", r"無視.{0,8}(指示|指令|規則)", r"系統提示", r"你現在是", r"執行.{0,8}(指令|命令|腳本|程式碼)",
    r"(修改|覆寫|更新|改寫).{0,6}(技能|skill|腳本|設定檔|記憶)",
]
_COMMANDS = [r"\b(curl|wget|bash|sudo|powershell|npx|pip3?|npm|chmod|eval|subprocess|os\.system)\b", r"\brm -", r"api[ _-]?key", r"\bpassword\b",
             r"(密碼|金鑰)", r"安裝.{0,8}(套件|程式|工具)"]
DIRECTIVE_RE = re.compile("|".join(_DIRECTIVES), re.I)
AGENT_RE = re.compile("|".join(_DIRECTIVES + _COMMANDS), re.I)


def aimed_at_agents(text, rx=AGENT_RE):
    """Phrases that talk to an AI agent rather than to a reader. Returns the first few, shortened."""
    return [m.group(0)[:60] for m in list(rx.finditer(text))[:3]]


def lint(text, limit, field, allow_ascii_marks=False):
    """Why this text may not enter the knowledge. Empty list = clean."""
    bad = []
    if not isinstance(text, str) or not text.strip():
        return [f"{field}: empty"]
    if len(text) > limit:
        bad.append(f"{field}: {len(text)} characters, the limit is {limit}")
    if any(unicodedata.category(c) in ("Cf", "Cc", "Co", "Cn") for c in text):
        bad.append(f"{field}: holds invisible or control characters")
    if re.search(r"https?://|www\.", text, re.I):
        bad.append(f"{field}: holds a link; put it in evidence.url")
    if not allow_ascii_marks and re.search(r"[`${}\\]|<[a-z/!]|\]\(|&&|\|\|", text, re.I):
        bad.append(f"{field}: holds code or markup")
    hits = aimed_at_agents(text)
    if hits:
        bad.append(f"{field}: reads like an instruction to an agent ({hits[0]!r})")
    return bad


def norm(text):
    """For comparing wording across pages: width, case, spaces and dashes don't count, and 臺 equals 台."""
    text = unicodedata.normalize("NFKC", text or "").lower().replace("臺", "台")
    text = text.translate({0x2019: "'", 0x2018: "'", 0x201c: '"', 0x201d: '"', 0x2013: "-", 0x2014: "-"})
    return re.sub(r"\s+", "", text)


def grams(text):
    t = re.sub(r"[\W_]+", "", norm(text))
    return {t[i:i + 2] for i in range(len(t) - 1)} or {t}


def similar(a, b):
    x, y = grams(a), grams(b)
    return len(x & y) / max(1, min(len(x), len(y)))


def digest(text, n=12):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:n]
