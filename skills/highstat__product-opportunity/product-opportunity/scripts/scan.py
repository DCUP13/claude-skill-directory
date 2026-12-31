#!/usr/bin/env python3
"""Scan marketplaces for demand signals: installs, ratings, last update, price.

Usage:
  scan.py wp search "invoice" [--n 30]          WordPress.org plugins (official API)
  scan.py wp plugin <slug>                       one plugin; reports closed plugins
  scan.py amo search "tab manager"               Firefox add-ons (official API)
  scan.py appstore search "font manager" [--platform mac|ios] [--country us]
  scan.py cws item <extension-id> [<id> ...]     Chrome Web Store listing pages (find IDs with web search:
                                                 site:chromewebstore.google.com "<task>")
  scan.py shopify category <category-slug>       Shopify App Store category page
  scan.py shopify app <handle>

Common flags:
  --abandoned          keep only listings with real demand and signs of neglect
  --min-users N        demand threshold for --abandoned (default 5000; reviews count for app stores)
  --stale-days N       no update for this many days counts as stale (default 730)
  --json               JSON output instead of a compact table
  --fresh              ignore the 7-day cache

Flags in the output: STALE (no update for stale-days), LOWRATE (rating < 3.5 with 20+ ratings),
CLOSED (removed from the directory), NEW (first released within 2 years).

Limits: Apple's API returns 0 ratings for most Mac apps; open the listing for finalists.
Chrome Web Store has no public API and its robots.txt disallows search pages, so pass extension IDs found
with web search. Listing pages are parsed from HTML and may break if the layout changes.
Shopify search is client-rendered, so scan by category (apps.shopify.com/categories/<slug>) or app handle.
Shopify shows no last-update date; use age_days (launch) and recent reviews instead.
"""
import argparse, html, json, re, sys, urllib.error
from common import fetch, fetch_json, q, strip_tags, parse_count, days_since, emit, die

COLS = ["source", "name", "users", "rating", "ratings", "updated_days", "age_days", "price", "flags", "id"]


def flag(row, stale_days):
    f = []
    if row.get("closed"):
        f.append("CLOSED")
    if row.get("updated_days") is not None and row["updated_days"] > stale_days:
        f.append("STALE")
    r, n = row.get("rating"), row.get("ratings") or 0
    if r not in (None, "") and n >= 20 and float(r) < 3.5:
        f.append("LOWRATE")
    if row.get("age_days") is not None and row["age_days"] < 730:
        f.append("NEW")
    row["flags"] = ",".join(f)
    return row


# ---------- WordPress.org ----------
def wp_search(term, n):
    url = ("https://api.wordpress.org/plugins/info/1.2/?action=query_plugins"
           f"&request[search]={q(term)}&request[per_page]={n}"
           "&request[fields][description]=0&request[fields][sections]=0&request[fields][icons]=0"
           "&request[fields][banners]=0&request[fields][screenshots]=0&request[fields][contributors]=0"
           "&request[fields][versions]=0&request[fields][tags]=0")
    d = fetch_json(url)
    out = []
    for p in d.get("plugins", []):
        out.append({
            "source": "wp", "name": html.unescape(p.get("name", "")), "id": p.get("slug"),
            "users": p.get("active_installs"), "rating": round(p.get("rating", 0) / 20, 2) if p.get("num_ratings") else None,
            "ratings": p.get("num_ratings"), "updated_days": days_since(p.get("last_updated")),
            "age_days": days_since(p.get("added")), "price": "free (.org)",
            "url": f"https://wordpress.org/plugins/{p.get('slug')}/",
            "support_open": (p.get("support_threads", 0) - p.get("support_threads_resolved", 0)),
        })
    return out


def wp_plugin(slug):
    url = ("https://api.wordpress.org/plugins/info/1.2/?action=plugin_information"
           f"&request[slug]={q(slug)}&request[fields][sections]=0")
    p = fetch_json(url)
    if p.get("closed"):
        return [{"source": "wp", "name": html.unescape(p.get("name", "")), "id": slug, "closed": True, "users": None,
                 "updated_days": days_since(p.get("closed_date")), "price": "",
                 "note": f"closed {p.get('closed_date')} ({p.get('reason_text')})",
                 "url": f"https://wordpress.org/plugins/{slug}/"}]
    if p.get("error"):
        die(f"wp: {p['error']}")
    return [{"source": "wp", "name": html.unescape(p.get("name", "")), "id": slug, "users": p.get("active_installs"),
             "rating": round(p.get("rating", 0) / 20, 2) if p.get("num_ratings") else None,
             "ratings": p.get("num_ratings"), "updated_days": days_since(p.get("last_updated")),
             "age_days": days_since(p.get("added")), "price": "free (.org)", "tested": p.get("tested"),
             "url": f"https://wordpress.org/plugins/{slug}/"}]


# ---------- Firefox add-ons ----------
def amo_search(term, n):
    d = fetch_json(f"https://addons.mozilla.org/api/v5/addons/search/?q={q(term)}&page_size={n}&app=firefox&lang=en-US")
    out = []
    for a in d.get("results", []):
        name = a.get("name") or {}
        name = name.get("en-US") or next(iter(name.values()), "") if isinstance(name, dict) else name
        rt = a.get("ratings") or {}
        out.append({
            "source": "amo", "name": name, "id": a.get("slug"), "users": a.get("average_daily_users"),
            "rating": round(rt["average"], 2) if rt.get("average") else None, "ratings": rt.get("count"),
            "updated_days": days_since(a.get("last_updated")), "age_days": days_since(a.get("created")),
            "price": "free", "url": a.get("url"), "numeric_id": a.get("id"),
        })
    return out


