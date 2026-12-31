#!/usr/bin/env python3
"""Check that every data source still answers and parses. Run when a script returns nothing odd.

  selftest.py          bypasses the cache; about 10 requests
"""
import os, subprocess, sys
from pathlib import Path

os.environ["PRODUCT_OPPORTUNITY_FRESH"] = "1"
HERE = Path(__file__).resolve().parent
CHECKS = [
    ("WordPress search", ["scan.py", "wp", "search", "invoice", "--n", "3", "--json"], '"users"'),
    ("WordPress closed plugin", ["scan.py", "wp", "plugin", "display-widgets", "--json"], '"closed": true'),
    ("Firefox add-ons", ["scan.py", "amo", "search", "tab manager", "--n", "3", "--json"], '"users"'),
    ("App Store", ["scan.py", "appstore", "search", "invoice", "--platform", "ios", "--n", "3", "--json"], '"ratings"'),
    ("Chrome Web Store", ["scan.py", "cws", "item", "cnkdjjdmfiffagllbiiilooaoofcoeff", "--json"], '"users": '),
    ("Shopify category", ["scan.py", "shopify", "category", "orders-and-shipping-orders", "--n", "2", "--json"], '"ratings": '),
    ("Shopify reviews", ["reviews.py", "shopify", "sufio", "--themes-only"], "fetched"),
    ("Firefox reviews", ["reviews.py", "amo", "tab-session-manager", "--themes-only"], "fetched"),
    ("Autocomplete", ["suggest.py", "font manager", "--no-modifiers"], "- "),
]
failed = 0
for name, cmd, expect in CHECKS:
    try:
        out = subprocess.run([sys.executable, str(HERE / cmd[0]), *cmd[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        ok = out.returncode == 0 and expect in out.stdout
        detail = "" if ok else (out.stderr.strip().splitlines() or ["no expected output"])[-1][:120]
    except subprocess.TimeoutExpired:
        ok, detail = False, "timeout"
    failed += not ok
    print(f"{'OK  ' if ok else 'FAIL'} {name} {detail}")
print("all sources OK" if not failed else f"{failed} source(s) failed: use web search for those until the parser is fixed")
sys.exit(1 if failed else 0)
