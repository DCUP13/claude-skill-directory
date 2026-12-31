#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
余额分档 + 过期止损（affordability / expire_outlook）。

钉死三件事：
    ① 给定余额，能兑 / 锁定件数与下一档差额正确；
    ② 将过期分不够最低门槛 → will_clear_unused；
    ③ 不传余额 / 不传过期字段 → 对应段为 None（不臆断）。

运行:
    python tests/test_affordability.py
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SCRIPT = os.path.join(ROOT, "scripts", "rank_products.py")
FIX = os.path.join(HERE, "fixtures")
CAT14 = os.path.join(FIX, "mall_products_cat_1_4_20261012.json")
CAT28 = os.path.join(FIX, "mall_products_cat_2_8_20261012.json")
DETAIL = os.path.join(FIX, "mall_details_20261012.json")
NOW = "2026-10-12 20:00:00"
PASS, FAIL = 0, 0


def check(name, got, want):
    global PASS, FAIL
    if got == want:
        PASS += 1
        print("  ✓ %s" % name)
    else:
        FAIL += 1
        print("  ✗ %s\n      got=%r want=%r" % (name, got, want))


def _env():
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def run(**kwargs):
    cmd = [sys.executable, SCRIPT,
           "--input", CAT14, "--input", CAT28,
           "--detail", DETAIL, "--now", NOW]
    if "point" in kwargs:
        cmd += ["--available-point", str(kwargs["point"])]
    if "expire_this" in kwargs:
        cmd += ["--expire-this-month", str(kwargs["expire_this"])]
    if "expire_next" in kwargs:
        cmd += ["--expire-next-month", str(kwargs["expire_next"])]
    p = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", env=_env())
    assert p.returncode == 0, p.stderr or p.stdout
    return json.loads(p.stdout)


def main():
    print("== 1. 不传余额 → affordability=None ==")
    base = run()
    check("未传 available-point → affordability=None", base["affordability"], None)
    check("未传过期字段 → expire_outlook=None", base["expire_outlook"], None)

    print("== 2. 余额 0：一件都兑不了，下一档 50 ==")
    z = run(point=0)["affordability"]
    check("0 分可兑 0 件", z["affordable_count"], 0)
    check("0 分锁定 = 全部真可兑", z["locked_count"], len(base["redeemable"]))
    check("下一档门槛 50", z["next_tier"]["point"], 50)
    check("下一档还差 50", z["next_tier"]["gap"], 50)
    check("50 分档解锁 2 件（可乐+派）", z["next_tier"]["count"], 2)

    print("== 3. 余额 120：50/100 档能兑，下一档 200 ==")
    a = run(point=120)["affordability"]
    check("120 分可兑 4 件", a["affordable_count"], 4)
    check("120 分锁定 5 件", a["locked_count"], 5)
    check("下一档 200", a["next_tier"]["point"], 200)
    check("还差 80", a["next_tier"]["gap"], 80)
    names = {x["name"] for x in a["affordable"]}
    check("可兑含可乐麦炫酷", "6.9元可乐麦炫酷" in names, True)
    check("可兑不含巨无霸组合", "21.9元巨无霸可乐组合" not in names, True)

    print("== 4. 余额 800：全部解锁，无下一档 ==")
    full = run(point=800)["affordability"]
    check("800 分可兑 = 全部真可兑", full["affordable_count"], len(base["redeemable"]))
    check("800 分无锁定", full["locked_count"], 0)
    check("无下一档", full["next_tier"], None)
    check("最高档 unlocked", full["tiers"][-1]["unlocked"], True)

    print("== 5. 过期止损：40 分会清零 ==")
    eo = run(expire_this=40, expire_next=0)["expire_outlook"]
    check("最低门槛 50", eo["cheapest_point"], 50)
    check("本月 40 → will_clear_unused", eo["this_month"]["verdict"], "will_clear_unused")
    check("本月换不了任何一件", eo["this_month"]["can_redeem_any"], False)
    check("下月 0 → zero", eo["next_month"]["verdict"], "zero")

    print("== 6. 过期止损：50 分刚好覆盖最低档 ==")
    ok = run(expire_this=50)["expire_outlook"]
    check("50 → can_cover_cheapest", ok["this_month"]["verdict"], "can_cover_cheapest")
    check("可兑件数 2", ok["this_month"]["affordable_count"], 2)
    check("未传下月 → next_month=None", ok["next_month"], None)

    print("== 7. demo 门面含新小节 ==")
    demo = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "demo.py")],
        capture_output=True, text=True, encoding="utf-8", env=_env(),
    )
    check("demo 退出码 0", demo.returncode, 0)
    check("含「余额分档」", "余额分档" in demo.stdout, True)
    check("含「过期止损」", "过期止损" in demo.stdout, True)
    check("0 分下一档还差 50", "还差 50 分" in demo.stdout, True)

    print("\n%s  通过 %s / 失败 %s" % (
        "ALL PASS" if FAIL == 0 else "HAS FAILURE", PASS, FAIL))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