# ---------- Apple App Store ----------
def appstore_search(term, n, platform, country):
    entity = "macSoftware" if platform == "mac" else "software"
    d = fetch_json(f"https://itunes.apple.com/search?term={q(term)}&entity={entity}&limit={n}&country={country}")
    out = []
    for r in d.get("results", []):
        out.append({
            "source": f"appstore-{platform}", "name": r.get("trackName"), "id": r.get("trackId"),
            "users": None, "rating": round(r.get("averageUserRating") or 0, 2) or None,
            "ratings": r.get("userRatingCount"), "updated_days": days_since(r.get("currentVersionReleaseDate")),
            "age_days": days_since(r.get("releaseDate")), "price": r.get("formattedPrice"),
            "url": r.get("trackViewUrl", "").split("?")[0], "seller": r.get("sellerName"),
        })
    return out


# ---------- Chrome Web Store ----------
def cws_item(ext_id):
    if not re.fullmatch(r"[a-p]{32}", ext_id):
        die(f"not a Chrome extension ID: {ext_id}")
    page = fetch(f"https://chromewebstore.google.com/detail/x/{ext_id}?hl=en")
    t = strip_tags(page)
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    name = html.unescape(title.group(1).replace(" - Chrome Web Store", "").strip()) if title else ext_id
    users = re.search(r"\|([\d,.]+[KM]?\+?) users\|", t)
    rating = re.search(r"\|([\d.]+) out of 5\|([\d,.]+[KM]?) ratings?\|", t)
    updated = re.search(r"\|Updated\|([A-Z][a-z]+ \d{1,2}, \d{4})\|", t)
    return {"source": "cws", "name": name, "id": ext_id,
            "users": parse_count(users.group(1)) if users else None,
            "rating": float(rating.group(1)) if rating else None,
            "ratings": parse_count(rating.group(2)) if rating else None,
            "updated_days": days_since(updated.group(1)) if updated else None,
            "price": "?", "url": f"https://chromewebstore.google.com/detail/{ext_id}"}


# ---------- Shopify App Store ----------
def shopify_app(handle):
    page = fetch(f"https://apps.shopify.com/{q(handle)}")
    name, rating, count = handle, None, None
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            d = json.loads(m)
        except ValueError:
            continue
        if d.get("@type") == "SoftwareApplication":
            name = d.get("name", handle)
            ag = d.get("aggregateRating") or {}
            rating, count = ag.get("ratingValue"), ag.get("ratingCount")
    t = strip_tags(page)
    launched = re.search(r"\|Launched\|\s*([A-Z][a-z]+ \d{1,2}, \d{4})", t)
    price = re.search(r"\|(Free plan available|Free to install|Free trial available|From \$[\d.,]+/month|\$[\d.,]+/month|Free)\|", t)
    return {"source": "shopify", "name": name, "id": handle, "users": None, "rating": rating,
            "ratings": count, "updated_days": None,
            "age_days": days_since(launched.group(1)) if launched else None,
            "price": price.group(1) if price else "?", "url": f"https://apps.shopify.com/{handle}"}


def shopify_category(slug, n):
    page = fetch(f"https://apps.shopify.com/categories/{q(slug)}")
    handles = list(dict.fromkeys(re.findall(r'data-app-card-handle-value="([^"]+)"', page)))[:n]
    if not handles:
        die("shopify: no apps found; check the category slug in the URL apps.shopify.com/categories/<slug>")
    return [shopify_app(h) for h in handles]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", choices=["wp", "amo", "appstore", "cws", "shopify"])
    ap.add_argument("action")
    ap.add_argument("term", nargs="+", help="search term, slug, handle, or one or more IDs")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--platform", choices=["mac", "ios"], default="mac")
    ap.add_argument("--country", default="us")
    ap.add_argument("--abandoned", action="store_true")
    ap.add_argument("--min-users", type=int, default=5000)
    ap.add_argument("--stale-days", type=int, default=730)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    if a.fresh:
        import os
        os.environ["PRODUCT_OPPORTUNITY_FRESH"] = "1"

    s, act = a.source, a.action
    term = " ".join(a.term)
    if s == "wp":
        rows = wp_search(term, a.n) if act == "search" else [r for slug in a.term for r in wp_plugin(slug)]
    elif s == "amo":
        rows = amo_search(term, a.n)
    elif s == "appstore":
        rows = appstore_search(term, a.n, a.platform, a.country)
    elif s == "cws":
        if act != "item":
            die("cws supports only 'item <id> [<id> ...]': robots.txt disallows search pages")
        rows = [cws_item(i) for i in a.term]
    else:
        rows = shopify_category(term, a.n) if act == "category" else [shopify_app(h) for h in a.term]

    rows = [flag(r, a.stale_days) for r in rows]
    if a.abandoned:
        def demand(r):
            return (r.get("users") or 0) >= a.min_users or (r.get("users") is None and (r.get("ratings") or 0) >= max(50, a.min_users // 100))
        rows = [r for r in rows if r.get("closed") or (demand(r) and ("STALE" in r["flags"] or "LOWRATE" in r["flags"]))]
    cols = COLS + (["url"] if a.json is False and len(rows) <= 5 else [])
    emit(rows, cols, a.json)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError as e:
        die(f"network error: {e}. The site may block scripts or have changed; fall back to web search.")
