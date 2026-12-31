#!/usr/bin/env python3
"""Check pages for what search engines and AI answers need, and say what to fix first.

  check.py https://example.com/ https://example.com/s/123 [--fact "words that must be in the HTML"]
  check.py http://localhost:3000/ --as https://example.com      a local production build standing in for the site
  check.py --dir out --as https://example.com / /s/123          a folder of built HTML
  check.py --capture DIR https://example.com/                   responses another tool saved (see references/judgment.md)

Reads only; one request at a time. Exit code: 2 = something blocks eligibility, 1 = something must be fixed, 0 = neither.
"""
import argparse
import datetime as dt
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit, urlunsplit

import knowledge as K

UA = "Mozilla/5.0 (compatible; seo-geo-audit/1.0)"
MAX_BODY = 12_000_000
REFUSED = {401, 403, 407, 429, 503}     # the site turned this tool away; that says nothing about real crawlers


# ---------- getting responses ----------

class Resp:
    def __init__(self, url, status=0, headers=None, body=b"", chain=None, error=""):
        self.url, self.status, self.body, self.chain, self.error = url, status, body, chain or [], error
        self.headers = {k.lower(): v for k, v in (headers or {}).items()}

    @property
    def text(self):
        m = re.search(r"charset=([\w-]+)", self.headers.get("content-type", ""), re.I) or \
            re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", self.body[:2048], re.I)
        enc = m.group(1) if m else "utf-8"
        try:
            return self.body.decode(enc.decode() if isinstance(enc, bytes) else enc, "replace")
        except LookupError:
            return self.body.decode("utf-8", "replace")

    @property
    def is_html(self):
        return "html" in self.headers.get("content-type", "") or self.body.lstrip()[:15].lower().startswith((b"<!doctype html", b"<html"))


def clean_url(url):
    """One spelling per address: encoded path, lower-case host, no fragment, "/" for the bare host."""
    p = urlsplit(url)
    path = quote(unquote(p.path), safe="/:@!$&'()*+,;=~-._") or "/"
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), path, p.query, ""))


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


class Live:
    kind = "live"

    def __init__(self, delay, real=None, public=None):
        self.delay, self.real, self.public, self.count, self.last = delay, real, public, 0, 0.0
        self.opener = urllib.request.build_opener(_NoRedirect)
        self.cache = {}

    def _actual(self, url):
        return self.real + url[len(self.public):] if self.real and url.startswith(self.public) else url

    def _once(self, url, headers):
        time.sleep(max(0, self.last + self.delay - time.monotonic()))
        self.count += 1
        req = urllib.request.Request(self._actual(url), headers={
            "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Encoding": "gzip, deflate", **headers})
        try:
            with self.opener.open(req, timeout=25) as r:
                status, hdrs, body = r.status, r.headers, r.read(MAX_BODY)
        except urllib.error.HTTPError as e:
            status, hdrs, body = e.code, e.headers, e.read(MAX_BODY)
        finally:
            self.last = time.monotonic()
        merged = {}
        for k, v in hdrs.items():
            merged[k.lower()] = f"{merged[k.lower()]}, {v}" if k.lower() in merged else v
        enc = merged.get("content-encoding", "")
        if enc == "gzip":
            body = gzip.decompress(body)
        elif enc == "deflate":
            body = zlib.decompress(body)
        return status, merged, body

    def get(self, url, headers=None):
        url = clean_url(url)
        if not headers and url in self.cache:
            return self.cache[url]
        chain, at = [], url
        try:
            for _ in range(8):
                status, hdrs, body = self._once(at, headers or {})
                if status in (301, 302, 303, 307, 308) and hdrs.get("location"):
                    nxt = urljoin(at, hdrs["location"])
                    if self.real and nxt.startswith(self.real):
                        nxt = self.public + nxt[len(self.real):]
                    chain.append((status, at, clean_url(nxt)))
                    at = clean_url(nxt)
                    continue
                resp = Resp(at, status, hdrs, body, chain)
                break
            else:
                resp = Resp(at, 0, {}, b"", chain, "轉址超過 8 次")
        except Exception as e:
            resp = Resp(at, 0, {}, b"", chain, f"連不上：{getattr(e, 'reason', e)}")
        if not headers:
            self.cache[url] = resp
        return resp


