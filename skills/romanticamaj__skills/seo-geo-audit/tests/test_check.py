#!/usr/bin/env python3
"""Every automated check, on an invented site: silent when the site is sound, loud when exactly that thing is broken.

  python3 tests/test_check.py
"""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
os.environ["SEO_GEO_TODAY"] = "2026-12-28"
import check  # noqa: E402
import knowledge as K  # noqa: E402

O = "https://example.com"
WORDS = "範例博物館位於臺北市範例區範例路 1 號，適合 2 到 8 歲，平日兒童票 300 元，電話 02-1234-5678。" * 6


def html(path="/", title="範例博物館：票價、適合年齡", h1="範例博物館", desc=None, canon=None, head="", ld=None, body="", main=None, script="<script src=/a.js></script>"):
    canon = f'<link rel="canonical" href="{O}{path}">' if canon is None else canon
    ld = ld if ld is not None else {"@context": "https://schema.org", "@type": "EntertainmentBusiness", "name": "範例博物館", "telephone": "+886-2-1234-5678",
                                    "address": {"@type": "PostalAddress", "streetAddress": "範例路1號"}, "dateModified": "2026-12-01"}
    blob = ld if isinstance(ld, str) else json.dumps(ld, ensure_ascii=False)
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title><meta name="description" content="{desc or title + "，附地址"}">{canon}{head}{script}'
            f'<script type="application/ld+json">{blob}</script></head><body><nav><a href="/">首頁</a><a href="/s/1">範例博物館</a><a href="/s/2">第二間</a></nav>'
            f'<h1>{h1}</h1><main><p>{WORDS if main is None else main}</p>{body}</main></body></html>')


