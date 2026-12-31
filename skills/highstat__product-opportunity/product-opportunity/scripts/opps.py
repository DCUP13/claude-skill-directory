#!/usr/bin/env python3
"""Opportunity database, experiment log, and watchlist for product-opportunity.

Data lives in ~/.product-opportunity (override with PRODUCT_OPPORTUNITY_DATA).

Opportunities (opportunities.csv):
  opps.py add --niche "..." --form app --source "abandoned-demand" --signal URL [--buyer ..] [--market ..]
              [--grade A|B|C] [--status signal] [--note ..]
  opps.py set <id> [--status S] [--reason ..] [--revisit ..] [--watch-trigger ..] [--note ..]
              [--scores money,wedge,channel,build,payout,speed]  (six numbers 1-5)
  opps.py list [--status S[,S]] [--top N] [--all]
  opps.py exclusions        compact list of everything already explored (read this before generating)
  opps.py stats

  statuses: signal, shortlist, deep, recommended, testing, rejected, watch, won

Experiments (experiments.csv):
  opps.py exp-add <opp-id> --test "..." --metric "..." --threshold "..." --ends YYYY-MM-DD [--cost ..]
  opps.py exp-log <exp-id> --result "..." --decision pass|weak|fail [--learned ..]
  opps.py exp-list [--open]

Start-of-run check (run this first, from any directory):
  opps.py status            skill and data paths, run-state checkpoint, profile gaps, due experiments, watch triggers
  opps.py due               only the due experiments and watch triggers

Every write takes a file lock, so parallel agents can add rows at the same time.
"""
import argparse, sys
from datetime import date
from common import data_dir, locked, read_csv, write_csv, print_table, die, short

DATA = data_dir()
OPPS = DATA / "opportunities.csv"
EXPS = DATA / "experiments.csv"
OPP_FIELDS = ["id", "date", "niche", "form", "buyer", "market", "source", "signal", "grade", "status",
              "reason", "revisit", "watch_trigger", "money", "wedge", "channel", "build", "payout", "speed",
              "total", "note"]
EXP_FIELDS = ["id", "opp_id", "started", "ends", "test", "metric", "threshold", "cost", "result",
              "decision", "learned", "closed"]
STATUSES = {"signal", "shortlist", "deep", "recommended", "testing", "rejected", "watch", "won"}
SCORE_KEYS = ["money", "wedge", "channel", "build", "payout", "speed"]


def next_id(rows, prefix):
    nums = [int(r["id"][len(prefix):]) for r in rows if r.get("id", "").startswith(prefix) and r["id"][len(prefix):].isdigit()]
    return f"{prefix}{(max(nums) + 1) if nums else 1}"


def cmd_add(a):
    if a.status and a.status not in STATUSES:
        die(f"status must be one of {sorted(STATUSES)}")
    with locked(OPPS):
        rows = read_csv(OPPS)
        dup = [r for r in rows if r["niche"].strip().lower() == a.niche.strip().lower()]
        if dup:
            print(f"exists: {dup[0]['id']} ({dup[0]['status']}) {dup[0]['niche']}")
            return
        r = {k: "" for k in OPP_FIELDS}
        r.update(id=next_id(rows, "o"), date=date.today().isoformat(), niche=a.niche, form=a.form or "",
                 buyer=a.buyer or "", market=a.market or "", source=a.source or "", signal=a.signal or "",
                 grade=a.grade or "C", status=a.status or "signal", note=a.note or "")
        rows.append(r)
        write_csv(OPPS, rows, OPP_FIELDS)
    print(f"added {r['id']}")