class Capture:
    """Responses saved by another tool: *.json with {"url", "status", "headers", "text"}."""
    kind = "capture"
    count = 0

    def __init__(self, folder):
        self.pages = {}
        for f in sorted(Path(folder).glob("*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            chain = [tuple(c) for c in d.get("chain", [])]
            self.pages[clean_url(d["url"])] = Resp(clean_url(d.get("final_url") or d["url"]), d["status"], d.get("headers"), d.get("text", "").encode("utf-8"), chain)

    def get(self, url, headers=None):
        return self.pages.get(clean_url(url)) or Resp(clean_url(url), error="沒有這個網址的存檔")


class Folder:
    """A folder of built files. There is no server, so status codes, headers and redirects stay unknown."""
    kind = "folder"
    count = 0

    def __init__(self, root, public):
        self.root, self.public = Path(root).resolve(), public

    def get(self, url, headers=None):
        rel = unquote(urlsplit(clean_url(url)).path).strip("/")
        for name in ([rel] if rel else []) + [f"{rel}/index.html".strip("/"), f"{rel}.html"]:
            f = (self.root / name).resolve()
            if f.is_file() and self.root in f.parents:
                kind = "text/html; charset=utf-8" if f.suffix in (".html", "") else "text/plain; charset=utf-8"
                return Resp(clean_url(url), 200, {"content-type": kind}, f.read_bytes())
        return Resp(clean_url(url), error="資料夾裡沒有這個檔案")


# ---------- reading a page ----------

HEAD_TAGS = {"html", "head", "title", "meta", "link", "script", "style", "base", "noscript", "template"}
FRAME_TAGS = {"nav", "header", "footer"}
MUTE_TAGS = {"script", "style", "template"}


class Doc(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.in_head, self.metas, self.canon, self.title, self.h1, self.links = True, [], [], None, [], []
        self.ld, self.text, self.main, self.controls, self.labels, self.fake_buttons, self.scripts = [], [], [], [], set(), 0, 0
        self._mute, self._frame, self._svg, self._label, self._buf, self._what, self._a = 0, 0, 0, 0, None, None, None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if self.in_head and (tag == "body" or tag not in HEAD_TAGS):
            self.in_head = False                     # like a browser: the first body element closes the head
        if tag == "meta" and a.get("name"):
            self.metas.append((a["name"].strip().lower(), a.get("content", ""), self.in_head))
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canon.append((a.get("href", "").strip(), self.in_head))
        elif tag == "script":
            self.scripts += 1
            if "ld+json" in a.get("type", "").lower():
                self._what, self._buf = "ld", []
        elif tag == "title" and not self._svg and self.title is None:
            self._what, self._buf = "title", []
        elif tag == "h1":
            self._what, self._buf = "h1", []
        elif tag == "a":
            self._a = [a.get("href"), []]
        elif tag == "label":
            self._label += 1
            if a.get("for"):
                self.labels.add(a["for"])
        elif tag in ("input", "select", "textarea") and a.get("type", "text").lower() not in ("hidden", "submit", "button", "reset", "image"):
            named = self._label or any(a.get(k, "").strip() for k in ("aria-label", "aria-labelledby", "title"))
            self.controls.append((a.get("id", ""), bool(named), a.get("name") or a.get("placeholder") or tag))
        elif tag in ("div", "span") and "onclick" in a and a.get("role") not in ("button", "link"):
            self.fake_buttons += 1
        if tag == "svg":
            self._svg += 1
        if tag in MUTE_TAGS:
            self._mute += 1
        if tag in FRAME_TAGS:
            self._frame += 1

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        if tag in MUTE_TAGS and self._mute:
            self._mute -= 1
        if tag in FRAME_TAGS and self._frame:
            self._frame -= 1
        if tag == "svg" and self._svg:
            self._svg -= 1
        if tag == "label" and self._label:
            self._label -= 1
        if tag == "a" and self._a:
            self.links.append((self._a[0], " ".join("".join(self._a[1]).split())))
            self._a = None
        if self._buf is not None and (tag, self._what) in (("script", "ld"), ("title", "title"), ("h1", "h1")):
            value = "".join(self._buf)
            if self._what == "ld":
                self.ld.append(value)
            elif self._what == "title":
                self.title = " ".join(value.split())
            else:
                self.h1.append(" ".join(value.split()))
            self._buf = None

    def handle_data(self, data):
        if self._buf is not None:
            self._buf.append(data)
        if self._mute or self._what == "title" and self._buf is not None:
            return
        if self._a:
            self._a[1].append(data)
        self.text.append(data)
        if not self._frame:
            self.main.append(data)

    def meta(self, name):
        return next((c.strip() for n, c, _ in self.metas if n == name and c.strip()), "")


def visible(parts):
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def ld_nodes(doc):
    """Top-level things a page describes: roots, @graph members, list items and the main entity."""
    nodes, errors = [], []

    def walk(x):
        if isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            if x.get("@type") and set(x) - {"@id", "@type", "@context"}:
                nodes.append(x)
            for key in ("@graph", "itemListElement", "item", "mainEntity"):
                if isinstance(x.get(key), (dict, list)):
                    walk(x[key])

    for raw in doc.ld:
        try:
            walk(json.loads(raw))
        except ValueError as e:
            errors.append(str(e)[:80])
    return nodes, errors


def types_of(node):
    t = node.get("@type")
    return [str(x).split("/")[-1] for x in (t if isinstance(t, list) else [t])]


def field(node, path):
    for part in path.split("."):
        if isinstance(node, list):
            node = node[0] if node else None
        if not isinstance(node, dict):
            return node if part != path.split(".")[0] and isinstance(node, str) and node else None
        node = node.get(part)
    return node


# ---------- robots.txt (RFC 9309, the way Google documents it) ----------

class Robots:
    def __init__(self, text):
        self.groups, self.sitemaps, agents, fresh = [], [], None, False
        for line in text.lstrip("\ufeff")[:500 * 1024].splitlines():
            line = line.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, value = (s.strip() for s in line.split(":", 1))
            key = key.lower()
            if key == "user-agent":
                if not fresh:
                    agents = ([], [])
                    self.groups.append(agents)
                agents[0].append(value.lower())
                fresh = True
            elif key in ("allow", "disallow") and agents is not None:
                agents[1].append((key, value))
                fresh = False
            elif key == "sitemap":
                self.sitemaps.append(value)

    def rules(self, agent):
        """The rules this crawler obeys, and whether they are its own group rather than the * one."""
        own = [r for names, rules in self.groups if agent.lower() in names for r in rules]
        if any(agent.lower() in names for names, _ in self.groups):
            return own, True
        return [r for names, rules in self.groups if "*" in names for r in rules], False

    @staticmethod
    def _match(pattern, path):
        pattern = quote(unquote(pattern), safe="/:@!$&'()*+,;=~-._?")
        end = pattern.endswith("$")
        rx = "".join(".*" if c == "*" else re.escape(c) for c in (pattern[:-1] if end else pattern))
        return re.match(rx + ("$" if end else ""), path) is not None

    def allowed(self, agent, url):
        p = urlsplit(clean_url(url))
        path = p.path + (f"?{p.query}" if p.query else "")
        best = (-1, True, "")
        for kind, pattern in self.rules(agent)[0]:
            if pattern and self._match(pattern, path):
                cand = (len(pattern), kind == "allow", f"{kind.capitalize()}: {pattern}")
                if cand[:2] > best[:2]:
                    best = cand
        return best[1], best[2]


VALUED = ("max-snippet", "max-image-preview", "max-video-preview", "unavailable_after", "ai-training", "ai-grounding")


def directives(page):
    """[(token, agent or "", where)] from robots metas and X-Robots-Tag."""
    out = []
    for name, content, _ in page.doc.metas:
        if name == "robots" or name.endswith("bot") or name.startswith("bot-") or "searchbot" in name:
            out += [(t.strip().lower().replace(" ", ""), "" if name == "robots" else name, f'meta name="{name}"') for t in content.split(",") if t.strip()]
    agent = ""
    for part in page.resp.headers.get("x-robots-tag", "").split(","):
        part = part.strip().lower()
        m = re.match(r"([a-z0-9_-]+)\s*:\s*(.*)$", part)
        if m and m.group(1) not in VALUED:
            agent, part = m.group(1), m.group(2)
        if part:
            out.append((part.replace(" ", ""), agent, "X-Robots-Tag 標頭"))
    return out


class Page:
    def __init__(self, url, resp):
        self.url, self.resp, self.doc = url, resp, Doc(resp.text)
        self.words = visible(self.doc.text)
        self.nodes, self.ld_errors = ld_nodes(self.doc)


# ---------- the audit ----------

class Audit:
    def __init__(self, fetcher, targets, claims, facts=(), sample=5, extra=True):
        self.f, self.targets, self.claims, self.facts, self.sample, self.extra = fetcher, targets, claims, facts, sample, extra
        spec = K.load_json(K.ASSETS / "checks.json")
        self.spec = {c["id"]: c for c in spec["checks"]}
        self.gates, self.groups = spec["gates"], spec["type_groups"]
        p = urlsplit(targets[0])
        self.origin = f"{p.scheme}://{p.netloc}"
        self.today = K.today()
        self.rows, self.pages, self.sampled = [], {}, {}
        self.info = {}

    def probes(self, kind):
        """Facts the checks run on come from the knowledge, so learning a new crawler or token changes the next run."""
        return [(c, c["probe"]) for c in self.claims.values() if c.get("probe", {}).get("kind") == kind and c["level"] in ("rule", "supported")]

    def add(self, check, status, url="", seen="", claim=None, soft=False):
        """status: pass | fail | unchecked. soft lowers a blocker or must to "should"."""
        self.rows.append({"check": check, "status": status, "url": url, "seen": seen, "claim": claim["id"] if claim else None, "soft": soft})

    # --- site-wide

    def robots_txt(self):
        r = self.f.get(self.origin + "/robots.txt")
        self.robots = Robots("")
        if r.error or r.status in (401, 403):
            return self.add("robots.search-bots", "unchecked", r.url, r.error or f"robots.txt 對這個工具回 {r.status}")
        if r.status >= 500 or r.status == 429:
            return self.add("robots.search-bots", "fail", r.url, f"robots.txt 回 {r.status}，Google 會先停止抓取整個網站", self.claims.get("robots-5xx"))
        if r.status == 200:
            if r.is_html:
                self.add("robots.search-bots", "fail", r.url, "robots.txt 的網址回了一個 HTML 頁面，裡面的規則不會生效", soft=True)
            else:
                self.robots = Robots(r.text)
        training = []
        for claim, p in self.probes("robots_agent"):
            hit = [(u, rule) for u in self.targets for ok, rule in [self.robots.allowed(p["agent"], u)] if not ok]
            if p["purpose"] == "training":
                training.append(f'{p["agent"]}：{"擋" if hit else "放行"}')
                continue
            check = "robots.search-bots" if p["purpose"] == "search" else "robots.user-agents"
            if hit:
                self.add(check, "fail", hit[0][0], f'{p["agent"]}（{p["operator"]}）被「{hit[0][1]}」擋住' + (f"，共 {len(hit)} 個受測網址" if len(hit) > 1 else ""), claim)
            else:
                self.add(check, "pass", seen=p["agent"])
        self.info["訓練用爬蟲（要不要擋是你的選擇）"] = "、".join(training)
        star = {v for k, v in self.robots.rules("*")[0] if k == "disallow" and v}
        for claim, p in self.probes("robots_agent"):
            rules, own = self.robots.rules(p["agent"])
            mine = {v for k, v in rules if k == "disallow" and v}
            if p["purpose"] != "training" and own and star - mine and "/" not in mine:
                self.add("robots.group-gap", "fail", self.origin + "/robots.txt", f'{p["agent"]} 有自己的一組，少了星號那組的 {"、".join(sorted(star - mine)[:3])}')
        if not any(x["check"] == "robots.group-gap" for x in self.rows):
            self.add("robots.group-gap", "pass")

    def hosts(self):
        p = urlsplit(self.origin)
        if self.f.kind == "folder" or getattr(self.f, "real", None) or re.fullmatch(r"localhost|[\d.]+|\[.*\]", p.hostname or ""):
            return self.add("hosts.single", "unchecked", seen="本機或檔案模式看不到網域轉址")
        bare = p.netloc[4:] if p.netloc.startswith("www.") else p.netloc
        variants = {f"{s}://{h}/" for s in ("http", "https") for h in (bare, "www." + bare)} - {self.origin + "/"}
        seen = 0
        for v in sorted(variants):
            r = self.f.get(v)
            if r.error and not r.chain:
                if not re.search(r"not known|getaddrinfo|nodename|No address|沒有這個網址的存檔", r.error):
                    self.add("hosts.single", "unchecked", v, r.error)
                continue                                     # a name that doesn't resolve isn't a second copy
            seen += 1
            if clean_url(r.url).startswith(self.origin + "/"):
                temp = [c for c in r.chain if c[0] in (302, 303, 307) and not clean_url(c[1]).startswith(self.origin + "/")]   # "/" -> "/en/" on the real host is another matter
                if temp:
                    self.add("hosts.single", "fail", v, f"用 {temp[0][0]} 暫時轉址到正式網址", soft=True)
                elif not r.chain:
                    self.add("hosts.single", "pass", v)
                else:
                    self.add("hosts.single", "pass", v)
            elif r.status == 200:
                self.add("hosts.single", "fail", v, "直接回 200，沒有轉到正式網址，等於同一個網站有兩份")
        if not seen:
            self.add("hosts.single", "unchecked", seen="其他網域變體連不上或沒有存檔")

    def not_found(self):
        if self.f.kind == "folder":
            return self.add("notfound.status", "unchecked", seen="檔案模式沒有狀態碼")
        name = "seo-geo-audit-" + K.digest(self.origin, 8)
        parents = {"/"} | {urlsplit(u).path.rstrip("/").rsplit("/", 1)[0] + "/" for u in self.targets}
        for parent in sorted(parents, key=len, reverse=True)[:3]:
            u = self.origin + parent + name
            r = self.f.get(u)
            if r.error or r.status in REFUSED:
                self.add("notfound.status", "unchecked", u, r.error or f"回 {r.status}")
            elif r.status in (404, 410):
                self.add("notfound.status", "pass", u)
            elif r.chain:
                self.add("notfound.status", "fail", u, f"不存在的網址被轉到 {unquote(r.url)}，最後回 {r.status}")
            else:
                self.add("notfound.status", "fail", u, f"不存在的網址回 {r.status}")

    def sitemap(self):
        listed = self.robots.sitemaps
        locs, dates, bad, queue, read = [], [], [], [urljoin(self.origin, s) for s in listed] or [self.origin + "/sitemap.xml"], 0
        while queue and read < 6:
            u = queue.pop(0)
            r = self.f.get(u)
            read += 1
            if r.error or r.status in REFUSED:
                return self.add("sitemap.valid", "unchecked", u, r.error or f"回 {r.status}")
            if r.status != 200:
                bad.append(f"{u} 回 {r.status}")
                continue
            body = gzip.decompress(r.body) if r.body[:2] == b"\x1f\x8b" else r.body
            if b"<!ENTITY" in body or b"<!DOCTYPE" in body[:500]:
                bad.append(f"{u} 不是 sitemap，是別的文件")
                continue
            try:
                root = ET.fromstring(body)
            except ET.ParseError as e:
                bad.append(f"{u} 解析失敗：{e}")
                continue
            for el in root:
                kids = {k.tag.split("}")[-1]: (k.text or "").strip() for k in el}
                if el.tag.endswith("}sitemap") or el.tag == "sitemap":
                    queue.append(kids.get("loc", ""))
                elif kids.get("loc"):
                    locs.append(kids["loc"])
                    if kids.get("lastmod"):
                        dates.append(kids["lastmod"][:10])
        if bad or not locs:
            return self.add("sitemap.valid", "fail", (listed or [self.origin + "/sitemap.xml"])[0], bad[0] if bad else "裡面沒有任何網址")
        self.info["sitemap 網址數"] = str(len(locs)) + ("（只讀前幾個檔）" if queue else "")
        self.add("sitemap.valid", "pass")
        if not listed:
            self.add("sitemap.valid", "fail", self.origin + "/robots.txt", "robots.txt 沒有寫 Sitemap 這一行", soft=True)
        outside = [u for u in locs if not u.startswith(self.origin)]
        if outside:
            self.add("sitemap.pages", "fail", outside[0], f"{len(outside)} 個網址不在 {self.origin} 底下")
        self.lastmods(len(locs), dates)
        known = {clean_url(u) for u in locs}
        for u in self.targets:
            page = self.pages.get(u)
            if page and page.indexable and u not in known:
                self.add("sitemap.pages", "fail", u, "這頁能收錄，但不在 sitemap 裡，放進去比較容易被發現", soft=True)
            elif page and not page.indexable and u in known:
                self.add("sitemap.pages", "fail", u, "這頁標了 noindex，卻放在 sitemap 裡")
        inside = [u for u in locs if u.startswith(self.origin) and clean_url(u) not in self.pages]
        n = min(self.sample, len(inside))
        for i in range(n):
            u = clean_url(inside[i * len(inside) // n])
            r = self.f.get(u)
            if r.error or r.status in REFUSED:
                self.add("sitemap.pages", "unchecked", u, r.error or f"回 {r.status}")
                continue
            page = Page(u, r)
            why = f"回 {r.status}" if r.status != 200 else "會轉址" if r.chain else \
                "標了 noindex" if any(t in ("noindex", "none") for t, _, _ in directives(page)) else \
                "canonical 指到別的網址" if self.canonical_of(page) not in (None, u) else \
                "被 robots.txt 擋住" if not self.robots.allowed("Googlebot", u)[0] else ""
            self.add("sitemap.pages", "fail" if why else "pass", u, why)
            if r.status == 200:
                page.asked = u
                self.dates(page)
                self.titles(page)
                self.sampled[u] = page
        if self.f.kind == "folder" and not n:
            self.add("sitemap.pages", "unchecked", seen="沒有可以抽查的頁面")

    def lastmods(self, total, dates):
        future = [d for d in dates if d > self.today.isoformat()]
        common = max(set(dates), key=dates.count) if dates else ""
        if not dates:
            self.add("sitemap.lastmod", "fail", seen=f"{total} 個網址都沒有 lastmod")
        elif future:
            self.add("sitemap.lastmod", "fail", seen=f"{len(future)} 個 lastmod 在未來，例如 {future[0]}")
        elif total >= 5 and len(dates) >= 5 and dates.count(common) / len(dates) > 0.9:
            self.add("sitemap.lastmod", "fail", seen=f"{dates.count(common)} 個 lastmod 都是 {common}，像是產生檔案的時間")
        elif len(dates) < total / 2:
            self.add("sitemap.lastmod", "fail", seen=f"{total} 個網址只有 {len(dates)} 個有 lastmod")
        else:
            self.add("sitemap.lastmod", "pass")

    # --- one page

    def canonical_of(self, page):
        hrefs = [h for h, in_head in page.doc.canon if in_head and h]
        return clean_url(urljoin(page.url, hrefs[0])) if hrefs else None

    def page(self, url):
        r = self.f.get(url)
        if r.error or r.status in REFUSED:
            why = r.error or f"網站對這個工具回 {r.status}，真正的爬蟲拿到什麼要看紀錄檔"
            return self.add("fetch.status", "unchecked", url, why)
        if r.status != 200:
            return self.add("fetch.status", "fail", url, f"回 {r.status}")
        if self.f.kind == "folder":
            self.add("fetch.status", "unchecked", url, "檔案模式沒有狀態碼")
        elif r.chain:
            codes = "、".join(str(c[0]) for c in r.chain)
            self.add("fetch.status", "fail", url, f"經過 {len(r.chain)} 次轉址（{codes}）才到 {unquote(r.url)}", soft=True)
        else:
            self.add("fetch.status", "pass", url)
        page = self.pages[url] = Page(r.url, r)
        page.asked = url
        self.directives(page)
        self.content(page)
        self.canonical(page)
        self.structured(page)
        self.titles(page)
        self.dates(page)

    def directives(self, page):
        found = directives(page)
        page.indexable = True
        hit = {"index": False, "ai-answer": False}
        for claim, p in self.probes("meta_token"):
            for token, agent, where in found:
                same = token == p["token"] or p["token"] == "noindex" and token == "none"
                applies = not agent or p["agent"] == "*" or p["agent"] == agent
                if same and applies and p["blocks"] in hit:
                    hit[p["blocks"]] = True
                    self.add("index.noindex" if p["blocks"] == "index" else "snippet.limits", "fail", page.asked, f"{where} 寫了 {token}", claim)
        page.indexable = not hit["index"]
        for kind, check in (("index", "index.noindex"), ("ai-answer", "snippet.limits")):
            if not hit[kind]:
                self.add(check, "pass", page.asked)

    def content(self, page):
        u, doc = page.asked, page.doc
        main = re.sub(r"\s", "", visible(doc.main))
        if len(main) < 200 and doc.scripts:
            self.add("html.server-content", "fail", u, f"導覽和頁尾以外只有 {len(main)} 個字，另外載入 {doc.scripts} 支腳本")
        else:
            self.add("html.server-content", "pass", u, f"{len(main)} 個字")
        for fact, only in self.facts:
            if only and clean_url(only) != u:
                continue
            ok = K.norm(fact) in K.norm(page.words) or any(K.norm(fact) in K.norm(json.dumps(n, ensure_ascii=False)) for n in page.nodes)
            self.add("html.facts", "pass" if ok else "fail", u, "" if ok else f"原始 HTML 裡找不到「{fact}」")
        size = len(page.resp.body)
        for claim, p in self.probes("max_html_bytes"):
            if size > p["limit"]:
                early = Doc(page.resp.body[:p["limit"]].decode("utf-8", "replace"))
                lost = [n for n, a, b in (("canonical", doc.canon, early.canon), ("JSON-LD", doc.ld, early.ld), ("H1", doc.h1, early.h1)) if len(b) < len(a)]
                self.add("html.size", "fail", u, f"未壓縮 {size:,} 位元組，超過 {p['limit']:,}" + (f"，{'、'.join(lost)} 落在讀不到的地方" if lost else ""), claim)
            elif size > p["limit"] / 2:
                self.add("html.size", "fail", u, f"未壓縮 {size:,} 位元組，已經超過上限 {p['limit']:,} 的一半", claim, soft=True)
            else:
                self.add("html.size", "pass", u, f"{size:,} 位元組")
        good, dead = set(), []
        for href, text in doc.links:
            if href is None or href.strip() in ("", "#") or href.strip().lower().startswith("javascript:"):
                dead.append(text or "（沒有文字）")
            elif not re.match(r"(mailto|tel|sms|data|#)", href.strip().lower()):
                t = clean_url(urljoin(page.url, href.strip()))
                if t.startswith(self.origin):
                    good.add(t)
        page.out = good
        if not good:
            self.add("links.crawlable", "fail", u, "整頁沒有任何站內連結")
        elif dead:
            self.add("links.crawlable", "fail", u, f"{len(dead)} 個 a 元素沒有可用的 href，例如「{dead[0][:20]}」", soft=True)
        else:
            self.add("links.crawlable", "pass", u, f"{len(good)} 個站內連結")
        bare = [n for i, named, n in doc.controls if not named and i not in doc.labels]
        if bare or doc.fake_buttons:
            self.add("controls.labelled", "fail", u, "；".join(x for x in (f"{len(bare)} 個欄位沒有標籤，例如「{bare[0]}」" if bare else "", f"{doc.fake_buttons} 個 div 或 span 被當成按鈕" if doc.fake_buttons else "") if x))
        else:
            self.add("controls.labelled", "pass", u)

    def canonical(self, page):
        u, all_, head = page.asked, page.doc.canon, {clean_url(urljoin(page.url, h)) for h, i in page.doc.canon if i and h}
        if not page.indexable:
            return
        if not all_:
            return self.add("canonical.self", "fail", u, "沒有 canonical", soft=True)
        if not head:
            return self.add("canonical.self", "fail", u, "canonical 不在 head 裡，不會被採用")
        if len(head) > 1:
            return self.add("canonical.self", "fail", u, "有兩個不同的 canonical：" + "、".join(unquote(h) for h in sorted(head)[:2]))
        target = head.pop()
        if target != clean_url(page.url):
            return self.add("canonical.self", "fail", u, f"canonical 指到 {unquote(target)}")
        raw = next(h for h, i in all_ if i and h)
        if not re.match(r"https?://", raw):
            return self.add("canonical.self", "fail", u, f"canonical 是相對路徑：{raw}", soft=True)
        self.add("canonical.self", "pass", u)

    def structured(self, page):
        u = page.asked
        if not page.doc.ld:
            return
        for e in page.ld_errors:
            self.add("sd.valid", "fail", u, f"JSON-LD 解析失敗：{e}")
        if not page.ld_errors:
            self.add("sd.valid", "pass", u)
        for claim, p in self.probes("schema_required"):
            family = set(self.groups.get(p["type"], [p["type"]]))
            mine = [n for n in page.nodes if family & set(types_of(n))]
            gaps = {}
            for n in mine:
                for f in p["fields"]:
                    if field(n, f) in (None, "", [], {}):
                        gaps.setdefault(f, []).append(str(n.get("name") or types_of(n)[0]))
            for f, names in gaps.items():
                self.add("sd.required", "fail", u, f"{p['type']} 缺 {f}：{len(names)} 筆，例如「{names[0][:24]}」", claim)
            if mine and not gaps:
                self.add("sd.required", "pass", u, f"{p['type']} {len(mine)} 筆")
        words = K.norm(page.words)
        site = {"Organization", "WebSite", "BreadcrumbList", "ListItem", "SearchAction", "WebPage", "CollectionPage", "ItemList"}
        missing, looked = [], 0
        for n in page.nodes[:60]:
            if set(types_of(n)) <= site:
                continue
            for f in ("name", "address.streetAddress", "telephone"):
                v = field(n, f)
                if isinstance(v, str) and v.strip():
                    looked += 1
                    digits = re.sub(r"\D", "", v)[-8:]
                    if K.norm(v) not in words and not (f == "telephone" and digits and digits in re.sub(r"\D", "", page.words)):
                        missing.append(f"{f} {v[:28]}")
        if missing:
            self.add("sd.visible", "fail", u, f"{len(missing)} 個標記的值在頁面文字裡找不到，例如「{missing[0]}」")
        elif looked:
            self.add("sd.visible", "pass", u, f"{looked} 個值")
        for claim, p in self.probes("schema_retired"):
            if any(p["type"] in types_of(n) for n in page.nodes):
                self.add("sd.retired", "fail", u, f"有 {p['type']} 標記", claim)

    def titles(self, page):
        u, d = page.asked, page.doc
        h1 = [h for h in d.h1 if h]
        gone = [n for n, ok in (("標題", d.title), ("描述", d.meta("description")), ("H1", h1)) if not ok]
        if gone:
            self.add("title.present", "fail", u, "缺" + "、".join(gone))
        elif len(h1) > 1:
            self.add("title.present", "fail", u, f"有 {len(h1)} 個 H1：「{h1[0][:20]}」「{h1[1][:20]}」")
        else:
            self.add("title.present", "pass", u)
        if d.title and h1:
            ok = K.similar(d.title, h1[0]) >= 0.2
            self.add("title.matches-h1", "pass" if ok else "fail", u, "" if ok else f"標題「{d.title[:30]}」，H1「{h1[0][:30]}」")

    def dates(self, page):
        seen = False
        for n in page.nodes:
            for f in ("datePublished", "dateModified"):
                v = n.get(f)
                if isinstance(v, str) and re.match(r"\d{4}-\d\d-\d\d", v):
                    seen = True
                    if v[:10] > (self.today + dt.timedelta(days=1)).isoformat():
                        self.add("dates.sane", "fail", page.asked, f"{f} 寫的是未來：{v[:10]}")
                    elif f == "dateModified":
                        page.modified = max(v[:10], getattr(page, "modified", None) or "")
        if seen:
            self.add("dates.sane", "pass", page.asked)

    # --- across pages

    def across(self):
        pages = {**self.sampled, **self.pages}
        for name, get in (("標題", lambda p: p.doc.title), ("描述", lambda p: p.doc.meta("description"))):
            groups = {}
            for u, p in pages.items():
                if get(p):
                    groups.setdefault(get(p), []).append(u)
            for value, urls in groups.items():
                if len(urls) > 1:
                    self.add("title.unique", "fail", urls[0], f"{len(urls)} 頁共用同一個{name}「{value[:30]}」")
        if len(pages) > 1 and not any(r["check"] == "title.unique" for r in self.rows):
            self.add("title.unique", "pass")
        shared = {}
        for u, p in pages.items():
            c = self.canonical_of(p)
            if c:
                shared.setdefault(c, []).append(u)
        many = {c: us for c, us in shared.items() if len(us) > 1}
        for c, us in many.items():
            self.add("canonical.shared", "fail", us[0], f"{len(us)} 頁的 canonical 都是 {unquote(c)}")
        if len(pages) > 1 and not many:
            self.add("canonical.shared", "pass")
        dated = {u: p.modified for u, p in pages.items() if getattr(p, "modified", None)}
        fresh = {(self.today - dt.timedelta(days=n)).isoformat() for n in (0, 1)}      # yesterday too: the server may be in another time zone
        same = max(fresh, key=list(dated.values()).count)
        stamped = [u for u, d in dated.items() if d == same]
        if len(stamped) >= 3 and len(stamped) >= len(dated) * 2 / 3:
            self.add("dates.sane", "fail", stamped[0], f"{len(dated)} 個有 dateModified 的頁面裡，{len(stamped)} 個都是 {same}，像是整站一起換日期")
        linked = set().union(*[p.out for u, p in self.pages.items()], *[set()]) if self.pages else set()
        for u, p in self.pages.items():
            if urlsplit(u).path == "/" or not p.indexable:
                continue
            others = set().union(set(), *[q.out for v, q in self.pages.items() if v != u])
            if u in others:
                self.add("links.reachable", "pass", u)
            else:
                self.add("links.reachable", "unchecked", u, "這次讀到的其他頁面沒有連到它，要從完整爬取或程式碼確認")
        for u, p in list(self.pages.items())[:1] if self.extra and self.f.kind != "folder" else []:
            probe = u + ("&" if "?" in u else "?") + "utm_source=seo-geo-audit"
            r = self.f.get(probe)
            if r.error or r.status != 200:
                self.add("canonical.params", "unchecked", probe, r.error or f"回 {r.status}")
            else:
                q = Page(probe, r)
                c = self.canonical_of(q)
                if c:
                    self.add("canonical.params", "fail" if "utm_source" in c else "pass", probe, "canonical 把追蹤參數也帶進去了" if "utm_source" in c else "")
                else:
                    self.add("canonical.params", "unchecked", probe, "這頁沒有 canonical")
            tag, mod = p.resp.headers.get("etag"), p.resp.headers.get("last-modified")
            if not (tag or mod):
                self.add("http.validators", "fail", u, "沒有 ETag，也沒有 Last-Modified")
            elif self.f.kind == "live":
                again = self.f.get(u, {"If-None-Match": tag} if tag else {"If-Modified-Since": mod})
                self.add("http.validators", "pass" if again.status == 304 else "fail", u, "" if again.status == 304 else f"條件式請求回 {again.status}，沒有回 304")
            else:
                self.add("http.validators", "unchecked", u, "有驗證標頭，但存檔模式不能測 304")

    def run(self):
        self.robots_txt()
        for u in self.targets:
            self.page(u)
        if self.extra:
            self.hosts()
            self.not_found()
            self.sitemap()
        self.across()
        if not self.facts:
            self.add("html.facts", "unchecked", seen="沒有指定要找的事實，用 --fact 指定名稱、價格或地址")
        return self.summary()

    # --- turning rows into findings

    def cap(self, spec, claim):
        """Evidence decides how loud a check may be: a claim that lost its support can no longer block anything."""
        cs = [claim] if claim else [self.claims[c] for c in spec["claims"] if c in self.claims]
        live = [c for c in cs if K.is_active(c)]
        if not cs:
            return "blocker", None
        if not live:
            return None, cs[0]
        best = max(live, key=lambda c: -K.SEVERITIES.index(K.LEVEL_CAP[c["level"]]))
        return K.LEVEL_CAP[best["level"]], best

    def summary(self):
        findings, unchecked, passed = [], [], []
        for cid, spec in self.spec.items():
            if not spec["auto"]:
                unchecked.append({"check": cid, "title": spec["title"], "gate": spec["gate"], "how": spec["how"], "pass_when": spec["pass_when"], "manual": True})
                continue
            rows = [r for r in self.rows if r["check"] == cid]
            groups = {}
            for r in rows:
                if r["status"] == "fail":
                    groups.setdefault((r["claim"], r["soft"]), []).append(r)
            for (claim_id, soft), rs in groups.items():
                limit, claim = self.cap(spec, self.claims.get(claim_id))
                if limit is None:
                    continue
                sev = K.SEVERITIES[max(K.SEVERITIES.index(x) for x in (spec["severity"], limit, "should" if soft else "blocker"))]
                findings.append({"check": cid, "title": spec["title"], "gate": spec["gate"], "layer": spec["layer"], "severity": sev, "fix": spec["fix"],
                                 "claim": claim["id"] if claim else None, "seen": [{"url": r["url"], "what": r["seen"]} for r in rs]})
            holes = [r for r in rows if r["status"] == "unchecked"]
            if holes or not rows:
                unchecked.append({"check": cid, "title": spec["title"], "gate": spec["gate"], "how": holes[0]["seen"] if holes else "這次的頁面用不到", "pages": [r["url"] for r in holes if r["url"]], "manual": False, "partial": any(r["status"] != "unchecked" for r in rows)})
            if rows and not groups and not holes:
                passed.append(cid)
        for c in self.claims.values():
            if c.get("ask") and c["level"] in ("rule", "supported"):
                unchecked.append({"check": "ask." + c["id"], "title": c["ask"], "gate": "content" if c["layer"] in ("content", "data") else "measure", "how": "讀頁面回答", "pass_when": c["statement"], "manual": True, "ask": True, "claim": c["id"]})
        order = list(self.gates)
        findings.sort(key=lambda f: (K.SEVERITIES.index(f["severity"]), order.index(f["gate"]), -len(f["seen"])))
        return {"at": self.today.isoformat(), "origin": self.origin, "mode": self.f.kind, "targets": self.targets, "requests": self.f.count,
                "findings": findings, "unchecked": unchecked, "passed": passed, "info": self.info}


# ---------- report ----------

def verdict(res, accepted, confirmed=None):
    blockers = [f for f in res["findings"] if f["severity"] == "blocker"]
    musts = [f for f in res["findings"] if f["severity"] == "must"]
    hole = [u for u in res["unchecked"] if u["gate"] == "eligibility" and not u["manual"] and u["how"] != "這次的頁面用不到"]
    manual = sum(1 for u in res["unchecked"] if u["gate"] == "eligibility" and u["manual"] and u["check"] not in (confirmed or {}))
    if blockers:
        kept = sum(1 for f in blockers if f["check"] in accepted)
        return f"資格沒過：{len(blockers)} 件會讓頁面進不了搜尋或 AI 回答，先修這些。" + (f"其中 {kept} 件你記錄過是刻意的，仍然算沒過。" if kept else "")
    if hole:
        return f"資格還不能確定：{hole[0]['title']}，這次沒查到（{hole[0]['how']}）。"
    return "機器查得到的資格都過了" + (f"，還有 {manual} 項資格要登入後台確認。" if manual else "，其餘資格有人確認過。") + (f"另外有 {len(musts)} 件該修。" if musts else "")


def compare(res, old):
    if not old:
        return []
    key = lambda f: (f["check"], f["claim"])
    now, was = {key(f): f for f in res["findings"]}, {tuple(k) for k in old.get("keys", [])}
    new = [f["title"] for k, f in now.items() if k not in was]
    gone = [k for k in was if k not in now]
    looked = set(res["targets"])
    unseen = {k for k in was if any(u in set(old.get("targets", [])) - looked for u in old.get("where", {}).get(k[0], []))}
    still_blind = {u["check"] for u in res["unchecked"]} | {k[0] for k in unseen}
    fixed = [k for k in gone if k[0] not in still_blind]
    out = []
    if new:
        out.append(f"- 比 {old['at']} 多出 {len(new)} 件：" + "、".join(sorted(set(new))))
    if fixed:
        out.append(f"- 比 {old['at']} 少了 {len(fixed)} 件：" + "、".join(sorted({k[0] for k in fixed})))
    lost = [k[0] for k in gone if k[0] in still_blind]
    if lost:
        out.append("- 上次有問題、這次沒查到，不能當成修好：" + "、".join(sorted(set(lost))))
    return out


def report(res, audit, claims, accepted, old, home, top=5, confirmed=None):
    names = {"blocker": "資格", "must": "該修", "should": "建議", "info": "參考"}
    out = [verdict(res, accepted, confirmed), "", f"受測 {len(res['targets'])} 頁，{ {'live': '線上', 'capture': '存檔', 'folder': '建置檔案'}[res['mode']] }模式，{res['at']}，{res['requests']} 次請求。", ""]
    fs = res["findings"]
    first = [f for f in fs if f["severity"] == "blocker"]
    first += [f for f in fs if f["severity"] in ("must", "should")][:max(0, top - len(first))]     # every blocker is always listed
    if first:
        out.append("## 先修這些")
        for i, f in enumerate(first, 1):
            c = claims.get(f["claim"]) if f["claim"] else None
            s = f["seen"][0]
            more = f"（共 {len(f['seen'])} 處）" if len(f["seen"]) > 1 else ""
            note = f"　你記錄過的理由：{accepted[f['check']]['reason']}" if f["check"] in accepted else ""
            out += [f"{i}. [{names[f['severity']]}] {f['title']}：沒過 `{f['check']}`{note}", f"   - 看到：{s['what']}{more} {unquote(s['url'])}"]
            if c:
                out.append(f"   - 為什麼：{c['statement']}（{K.label(c)}）{K.best_url(c)}")
            out.append(f"   - 改哪裡：{K.LAYERS[f['layer']]}。{f['fix']}")
        out.append("")
    rest = [f for f in fs if f not in first]
    if rest:
        out.append("## 其他發現")
        out += [f"- [{names[f['severity']]}] {f['title']}：{f['seen'][0]['what']}" + (f"（共 {len(f['seen'])} 處）" if len(f["seen"]) > 1 else "") + f" `{f['check']}`" for f in rest]
        out.append("")
    diff = compare(res, old)
    if diff:
        out += ["## 跟上次比", *diff, ""]
    limit = (dt.date.fromisoformat(res["at"]) - dt.timedelta(days=K.CONFIRM_DAYS)).isoformat()
    known = {k: v for k, v in (confirmed or {}).items() if v["at"] >= limit}
    holes = [u for u in res["unchecked"] if u["how"] != "這次的頁面用不到" and u["check"] not in known]
    if known:
        titles = {u["check"]: u["title"] for u in res["unchecked"]}
        out += ["## 有人確認過（不是這次查的）", *[f"- {titles.get(k, k)}：{v['reason']}（{v['at']}）" for k, v in known.items()], ""]
    out.append("## 沒有檢查到（不等於通過）")
    for u in holes:
        if u.get("ask"):
            continue
        out.append(f"- {u['title']}：{u['how']}" + (f"。通過的樣子：{u['pass_when']}" if u["manual"] else "") + (f"（{len(u['pages'])} 頁）" if len(u.get("pages", [])) > 1 else ""))
    asks = [u for u in holes if u.get("ask")]
    if asks:
        out += ["", "## 要讀頁面才能回答", *[f"- {u['title']}" for u in asks]]
    out += ["", f"通過 {len(res['passed'])} 項：" + "、".join(res["passed"])]
    out += [f"{k}：{v}" for k, v in res["info"].items() if v]
    due = sorted((c for c in claims.values() if K.overdue(c)), key=K.overdue, reverse=True)
    if due:
        out.append(f"有 {len(due)} 條依據該重讀了，最久的是 {due[0]['id']}（超過 {K.overdue(due[0])} 天）：learn.py due")
    waiting = [e for e, s in K.event_states(K.read_journal(home)).items() if s == "pending"]
    if waiting:
        out.append(f"有 {len(waiting)} 筆學到的東西等你決定：learn.py pending")
    host = urlsplit(res["origin"]).hostname
    for x in (K.load_json(Path(home) / "experiments.json", {}) or {}).values():
        if x["site"] == host and x["status"] == "open" and x.get("measure_on", "9") <= res["at"]:
            out.append(f"實測 {x['id']} 的後測期間到了，可以收資料：learn.py experiment close {x['id']}")
        elif x["site"] == host and x["status"] == "closed" and x.get("result"):
            out.append(f"這個站的實測 {x['id']}：{x['result']}")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--as", dest="public", help="the public origin that a local server, folder or capture stands in for")
    ap.add_argument("--dir", help="folder of built HTML; give paths instead of URLs")
    ap.add_argument("--capture", help="folder of responses saved by another tool")
    ap.add_argument("--fact", action="append", default=[], help='words that must be in the raw HTML; "URL::words" limits it to one page')
    ap.add_argument("--sample", type=int, default=5, help="how many sitemap pages to spot-check (default 5)")
    ap.add_argument("--pages-only", action="store_true", help="skip host variants, 404s and the sitemap")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1)")
    ap.add_argument("--home", help="where local results and learning live")
    ap.add_argument("--json", help="also write the full result here")
    ap.add_argument("--no-save", action="store_true", help="don't remember this run for the next comparison")
    ap.add_argument("--accept", metavar="CHECK", help="record that a finding on this site is intended; needs --reason")
    ap.add_argument("--confirm", metavar="CHECK", help=f"record what a person saw for a check the script can't do; needs --reason, lasts {K.CONFIRM_DAYS} days")
    ap.add_argument("--reason")
    a = ap.parse_args()
    home = K.find_home(a.home)
    public = (a.public or "").rstrip("/")
    if not a.urls:
        ap.error("give at least one URL")
    if a.dir and not public:
        ap.error("--dir needs --as https://your-site")
    real = None
    targets = []
    for u in a.urls:
        if not re.match(r"https?://", u):
            if not public:
                ap.error(f"{u}: give a full URL, or --as with a path")
            u = public + "/" + u.lstrip("/")
        elif public and not u.startswith(public):
            p = urlsplit(u)
            real = f"{p.scheme}://{p.netloc}"
            u = public + u[len(real):]
        if clean_url(u) not in targets:
            targets.append(clean_url(u))
    if len({urlsplit(u).netloc for u in targets}) > 1:
        ap.error("one site at a time: these URLs are on different hosts")
    host = urlsplit(targets[0]).hostname
    site_file, run_file = Path(home) / "sites" / f"{host}.json", Path(home) / "runs" / f"{host}.json"
    site = K.load_json(site_file, {}) or {}
    if a.confirm:
        manual = [c["id"] for c in K.load_json(K.ASSETS / "checks.json")["checks"] if not c["auto"]]
        if a.confirm not in manual or not a.reason:
            ap.error(f"--confirm takes one of {', '.join(manual)}, with --reason saying what was seen and where")
        site.setdefault("confirmed", {})[a.confirm] = {"reason": a.reason, "at": K.today().isoformat()}
        K.save_json(site_file, site)
        return print(f"記下了：{host} 的 {a.confirm}。{K.CONFIRM_DAYS} 天後會再列回沒檢查。")
    if a.accept:
        if not a.reason:
            ap.error("--accept needs --reason")
        site.setdefault("accepted", {})[a.accept] = {"reason": a.reason, "at": K.today().isoformat()}
        K.save_json(site_file, site)
        return print(f"記下了：{host} 的 {a.accept} 是刻意的。之後仍會列出來，只是附上這個理由。")
    fetcher = Capture(a.capture) if a.capture else Folder(a.dir, public) if a.dir else Live(a.delay, real, public)
    facts = [(f.split("::", 1)[1], f.split("::", 1)[0]) if re.match(r"https?://\S+::", f) else (f, None) for f in a.fact]
    facts += [(x["text"], x.get("url")) for x in site.get("facts", [])]
    claims = K.load_claims(home)
    audit = Audit(fetcher, targets, claims, facts, a.sample, not a.pages_only)
    res = audit.run()
    old = K.load_json(run_file)
    print(report(res, audit, claims, site.get("accepted", {}), old, home, confirmed=site.get("confirmed")))
    if a.json:
        K.save_json(a.json, res)
    if not a.no_save:
        K.save_json(run_file, {"at": res["at"], "mode": res["mode"], "targets": targets, "keys": [[f["check"], f["claim"]] for f in res["findings"]],
                               "where": {f["check"]: sorted({s["url"] for s in f["seen"] if s["url"] in targets}) for f in res["findings"]},
                               "findings": [{k: f[k] for k in ("check", "severity", "layer", "claim")} | {"pages": len(f["seen"]), "seen": f["seen"][0]} for f in res["findings"]],
                               "passed": res["passed"], "unchecked": [u["check"] for u in res["unchecked"]], "previous": (old or {}).get("at")})
    sys.exit(2 if any(f["severity"] == "blocker" for f in res["findings"]) else 1 if any(f["severity"] == "must" for f in res["findings"]) else 0)


if __name__ == "__main__":
    main()
