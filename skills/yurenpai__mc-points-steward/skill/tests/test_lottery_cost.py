#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抽奖机会成本（opportunity_cost）——无概率，不算期望。

钉死：
    ① 24 分按 7.25 分/元折合券面 ¥3.31；
    ② 命中 30 积分净得 +6；
    ③ expected_value 恒为 None；
    ④ 不传汇率 → opportunity_cost=None。

运行:
    python tests/test_lottery_cost.py
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SCRIPT = os.path.join(ROOT, "scripts", "lottery_advice.py")
FIX = os.path.join(HERE, "fixtures", "lottery_info_20261012.json")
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


def run(rate=None):
    cmd = [sys.executable, SCRIPT, "--input", FIX]
    if rate is not None:
        cmd += ["--best-rate-per-yuan", str(rate)]
    p = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", env=_env())
    assert p.returncode == 0, p.stderr or p.stdout
    return json.loads(p.stdout)


def main():
    print("== 1. 不传汇率 → opportunity_cost=None ==")
    bare = run()
    check("未传汇率为 None", bare["opportunity_cost"], None)
    check("奖池 10 品", bare["prize_count"], 10)
    check("有返积分奖", bare["has_cashback"], True)
    check("返积分面额 30", bare["cashback_value"], 30.0)

    print("== 2. 传入 7.25：机会成本边界 ==")
    oc = run(7.25)["opportunity_cost"]
    check("单次消耗 24", oc["cost_per_draw"], 24.0)
    check("汇率 7.25", oc["best_rate_per_yuan"], 7.25)
    check("放弃券面 = 24/7.25", oc["cost_as_coupon_face_yuan"], 3.31)
    check("返积分奖 30", oc["cashback_prize_points"], 30.0)
    check("命中净得 +6", oc["cashback_net_if_hit"], 6.0)
    check("券类 9 品", oc["coupon_prize_count"], 9)
    check("期望值保持 None", oc["expected_value"], None)
    check("note 声明无概率", "无中奖概率" in (oc.get("note") or ""), True)

    print("== 3. demo W3 门面 ==")
    demo = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "demo.py"), "--section", "3"],
        capture_output=True, text=True, encoding="utf-8", env=_env(),
    )
    check("demo 退出码 0", demo.returncode, 0)
    check("含「机会成本」", "机会成本" in demo.stdout, True)
    check("含放弃券面", "放弃确定券面" in demo.stdout, True)
    check("声明不算期望", "期望值" in demo.stdout or "不算期望" in demo.stdout, True)

    print("\n%s  通过 %s / 失败 %s" % (
        "ALL PASS" if FAIL == 0 else "HAS FAILURE", PASS, FAIL))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
