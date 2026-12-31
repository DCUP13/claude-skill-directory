#!/usr/bin/env python3
"""Mine low-star reviews of a competitor and group the complaints into wedge themes.

Usage:
  reviews.py wp <plugin-slug>                 WordPress.org reviews feed (latest reviews)
  reviews.py amo <addon-slug-or-id>           Firefox add-on ratings API
  reviews.py appstore <app-id> [--country us] App Store reviews feed (iOS; Mac often empty)
  reviews.py shopify <app-handle>             Shopify App Store reviews pages

Flags:
  --max-stars N   keep reviews with this many stars or fewer (default 3)
  --n N           how many reviews to show (default 25)
  --themes-only   print only the theme counts (cheapest)
  --json

Output: theme counts first (the wedge candidates), then short review excerpts with dates.
Chrome Web Store reviews are not supported (no public endpoint); read a few by hand, or use the Firefox
listing of the same product.
"""
import argparse, html, json, re, sys, urllib.error
from collections import Counter
from common import fetch, fetch_json, q, strip_tags, emit, die, short

THEMES = {
    "price": r"price|pric(e|ing)|expensive|overpriced|cost|subscription|pay(wall)?|money|refund|charged|billing|fee",
    "bugs": r"bug|crash|broken|doesn'?t work|not working|stopped working|error|glitch|fail|freez",
    "support": r"support|no (reply|response|answer)|ignored|customer service|contact",
    "abandoned": r"no update|not updated|abandon|dead|outdated|old version|deprecated|manifest v?3|mv3",
    "missing": r"missing|lack|wish|would be nice|need(s)? (a|an|to)|no option|can'?t (find|export|import)|doesn'?t (support|have)",
    "slow": r"slow|lag|heavy|performance|memory|cpu|battery",
    "ux": r"confus|complicated|hard to use|not intuitive|clunky|ugly|interface|ui\b|ux\b",
    "privacy": r"privacy|tracking|track(s|ed)? |data|spy|permission|malware|adware",
    "ads": r"\bads?\b|advert|popup|pop-up|spam",
    "sync": r"sync|lost (my|all)|data loss|deleted|backup|disappear",
    "language": r"language|translat|locali[sz]|russian|turkish|german|spanish|french|arabic",
}


def theme_counts(reviews):
    c = Counter()
    for r in reviews:
        text = (r.get("title", "") + " " + r.get("text", "")).lower()
        for name, pat in THEMES.items():
            if re.search(pat, text):
                c[name] += 1
    return c


def wp_reviews(slug):
    feed = fetch(f"https://wordpress.org/support/plugin/{q(slug)}/reviews/feed/")
    out = []
    for item in re.findall(r"<item>(.*?)</item>", feed, re.S):
        title = html.unescape(re.search(r"<title>(.*?)</title>", item, re.S).group(1)).strip()
        stars = re.search(r"\((\d) stars?\)\s*$", title)
        desc = re.search(r"<description>(.*?)</description>", item, re.S)
        date = re.search(r"<pubDate>(.*?)</pubDate>", item)
        text = strip_tags(html.unescape(desc.group(1).replace("<![CDATA[", "").replace("]]>", ""))) if desc else ""
        out.append({"stars": int(stars.group(1)) if stars else None,
                    "title": re.sub(r"\s*\(\d stars?\)\s*$", "", title),
                    "text": text.replace("|", " ").strip(), "date": date.group(1)[5:16] if date else ""})
    return out


def amo_reviews(addon, max_stars, n):
    out = []
    for score in range(1, max_stars + 1):
        d = fetch_json(f"https://addons.mozilla.org/api/v5/ratings/rating/?addon={q(str(addon))}&score={score}&page_size={n}")
        for r in d.get("results", []):
            out.append({"stars": r.get("score"), "title": "", "text": (r.get("body") or "").strip(),
                        "date": (r.get("created") or "")[:10]})
    return sorted(out, key=lambda r: r["date"], reverse=True)


def appstore_reviews(app_id, country):
    out = []
    for page in (1, 2):
        try:
            d = fetch_json(f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={q(str(app_id))}/sortby=mostrecent/json")
        except (urllib.error.HTTPError, ValueError):
            break
        entries = d.get("feed", {}).get("entry", [])
        if isinstance(entries, dict):
            entries = [entries]
        for e in entries:
            if "im:rating" not in e:
                continue
            out.append({"stars": int(e["im:rating"]["label"]), "title": e.get("title", {}).get("label", ""),
                        "text": e.get("content", {}).get("label", ""), "date": e.get("updated", {}).get("label", "")[:10]})
    return out


def shopify_reviews(handle, max_stars):
    stars = "".join(f"&ratings%5B%5D={s}" for s in range(1, max_stars + 1))
    out = []
    for page in (1, 2):
        p = fetch(f"https://apps.shopify.com/{q(handle)}/reviews?sort_by=newest{stars}&page={page}")
        blocks = p.split('data-merchant-review=""')[1:]
        if not blocks:
            break
        for b in blocks:
            star = re.search(r'aria-label="(\d) out of 5 stars"', b)
            t = strip_tags(b.split("data-merchant-review")[0])
            date = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})", t)
            body = t.split(date.group(1), 1)[1] if date else t
            body = re.split(r"\|Show more\||\|Show less\|", body)[0].replace("|", " ").strip()
            out.append({"stars": int(star.group(1)) if star else None, "title": "", "text": body,
                        "date": date.group(1) if date else ""})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", choices=["wp", "amo", "appstore", "shopify"])
    ap.add_argument("id")
    ap.add_argument("--max-stars", type=int, default=3)
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--country", default="us")
    ap.add_argument("--themes-only", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.source == "wp":
        rows = wp_reviews(a.id)
    elif a.source == "amo":
        rows = amo_reviews(a.id, a.max_stars, a.n)
    elif a.source == "appstore":
        rows = appstore_reviews(a.id, a.country)
    else:
        rows = shopify_reviews(a.id, a.max_stars)
    total = len(rows)
    rows = [r for r in rows if r["stars"] is not None and r["stars"] <= a.max_stars]
    themes = theme_counts(rows)
    if a.json:
        print(json.dumps({"fetched": total, "low_star": len(rows), "themes": themes, "reviews": rows[: a.n]}, ensure_ascii=False, indent=1))
        return
    print(f"fetched {total} reviews, {len(rows)} with <= {a.max_stars} stars")
    print("themes: " + (", ".join(f"{k}={v}" for k, v in themes.most_common()) or "(none matched)"))
    if a.source == "wp" and total:
        print("note: the WordPress feed holds only the latest reviews; low-star share is a recent sample")
    if not a.themes_only:
        for r in rows[: a.n]:
            print(f"- {r['date']} {r['stars']}★ {short((r['title'] + ' — ' if r['title'] else '') + r['text'], 220)}")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError as e:
        die(f"network error: {e}. Fall back to reading reviews in a browser or via web search.")
