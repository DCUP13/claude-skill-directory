#!/usr/bin/env python3
"""Collect search autocomplete suggestions: what people actually type around a task or competitor.

Usage:
  suggest.py "notion alternative"                   base query + common modifiers
  suggest.py "invoice template" --az                 also append a..z (about 30 requests, cached 7 days)
  suggest.py "gestor de fuentes" --hl es --gl mx     another language and country
  suggest.py "tab manager" --yt                      YouTube suggestions (how-to demand)

Output: unique suggestions, most specific first. Suggestions show that people search for a phrase,
not how many; treat them as relative demand and as buyer vocabulary for listings and landing pages.
"""
import argparse, json, string, urllib.error
from common import fetch, q, die

MODIFIERS = ["", " for", " vs", " alternative", " free", " app", " plugin", " extension", " template",
             " mac", " windows", " shopify", " wordpress", " chrome", " how to", " best", " cheap", " without"]


def suggestions(query, hl, gl, yt):
    ds = "&ds=yt" if yt else ""
    body = fetch(f"https://suggestqueries.google.com/complete/search?client=firefox&hl={hl}&gl={gl}{ds}&q={q(query)}", delay=0.5)
    try:
        return json.loads(body)[1]
    except (ValueError, IndexError):
        return []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query")
    ap.add_argument("--az", action="store_true")
    ap.add_argument("--hl", default="en")
    ap.add_argument("--gl", default="us")
    ap.add_argument("--yt", action="store_true")
    ap.add_argument("--no-modifiers", action="store_true")
    a = ap.parse_args()

    seeds = [a.query] if a.no_modifiers else [a.query + m for m in MODIFIERS]
    if a.az:
        seeds += [f"{a.query} {c}" for c in string.ascii_lowercase]
    seen = []
    for s in seeds:
        for sug in suggestions(s, a.hl, a.gl, a.yt):
            if sug not in seen and sug.strip().lower() != a.query.strip().lower():
                seen.append(sug)
    seen.sort(key=lambda x: (-len(x.split()), x))
    print(f"{len(seen)} unique suggestions for '{a.query}' ({a.hl}-{a.gl}{', youtube' if a.yt else ''})")
    for s in seen:
        print("- " + s)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError as e:
        die(f"network error: {e}")
