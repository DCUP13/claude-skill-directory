#!/usr/bin/env python3
"""Local wording hints; not a fact checker or originality detector."""

import argparse
import json
import re
import sys
from pathlib import Path


RULES = {
    "general": {
        "夸大或承诺": r"震惊|不看后悔|绝密曝光|保证过审|百分之百原创",
        "模板表达": r"综上所述|今天我们来聊聊|希望对你有所帮助|评论区见",
        "经历需核实": r"亲测|本人亲历|独家获悉|据内部人士透露",
    },
    "sports": {
        "确定性需核实": r"确定赛季报销|百分百加盟|交易稳了",
        "博彩措辞": r"稳赚不赔|下注|跟单|包赢",
    },
    "military": {
        "战果或结局需核实": r"战局已定|毫无还手之力|全歼|零伤亡",
        "操作性内容需复核": r"具体坐标(?:是|为)|绕过.{0,10}雷达的方法|改装武器的步骤",
    },
}


def scan(text, direction="general"):
    if direction not in RULES:
        raise ValueError("Unknown direction: " + direction)
    rules = dict(RULES["general"])
    if direction != "general":
        rules.update(RULES[direction])
    findings = []
    # Examine each line so the reported line/column matches the user's text editor.
    for number, line in enumerate(text.splitlines(), 1):
        for category, pattern in rules.items():
            for match in re.finditer(pattern, line):
                findings.append({"line": number, "column": match.start() + 1,
                                 "category": category, "text": match.group()})
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("article", type=Path, help="UTF-8 article file")
    parser.add_argument("--direction", choices=tuple(RULES), default="general")
    parser.add_argument("--json", action="store_true", help="Emit structured hints")
    args = parser.parse_args(argv)
    try:
        text = args.article.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        print("Cannot read article: " + str(error), file=sys.stderr)
        return 2
    findings = scan(text, args.direction)
    if args.json:
        print(json.dumps({"findings": findings}, ensure_ascii=False, indent=2))
    else:
        print("需人工复核的措辞：" + str(len(findings)))
        for item in findings:
            print(f"{item['line']}:{item['column']} [{item['category']}] {item['text']}")
        print("仅提示措辞；未检查事实、版权、语义重复或平台审核。")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