def cmd_set(a):
    with locked(OPPS):
        rows = read_csv(OPPS)
        r = next((x for x in rows if x["id"] == a.id), None)
        if not r:
            die(f"no opportunity {a.id}")
        if a.status:
            if a.status not in STATUSES:
                die(f"status must be one of {sorted(STATUSES)}")
            r["status"] = a.status
        for k in ("reason", "revisit", "note", "grade"):
            v = getattr(a, k)
            if v is not None:
                r[k] = v
        if a.watch_trigger is not None:
            r["watch_trigger"] = a.watch_trigger
        if a.scores:
            vals = [int(x) for x in a.scores.split(",")]
            if len(vals) != 6 or not all(1 <= v <= 5 for v in vals):
                die("--scores needs six numbers 1-5: money,wedge,channel,build,payout,speed")
            r.update(dict(zip(SCORE_KEYS, map(str, vals))))
            r["total"] = str(sum(vals))
        write_csv(OPPS, rows, OPP_FIELDS)
    print(f"updated {a.id}")


def cmd_list(a):
    rows = read_csv(OPPS)
    if a.status:
        want = set(a.status.split(","))
        rows = [r for r in rows if r["status"] in want]
    rows.sort(key=lambda r: -int(r["total"] or 0))
    if a.top:
        rows = rows[: a.top]
    cols = ["id", "status", "niche", "form", "grade", "total", "reason"] if not a.all else OPP_FIELDS
    print_table(rows, cols)


def cmd_exclusions(a):
    rows = read_csv(OPPS)
    if not rows:
        print("(nothing explored yet)")
        return
    for r in rows:
        if r["status"] in ("signal",):
            continue
        rv = f" | revisit: {r['revisit']}" if r["revisit"] else ""
        print(f"{r['id']} [{r['status']}] {short(r['niche'], 70)} — {short(r['reason'], 90)}{rv}")
    sig = sum(1 for r in rows if r["status"] == "signal")
    if sig:
        print(f"(+{sig} raw signals not yet evaluated; see: opps.py list --status signal)")


def cmd_stats(a):
    rows = read_csv(OPPS)
    from collections import Counter
    c = Counter(r["status"] for r in rows)
    print("opportunities: " + ", ".join(f"{k}={v}" for k, v in sorted(c.items())) if rows else "opportunities: 0")
    ex = read_csv(EXPS)
    print(f"experiments: {len(ex)} total, {sum(1 for e in ex if not e['closed'])} open")


def cmd_exp_add(a):
    with locked(EXPS):
        rows = read_csv(EXPS)
        r = {k: "" for k in EXP_FIELDS}
        r.update(id=next_id(rows, "e"), opp_id=a.opp_id, started=date.today().isoformat(), ends=a.ends,
                 test=a.test, metric=a.metric, threshold=a.threshold, cost=a.cost or "")
        rows.append(r)
        write_csv(EXPS, rows, EXP_FIELDS)
    with locked(OPPS):
        opps = read_csv(OPPS)
        for o in opps:
            if o["id"] == a.opp_id:
                o["status"] = "testing"
        write_csv(OPPS, opps, OPP_FIELDS)
    print(f"added {r['id']} for {a.opp_id}")


def cmd_exp_log(a):
    with locked(EXPS):
        rows = read_csv(EXPS)
        r = next((x for x in rows if x["id"] == a.id), None)
        if not r:
            die(f"no experiment {a.id}")
        r.update(result=a.result, decision=a.decision, learned=a.learned or "", closed=date.today().isoformat())
        write_csv(EXPS, rows, EXP_FIELDS)
    new_status = {"pass": "won", "fail": "rejected", "weak": "deep"}[a.decision]
    with locked(OPPS):
        opps = read_csv(OPPS)
        for o in opps:
            if o["id"] == r["opp_id"]:
                o["status"] = new_status
                if a.decision == "fail":
                    o["reason"] = f"test failed: {a.result}"
        write_csv(OPPS, opps, OPP_FIELDS)
    print(f"logged {a.id}: {a.decision} -> {r['opp_id']} is now {new_status}")


