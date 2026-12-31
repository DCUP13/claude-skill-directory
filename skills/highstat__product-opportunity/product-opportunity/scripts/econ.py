#!/usr/bin/env python3
"""Unit economics: how many sales, subscribers, and visitors reach an income goal.

Usage:
  econ.py --price 29 --model one-time --goal 1000
  econ.py --price 9 --model sub --goal 1000 --churn 6
  econ.py --price 49 --model one-time --goal 2000 --store-cut 30          (marketplace revenue share)
  econ.py --price 12 --model sub --goal 1500 --fee-pct 5 --fee-fixed 0.5 --conv 1.5

Flags:
  --goal        net income per month you want (USD)
  --fee-pct     payment provider percentage (default 5; check the provider's current pricing page)
  --fee-fixed   fixed fee per transaction (default 0.5)
  --store-cut   marketplace revenue share in percent, applied before provider fees (default 0)
  --churn       monthly subscriber churn in percent (default 6)
  --conv        visitor-to-paid conversion in percent (default 2)
  --refunds     refund rate in percent (default 3)

All defaults are assumptions to replace with verified numbers. The output says which they are.
"""
import argparse, math


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--price", type=float, required=True)
    ap.add_argument("--model", choices=["one-time", "sub"], required=True)
    ap.add_argument("--goal", type=float, required=True)
    ap.add_argument("--fee-pct", type=float, default=5.0)
    ap.add_argument("--fee-fixed", type=float, default=0.5)
    ap.add_argument("--store-cut", type=float, default=0.0)
    ap.add_argument("--churn", type=float, default=6.0)
    ap.add_argument("--conv", type=float, default=2.0)
    ap.add_argument("--refunds", type=float, default=3.0)
    a = ap.parse_args()

    after_store = a.price * (1 - a.store_cut / 100)
    net = (after_store * (1 - a.fee_pct / 100) - a.fee_fixed) * (1 - a.refunds / 100)
    if net <= 0:
        print("net per sale is <= 0: raise the price or pick a cheaper channel")
        return
    print(f"price ${a.price:.2f} -> net ${net:.2f} per {'sale' if a.model == 'one-time' else 'subscriber-month'}"
          f" (store cut {a.store_cut:g}%, fees {a.fee_pct:g}% + ${a.fee_fixed:g}, refunds {a.refunds:g}%)")
    if a.model == "one-time":
        sales = math.ceil(a.goal / net)
        visitors = math.ceil(sales / (a.conv / 100))
        print(f"sales per month for ${a.goal:,.0f}: {sales}  (~{sales / 30:.1f} per day)")
        print(f"visitors per month at {a.conv:g}% conversion: {visitors:,}  (~{visitors / 30:,.0f} per day)")
        print("one-time sales do not accumulate: this many new buyers are needed every month")
    else:
        subs = math.ceil(a.goal / net)
        new_per_month = math.ceil(subs * a.churn / 100)
        visitors = math.ceil(new_per_month / (a.conv / 100))
        print(f"active subscribers for ${a.goal:,.0f}/month: {subs}")
        print(f"new subscribers per month to hold that level at {a.churn:g}% churn: {new_per_month}"
              f"  (visitors needed at {a.conv:g}%: {visitors:,}/month)")
        for adds in (10, 25, 50):
            if adds <= subs * a.churn / 100:
                print(f"  at {adds} new/month the base plateaus at ~{int(adds / (a.churn / 100))} subscribers, below the goal")
                continue
            n, months = 0.0, 0
            while n < subs and months < 120:
                n = n * (1 - a.churn / 100) + adds
                months += 1
            print(f"  at {adds} new/month: ~{months} months to reach {subs}")
    print("assumptions: conversion, churn, refunds and fees are defaults unless you passed verified values")


if __name__ == "__main__":
    main()
