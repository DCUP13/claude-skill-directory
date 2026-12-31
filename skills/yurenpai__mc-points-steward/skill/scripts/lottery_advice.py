#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lottery_advice.py —— 积分抽奖奖池结构解析

设计原则同 rank_products.py：
  本脚本只做确定性解析与分组，输出事实。
  "值不值得抽"的判断一律由 Agent 生成，脚本绝不输出主观建议。

用法:
    python lottery_advice.py --input lottery_raw.json
    python lottery_advice.py --input lottery_raw.json --best-rate-per-yuan 7.25

输出: JSON 到 stdout
  --best-rate-per-yuan 来自 rank_products 的最优出口汇率时，额外输出机会成本边界。
  接口不提供中奖概率 → 绝不计算期望值。
"""

import argparse
import json
import re
import sys
from collections import OrderedDict


def opportunity_cost(cost_per_draw, best_rate_per_yuan, cashback_value, prize_count, cashback_count):
    """抽奖机会成本边界（无概率 → 不算期望）。

    cost_face_yuan = cost_per_draw / best_rate   # 放弃的确定券面
    cashback_net   = cashback_value - cost       # 若抽中返积分奖的净变化
    """
    if best_rate_per_yuan is None:
        return None
    try:
        rate = float(best_rate_per_yuan)
        cost = float(cost_per_draw) if cost_per_draw is not None else None
    except (TypeError, ValueError):
        return None
    if not rate or rate <= 0 or cost is None:
        return None

    face = round(cost / rate, 2)
    net = None
    if cashback_value is not None:
        try:
            net = round(float(cashback_value) - cost, 2)
        except (TypeError, ValueError):
            net = None

    return {
        "cost_per_draw": cost,
        "best_rate_per_yuan": rate,
        "cost_as_coupon_face_yuan": face,   # 24 分按最优出口折合的券面元
        "cashback_prize_points": cashback_value,
        "cashback_net_if_hit": net,         # 命中返积分奖时的净变化（+6）
        "prize_count": prize_count,
        "cashback_prize_count": cashback_count,
        "coupon_prize_count": max(0, (prize_count or 0) - (cashback_count or 0)),
        "expected_value": None,             # 接口无概率，保持 None
        "note": "无中奖概率字段，不算期望值；只给出放弃的确定券面与返积分边界",
    }

# 从奖品名解析面额：立减3元 / 5折 / 5.5折 / 30积分
AMOUNT_RE = re.compile(r"(\d+(?:\.\d+)?)")
CASHBACK_RE = re.compile(r"^(\d+(?:\.\d+)?)\s*积分$")


def parse_prize(p):
    name = (p.get("name") or "").strip()
    ptype = p.get("typeText") or "其他"
    m = CASHBACK_RE.match(name)
    if m:
        return {"name": name, "type": ptype, "kind": "cashback",
                "value": float(m.group(1)), "unit": "积分"}
    if "立减" in name:
        am = AMOUNT_RE.search(name)
        return {"name": name, "type": ptype, "kind": "cash_coupon",
                "value": float(am.group(1)) if am else None, "unit": "元"}
    if "折" in name:
        am = AMOUNT_RE.search(name)
        return {"name": name, "type": ptype, "kind": "discount_coupon",
                "value": float(am.group(1)) if am else None, "unit": "折"}
    return {"name": name, "type": ptype, "kind": "other",
            "value": None, "unit": None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="query-lottery-info 原始 JSON 路径")
    ap.add_argument("--best-rate-per-yuan", type=float, default=None,
                    help="最优兑换出口汇率（分/元），来自 rank_products.points_value；"
                         "传入则输出机会成本边界，仍不算期望值")
    args = ap.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception as e:
        print(json.dumps({"error": f"无法解析输入: {e}"}, ensure_ascii=False))
        return 2

    d = raw.get("data", raw) if isinstance(raw, dict) else {}
    if not d:
        print(json.dumps({"error": "输入中未找到 data"}, ensure_ascii=False))
        return 2

    prizes = d.get("prizes") or []
    parsed = [parse_prize(p) for p in prizes]

    groups = OrderedDict()
    for p in parsed:
        groups.setdefault(p["kind"], []).append(p)

    cashbacks = groups.get("cashback", [])
    decision = d.get("drawDecision") or {}
    cashback_value = cashbacks[0]["value"] if cashbacks else None

    out = {
        "activity_name": d.get("activityName"),
        "activity_status": d.get("activityStatusText"),
        "end_time": d.get("endTime"),
        "cost_per_draw": d.get("drawPoint"),
        "draw_type": d.get("drawTypeText"),
        "prize_count": len(parsed),
        "groups": {k: len(v) for k, v in groups.items()},
        "prizes": parsed,
        "has_cashback": bool(cashbacks),
        "cashback_value": cashback_value,
        # 资格只取服务端判定，脚本不做任何推断
        "eligible": decision.get("resourceEligible"),
        "ineligible_reason": decision.get("reason"),
        "next_consumption": decision.get("nextConsumption"),
        "opportunity_cost": opportunity_cost(
            d.get("drawPoint"),
            args.best_rate_per_yuan,
            cashback_value,
            len(parsed),
            len(cashbacks),
        ),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