def cmd_exp_list(a):
    rows = read_csv(EXPS)
    if a.open:
        rows = [r for r in rows if not r["closed"]]
    print_table(rows, ["id", "opp_id", "ends", "test", "threshold", "result", "decision"])


def cmd_due(a):
    today = date.today().isoformat()
    exps = [e for e in read_csv(EXPS) if not e["closed"]]
    due = [e for e in exps if e["ends"] and e["ends"] <= today]
    running = [e for e in exps if e not in due]
    watch = [o for o in read_csv(OPPS) if o["status"] == "watch" and o["watch_trigger"]]
    if not (due or running or watch):
        print("nothing due")
        return
    for e in due:
        print(f"ASK FOR RESULTS: {e['id']} ({e['opp_id']}) ended {e['ends']}: {e['test']} | threshold: {e['threshold']}")
    for e in running:
        print(f"running: {e['id']} ({e['opp_id']}) until {e['ends']}")
    for o in watch:
        print(f"CHECK TRIGGER: {o['id']} {short(o['niche'], 60)} — trigger: {o['watch_trigger']}")


def cmd_status(a):
    from common import SKILL_DIR
    print(f"skill dir: {SKILL_DIR}")
    print(f"data dir:  {DATA}  (read and write founder-profile.md and run-state.md here)")
    prof = DATA / "founder-profile.md"
    if prof.exists():
        text = prof.read_text(encoding="utf-8")
        last = next((l for l in text.splitlines() if l.lower().startswith("last full interview")), "last full interview: ?")
        gaps = [l.split("|")[1].strip() for l in text.splitlines()
                if l.startswith("|") and l.count("|") >= 4 and any(w in l.split("|")[-2].lower() for w in ("unknown", "assumed"))]
        print(f"profile: {last}; unconfirmed fields: {', '.join(gaps) if gaps else 'none'}")
    else:
        print("profile: missing -> run the founder interview")
    rs = DATA / "run-state.md"
    if rs.exists():
        print("run-state.md:")
        print("  " + rs.read_text(encoding="utf-8").strip().replace("\n", "\n  "))
    else:
        print("run-state.md: none (no unfinished run)")
    cmd_stats(a)
    cmd_due(a)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("add")
    for f in ("niche",):
        p.add_argument(f"--{f}", required=True)
    for f in ("form", "buyer", "market", "source", "signal", "grade", "status", "note"):
        p.add_argument(f"--{f}")
    p.set_defaults(fn=cmd_add)
    p = sp.add_parser("set")
    p.add_argument("id")
    for f in ("status", "reason", "revisit", "note", "grade", "scores"):
        p.add_argument(f"--{f}")
    p.add_argument("--watch-trigger", dest="watch_trigger")
    p.set_defaults(fn=cmd_set)
    p = sp.add_parser("list")
    p.add_argument("--status")
    p.add_argument("--top", type=int)
    p.add_argument("--all", action="store_true")
    p.set_defaults(fn=cmd_list)
    sp.add_parser("exclusions").set_defaults(fn=cmd_exclusions)
    sp.add_parser("stats").set_defaults(fn=cmd_stats)
    p = sp.add_parser("exp-add")
    p.add_argument("opp_id")
    for f in ("test", "metric", "threshold", "ends"):
        p.add_argument(f"--{f}", required=True)
    p.add_argument("--cost")
    p.set_defaults(fn=cmd_exp_add)
    p = sp.add_parser("exp-log")
    p.add_argument("id")
    p.add_argument("--result", required=True)
    p.add_argument("--decision", choices=["pass", "weak", "fail"], required=True)
    p.add_argument("--learned")
    p.set_defaults(fn=cmd_exp_log)
    p = sp.add_parser("exp-list")
    p.add_argument("--open", action="store_true")
    p.set_defaults(fn=cmd_exp_list)
    sp.add_parser("due").set_defaults(fn=cmd_due)
    sp.add_parser("status").set_defaults(fn=cmd_status)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