def site():
    sm = "".join(f"<url><loc>{O}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in (("/", "2026-12-20"), ("/s/1", "2026-12-01"), ("/s/2", "2026-11-03"), ("/s/3", "2026-10-09")))
    return {
        "/robots.txt": (200, {"content-type": "text/plain"}, f"User-agent: *\nDisallow: /*?*sort=\n\nUser-agent: GPTBot\nDisallow: /\n\nSitemap: {O}/sitemap.xml\n"),
        "/sitemap.xml": (200, {"content-type": "application/xml"}, f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>'),
        "/": (200, {}, html("/", "範例網站：博物館清單", "範例網站的博物館清單")),
        "/s/1": (200, {}, html("/s/1")),
        "/s/2": (200, {}, html("/s/2", "第二博物館：票價", "第二博物館")),
        "/s/3": (200, {}, html("/s/3", "第三博物館：票價", "第三博物館")),
    }


class Fake:
    """Answers like a server, without one."""
    kind = "live"
    count = 0

    def __init__(self, pages, www="301"):
        self.pages, self.www = pages, www

    def get(self, url, headers=None):
        url = check.clean_url(url)
        if not url.startswith(O + "/"):
            if self.www == "200":
                return check.Resp(url, 200, {"content-type": "text/html"}, html().encode())
            return check.Resp(O + "/", 200, {"content-type": "text/html"}, self.pages["/"][2].encode(), [(int(self.www), url, O + "/")])
        path = check.unquote(url[len(O):])
        chain = []
        for _ in range(3):
            hit = self.pages.get(path) or self.pages.get(path.split("?")[0]) or self.pages.get("*") or (404, {}, "none")
            if hit[0] in (301, 302, 308):
                chain.append((hit[0], O + path, O + hit[1]["location"]))
                path = hit[1]["location"]
                continue
            break
        status, h, body = hit
        h = {"content-type": "text/html; charset=utf-8", "etag": '"1"', **h}
        if headers and h.get("etag"):
            status = 304
        return check.Resp(O + check.quote(path, safe="/?=&-._"), status, h, body if isinstance(body, bytes) else body.encode(), chain)


def run(pages=None, targets=("/", "/s/1", "/s/2"), www="301", facts=(), claims=None):
    a = check.Audit(Fake(pages or site(), www), [O + t for t in targets], claims or K.load_claims(), facts)
    return a.run()


def failed(res):
    return {f["check"]: f for f in res["findings"]}


def change(path, value):
    s = site()
    s[path] = value if isinstance(value, tuple) else (200, {}, value)
    return s


def robots(text, status=200, kind="text/plain"):
    return change("/robots.txt", (status, {"content-type": kind}, text))


SM = f"\nSitemap: {O}/sitemap.xml\n"
LD = {"@context": "https://schema.org", "@type": "Restaurant", "name": "範例博物館"}
SHELL = '<!doctype html><html><head><title>範例</title></head><body><div id="root"></div><script src="/a.js"></script></body></html>'


def sitemap(rows):
    return change("/sitemap.xml", (200, {"content-type": "application/xml"}, '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
        f"<url><loc>{O}{p}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>" for p, d in rows) + "</urlset>"))


CASES = [  # what is broken, the check that must catch it, its severity, the site
    ("page gone", "fetch.status", "blocker", dict(pages=change("/s/1", (500, {}, "x")))),
    ("temporary redirect", "fetch.status", "should", dict(pages=change("/s/1", (302, {"location": "/s/3"}, "")))),
    ("answer engine blocked", "robots.search-bots", "blocker", dict(pages=robots("User-agent: OAI-SearchBot\nDisallow: /" + SM))),
    ("everyone blocked", "robots.search-bots", "blocker", dict(pages=robots("User-agent: *\nDisallow: /" + SM))),
    ("one path blocked for Googlebot", "robots.search-bots", "blocker", dict(pages=robots("User-agent: googlebot\nDisallow: /s/\nAllow: /s/2" + SM))),
    ("robots.txt down", "robots.search-bots", "blocker", dict(pages=robots("", 503))),
    ("robots.txt is a web page", "robots.search-bots", "should", dict(pages=robots(html(), 200, "text/html"))),
    ("user fetcher blocked", "robots.user-agents", "should", dict(pages=robots("User-agent: Claude-User\nDisallow: /" + SM))),
    ("own group forgets the * rule", "robots.group-gap", "should", dict(pages=robots("User-agent: *\nDisallow: /*?*sort=\n\nUser-agent: Bingbot\nAllow: /" + SM))),
    ("noindex in a meta tag", "index.noindex", "blocker", dict(pages=change("/s/1", html("/s/1", head='<meta name="robots" content="noindex, follow">')))),
    ("none in a meta tag", "index.noindex", "blocker", dict(pages=change("/s/1", html("/s/1", head='<meta name="googlebot" content="none">')))),
    ("noindex in a header", "index.noindex", "blocker", dict(pages=change("/s/1", (200, {"x-robots-tag": "noindex"}, html("/s/1"))))),
    ("nosnippet", "snippet.limits", "blocker", dict(pages=change("/s/1", html("/s/1", head='<meta name="robots" content="index, nosnippet">')))),
    ("max-snippet:0", "snippet.limits", "blocker", dict(pages=change("/s/1", (200, {"x-robots-tag": "googlebot: max-snippet:0"}, html("/s/1"))))),
    ("noarchive", "snippet.limits", "blocker", dict(pages=change("/s/1", html("/s/1", head='<meta name="robots" content="noarchive">')))),
    ("empty shell", "html.server-content", "must", dict(pages=change("/s/1", SHELL))),
    ("a named fact is missing", "html.facts", "must", dict(facts=[("成人票 500 元", None)])),
    ("too large", "html.size", "must", dict(pages=change("/s/1", html("/s/1", body="<!--" + "x" * 2_100_000 + "-->")))),
    ("links without href", "links.crawlable", "should", dict(pages=change("/s/1", html("/s/1", body='<a onclick="go()">看更多</a>')))),
    ("no links at all", "links.crawlable", "must", dict(pages=change("/s/1", html("/s/1").replace('<a href=', '<b data-x=')))),
    ("field without label", "controls.labelled", "info", dict(pages=change("/s/1", html("/s/1", body='<input name="q">')))),
    ("www serves a second copy", "hosts.single", "must", dict(www="200")),
    ("www redirects temporarily", "hosts.single", "should", dict(www="302")),
    ("no canonical", "canonical.self", "should", dict(pages=change("/s/1", html("/s/1", canon="")))),
    ("canonical points elsewhere", "canonical.self", "must", dict(pages=change("/s/1", html("/s/1", canon=f'<link rel="canonical" href="{O}/other">')))),
    ("two canonicals", "canonical.self", "must", dict(pages=change("/s/1", html("/s/1", head=f'<link rel="canonical" href="{O}/other">')))),
    ("canonical pushed out of head", "canonical.self", "must", dict(pages=change("/s/1", html("/s/1", canon="", head=f'<img src="x"><link rel="canonical" href="{O}/s/1">')))),
    ("every page names the home page", "canonical.shared", "must", dict(pages=change("/s/1", html("/")))),
    ("tracking parameter kept", "canonical.params", "must", dict(pages=change("/?utm_source=seo-geo-audit", html("/?utm_source=seo-geo-audit")))),
    ("soft 404", "notfound.status", "must", dict(pages=change("*", html()))),
    ("missing pages sent home", "notfound.status", "must", dict(pages=change("*", (302, {"location": "/"}, "")))),
    ("no sitemap", "sitemap.valid", "must", dict(pages=change("/sitemap.xml", (404, {}, "")))),
    ("broken sitemap", "sitemap.valid", "must", dict(pages=change("/sitemap.xml", "<urlset><url>"))),
    ("sitemap not announced", "sitemap.valid", "should", dict(pages=robots("User-agent: *\nAllow: /"))),
    ("noindex page in sitemap", "sitemap.pages", "must", dict(pages=change("/s/3", html("/s/3", head='<meta name="robots" content="noindex">')))),
    ("dead page in sitemap", "sitemap.pages", "must", dict(pages=change("/s/3", (404, {}, "")))),
    ("target missing from sitemap", "sitemap.pages", "should", dict(pages=sitemap([("/", "2026-12-01"), ("/s/2", "2026-11-01")]))),
    ("no lastmod", "sitemap.lastmod", "should", dict(pages=sitemap([("/", ""), ("/s/1", ""), ("/s/2", "")]))),
    ("lastmod is the build date", "sitemap.lastmod", "should", dict(pages=sitemap([(p, "2026-12-28") for p in ("/", "/s/1", "/s/2", "/s/3", "/s/1?x=1")]))),
    ("lastmod in the future", "sitemap.lastmod", "should", dict(pages=sitemap([("/", "2027-03-01"), ("/s/1", "2026-01-01"), ("/s/2", "2026-01-02")]))),
    ("no validators", "http.validators", "info", dict(pages=change("/", (200, {"etag": ""}, site()["/"][2])))),
    ("broken JSON-LD", "sd.valid", "must", dict(pages=change("/s/1", html("/s/1", ld='{"@type": "Thing",}')))),
    ("address missing", "sd.required", "must", dict(pages=change("/s/1", html("/s/1", ld=LD)))),
    ("event without a street address", "sd.required", "must", dict(pages=change("/s/1", html("/s/1", ld={"@type": "Festival", "name": "範例博物館", "startDate": "2027-01-01", "location": {"@type": "Place", "name": "範例區"}})))),
    ("markup says what the page doesn't", "sd.visible", "should", dict(pages=change("/s/1", html("/s/1", ld={**LD, "name": "別的名字", "address": "臺北市"})))),
    ("retired rich result", "sd.retired", "info", dict(pages=change("/s/1", html("/s/1", ld={"@type": "FAQPage", "mainEntity": []})))),
    ("no H1", "title.present", "should", dict(pages=change("/s/1", html("/s/1").replace("h1>", "p>")))),
    ("same title twice", "title.unique", "should", dict(pages=change("/s/2", html("/s/2")))),
    ("title and H1 disagree", "title.matches-h1", "should", dict(pages=change("/s/1", html("/s/1", h1="Welcome back")))),
    ("a page only the sitemap knows has no description", "title.present", "should", dict(pages=change("/s/3", html("/s/3", "第三博物館：票價", "第三博物館").replace('name="description"', 'name="x"')))),
    ("date in the future", "dates.sane", "should", dict(pages=change("/s/1", html("/s/1", ld={"@type": "Article", "dateModified": "2027-05-01"})))),
    ("every page modified today", "dates.sane", "should", dict(pages={**site(), **{p: (200, {}, html(p, f"{n}博物館：票價", f"{n}博物館", ld={"@type": "Article", "dateModified": "2026-12-28"})) for p, n in (("/", "甲方"), ("/s/1", "乙式"), ("/s/2", "丙級"))}})),
    ("all but one page share yesterday's date", "dates.sane", "should", dict(pages={**site(), **{p: (200, {}, html(p, f"{n}博物館：票價", f"{n}博物館", ld={"@type": "Article", "dateModified": "2026-12-27"})) for p, n in (("/s/1", "乙式"), ("/s/2", "丙級"), ("/s/3", "丁類"))}})),
]


def main():
    bad = []

    def ok(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  -> {detail}"))
        if not cond:
            bad.append(name)

    print("a sound site")
    res = run(facts=[("平日兒童票 300 元", None)])
    ok("no findings", not res["findings"], [(f["check"], f["seen"]) for f in res["findings"]])
    ok("what needs a person stays unchecked", {"manual.gsc-genai", "manual.cdn-bots"} <= {u["check"] for u in res["unchecked"]} and not {"manual.gsc-genai"} & set(res["passed"]))
    ok("a fact nobody named is unchecked, not passed", "html.facts" in {u["check"] for u in run()["unchecked"]})

    print("one thing broken at a time")
    for name, cid, sev, kw in CASES:
        got = failed(run(**kw))
        ok(f"{cid}: {name}", cid in got and got[cid]["severity"] == sev, {k: v["severity"] for k, v in got.items()})
    auto = {c["id"] for c in K.load_json(ROOT / "assets/checks.json")["checks"] if c["auto"]}
    ok("every automated check has a broken case", auto - {c[1] for c in CASES} == {"links.reachable"}, auto - {c[1] for c in CASES})

    print("not knowing is not passing")
    res = run(pages=change("/s/1", (403, {}, "go away")))
    ok("a refusal is unchecked, neither passed nor failed", "fetch.status" not in failed(res) and "fetch.status" not in res["passed"])
    ok("and the first line says so", "還不能確定" in check.verdict(res, {}), check.verdict(res, {}))
    res = run(pages=robots("User-agent: OAI-SearchBot\nDisallow: /" + SM))
    ok("a blocker owns the first line", check.verdict(res, {}).startswith("資格沒過"))
    res = run()
    text = check.report(res, None, K.load_claims(), {}, None, tempfile.gettempdir() + "/none", confirmed={"manual.gsc-genai": {"reason": "後台顯示納入", "at": "2026-12-01"}, "manual.cdn-bots": {"reason": "舊紀錄", "at": "2026-06-01"}})
    ok("what a person confirmed is listed apart, and lapses", "後台顯示納入" in text.split("## 沒有檢查到")[0] and "舊紀錄" not in text and "manual.gsc-genai" not in res["passed"])
    res = run(pages=robots("User-agent: OAI-SearchBot\nDisallow: /" + SM))
    ok("recording it as intended doesn't clear it", check.verdict(res, {"robots.search-bots": {"reason": "x"}}).startswith("資格沒過"))
    many = site()
    many["/robots.txt"] = (200, {"content-type": "text/plain"}, "User-agent: *\nDisallow: /")
    for p in ("/s/1", "/s/2"):
        many[p] = (200, {}, html("/", head='<meta name="robots" content="noindex,nosnippet,noarchive">', ld="{", h1="Hi"))
    res = run(pages=many)
    text = check.report(res, None, K.load_claims(), {}, None, tempfile.gettempdir() + "/none")
    blockers = [f for f in res["findings"] if f["severity"] == "blocker"]
    ok("all blockers are listed, however many", len(blockers) > 5 and text.split("## 沒有檢查到")[0].count("[資格]") == len(blockers), len(blockers))
    old = {"at": "2026-12-01", "keys": [["html.facts", "server-html"], ["sd.valid", "sd-visible"]]}
    diff = "\n".join(check.compare(run(), old))
    ok("a problem not looked at again isn't called fixed", "不能當成修好：html.facts" in diff and "sd.valid" in diff.split("不能當成修好")[0], diff)

    old = {"at": "2026-12-01", "keys": [["title.present", "title-h1"]], "targets": [O + "/", O + "/s/9"], "where": {"title.present": [O + "/s/9"]}}
    diff = "\n".join(check.compare(run(), old))
    ok("a problem on a page left out this time isn't called fixed", "不能當成修好：title.present" in diff and "少了" not in diff, diff)
    class Lang(Fake):
        def get(self, url, headers=None):
            r = super().get(url, headers)
            if url.startswith("http://example.com"):
                r.chain = [(301, "http://example.com/", O + "/"), (302, O + "/", O + "/en/")]
            if "www." in url:
                r = check.Resp(url, error="連不上：403 Forbidden")
            return r
    a = check.Audit(Lang(site()), [O + "/"], K.load_claims(), ())
    res = a.run()
    ok("a language redirect on the real host isn't a host problem, and a refused variant is listed", "hosts.single" not in failed(res) and "hosts.single" in {u["check"] for u in res["unchecked"]})

    print("evidence decides how loud a check is")
    for level, want in (("supported", "should"), ("hint", "info"), ("refuted", None)):
        claims = K.load_claims()
        claims["real-404"]["level"] = level
        got = failed(run(pages=change("*", html()), claims=claims)).get("notfound.status", {}).get("severity")
        ok(f"soft 404 when its claim is only {level}: {want}", got == want, got)
    os.environ["SEO_GEO_TODAY"] = "2027-03-02"
    got = failed(run(pages=change("/s/1", html("/s/1", head='<meta name="robots" content="noarchive">'))))
    ok("noarchive stops counting on the day Bing drops it", "snippet.limits" not in got)
    os.environ["SEO_GEO_TODAY"] = "2026-12-28"

    print("robots.txt matching")
    r = check.Robots("User-agent: a\nCrawl-delay: 5\nUser-agent: b\nDisallow: /x\nAllow: /x/y$\n\nUser-agent: *\nDisallow: /\n")
    for agent, path, want in (("a", "/x/1", False), ("b", "/x/y", True), ("b", "/x/yz", False), ("b", "/z", True), ("c", "/z", False)):
        ok(f"{agent} {path}", r.allowed(agent, O + path)[0] == want)
    ok("Chinese paths match in either spelling", not check.Robots("User-agent: *\nDisallow: /清單/").allowed("a", O + "/%E6%B8%85%E5%96%AE/1")[0])

    print("through a real server, a folder and saved responses")
    pages = {k: (s, h, b.replace(O, "http://127.0.0.1:PORT") if isinstance(b, str) else b) for k, (s, h, b) in site().items()}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            s, h, b = pages.get(self.path.split("?")[0], (404, {}, "none"))
            if self.headers.get("If-None-Match"):
                s, b = 304, ""
            self.send_response(s)
            for k, v in {"content-type": "text/html; charset=utf-8", "etag": '"1"', **h}.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b.replace("PORT", str(self.server.server_port)).encode())

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    env = {**os.environ, "no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"}
    with tempfile.TemporaryDirectory() as tmp:
        def cli(*args):
            return subprocess.run([sys.executable, str(ROOT / "scripts/check.py"), "--home", tmp + "/home", *args], capture_output=True, text=True, env=env)
        p = cli(base + "/", base + "/s/1", "--delay", "0", "--json", tmp + "/r.json")
        d = json.loads(Path(tmp, "r.json").read_text())
        ok("live run is clean, exit code 0", p.returncode == 0 and not d["findings"], p.stdout[:600] + p.stderr[-600:])
        ok("304 was really asked for", "http.validators" in d["passed"])
        pages["/s/1"] = (200, {}, pages["/s/1"][2].replace("</title>", '</title><meta name="robots" content="noindex">'))
        p = cli(base + "/", base + "/s/1", "--delay", "0")
        ok("a regression shows against the last run, exit code 2", p.returncode == 2 and "多出" in p.stdout, p.stdout[:900])
        srv.shutdown()
        out = Path(tmp, "out/s")
        out.mkdir(parents=True)
        for k, (_, _, b) in site().items():
            name = {"/": "index.html"}.get(k, k.strip("/") + ("" if "." in k else ".html"))
            Path(tmp, "out", name).write_text(b, encoding="utf-8")
        p = cli("--dir", tmp + "/out", "--as", O, "/", "/s/1", "--json", tmp + "/r.json")
        d = json.loads(Path(tmp, "r.json").read_text())
        ok("a folder of built files: clean, status codes stay unknown", not d["findings"] and "notfound.status" in {u["check"] for u in d["unchecked"]}, p.stdout[:900] + p.stderr[-300:])
        cap = Path(tmp, "cap")
        cap.mkdir()
        for i, (k, (s, h, b)) in enumerate(site().items()):
            (cap / f"{i}.json").write_text(json.dumps({"url": O + k, "status": s, "headers": {"content-type": "text/html", "etag": "1", **h}, "text": b}), encoding="utf-8")
        p = cli("--capture", str(cap), O + "/", O + "/s/1", "--json", tmp + "/r.json")
        d = json.loads(Path(tmp, "r.json").read_text())
        ok("saved responses: clean, what wasn't saved is unchecked", not d["findings"] and "notfound.status" in {u["check"] for u in d["unchecked"]}, p.stdout[:900] + p.stderr[-300:])
    print(f"\n{'ALL PASSED' if not bad else str(len(bad)) + ' FAILED: ' + '; '.join(bad)}")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
