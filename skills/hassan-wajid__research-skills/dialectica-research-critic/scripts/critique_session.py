#!/usr/bin/env python3
"""Dialectica CLI: Track adversarial Socratic research critique sessions & maturity gates."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

DIMENSIONS = [
    ("problem_sharpening", "1. Problem Sharpening"),
    ("mechanistic_precision", "2. Mechanistic Precision"),
    ("falsifiability_controls", "3. Falsifiability & Controls"),
    ("prior_art_positioning", "4. Prior-Art Positioning"),
    ("claim_calibration", "5. Claim Calibration"),
]

GATES = [
    "Gate 1: Problem Steelman & Premise Challenge",
    "Gate 2: Mechanism & Hidden Assumption Excavation",
    "Gate 3: Falsification & Killer-Experiment Design",
    "Gate 4: Prior-Art & Blindspot Adversarial Audit",
    "Gate 5: Claim Calibration & Maturity Verdict",
]


def load_session(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Session file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_session(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def cmd_init(args: argparse.Namespace) -> None:
    path = Path(args.session)
    data = {
        "title": args.title,
        "mode": args.mode,
        "initial_intuition": args.intuition,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "current_gate": 1,
        "scores": {k: 0 for k, _ in DIMENSIONS},
        "blockers": [],
        "killer_experiment": {},
        "turns": [],
    }
    save_session(path, data)
    print(f"Initialized Dialectica session at {path} (mode={args.mode}, gate=1/5)")


def cmd_log_turn(args: argparse.Namespace) -> None:
    path = Path(args.session)
    data = load_session(path)
    turn = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "gate": args.gate or data["current_gate"],
        "user_claim": args.claim,
        "ai_objection": args.objection,
        "user_resolution": args.resolution or "",
        "status": args.status,
    }
    data["turns"].append(turn)
    if args.blocker:
        data["blockers"].append(
            {
                "gate": turn["gate"],
                "text": args.blocker,
                "resolved": args.status == "PASSED",
            }
        )
    if args.status == "PASSED" and data["current_gate"] < 5:
        data["current_gate"] += 1
    save_session(path, data)
    print(
        f"Logged turn #{len(data['turns'])} | Gate {turn['gate']} -> {args.status} | "
        f"Active Gate: {data['current_gate']}/5"
    )


def cmd_score(args: argparse.Namespace) -> None:
    path = Path(args.session)
    data = load_session(path)
    updates = {
        "problem_sharpening": args.problem,
        "mechanistic_precision": args.mechanism,
        "falsifiability_controls": args.falsifiability,
        "prior_art_positioning": args.prior_art,
        "claim_calibration": args.calibration,
    }
    for key, val in updates.items():
        if val is not None:
            if not (0 <= val <= 5):
                raise ValueError(f"Score for {key} must be between 0 and 5, got {val}")
            data["scores"][key] = val

    total = sum(data["scores"].values())
    verdict = (
        "MATURE (Ready to Build / Pitch)"
        if total >= 18
        else "WORKABLE PROTOTYPE (Run 48h Killer Experiment Only)"
        if total >= 10
        else "PREMATURE (Stay in Adversarial Critique)"
    )
    save_session(path, data)
    print(f"Updated Maturity Score: {total}/25 -> {verdict}")


def cmd_export(args: argparse.Namespace) -> None:
    path = Path(args.session)
    data = load_session(path)
    total = sum(data["scores"].values())
    out_md = Path(args.out)

    lines = [
        f"# Dialectica Research Brief: {data['title']}",
        "",
        f"- **Mode:** `{data['mode']}`",
        f"- **Current Gate:** `{data['current_gate']}/5` ({GATES[data['current_gate'] - 1]})",
        f"- **Maturity Score:** `{total}/25`",
        f"- **Initial Intuition:** {data['initial_intuition']}",
        "",
        "## Rubric Breakdown",
        "| Dimension | Score (0-5) |",
        "| :--- | :---: |",
    ]
    for key, label in DIMENSIONS:
        lines.append(f"| {label} | {data['scores'][key]} |")

    lines.extend(["", "## Adversarial Critique Log"])
    if not data["turns"]:
        lines.append("_No critique turns logged yet._")
    else:
        for i, t in enumerate(data["turns"], 1):
            lines.extend(
                [
                    f"### Turn {i} — Gate {t['gate']} (`{t['status']}`)",
                    f"- **Researcher Claim:** {t['user_claim']}",
                    f"- **Adversarial Objection:** {t['ai_objection']}",
                    f"- **Resolution:** {t['user_resolution'] or '_Pending_'}",
                    "",
                ]
            )

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Exported Markdown brief to {out_md}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Dialectica: Adversarial Socratic Research Critic session tracker"
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a new critique session JSON")
    p_init.add_argument("--session", required=True, help="Path to session JSON")
    p_init.add_argument("--title", required=True, help="Working research idea title")
    p_init.add_argument("--intuition", required=True, help="Initial raw user intuition")
    p_init.add_argument(
        "--mode",
        default="reviewer-2",
        choices=["gentle-socratic", "reviewer-2", "red-team"],
    )
    p_init.set_defaults(func=cmd_init)

    p_turn = sub.add_parser("log-turn", help="Log an adversarial critique exchange")
    p_turn.add_argument("--session", required=True)
    p_turn.add_argument("--gate", type=int, choices=[1, 2, 3, 4, 5])
    p_turn.add_argument("--claim", required=True)
    p_turn.add_argument("--objection", required=True)
    p_turn.add_argument("--resolution", default="")
    p_turn.add_argument("--blocker", default="")
    p_turn.add_argument(
        "--status",
        default="BLOCKED",
        choices=["BLOCKED", "CONDITIONAL", "PASSED"],
    )
    p_turn.set_defaults(func=cmd_log_turn)

    p_score = sub.add_parser("score", help="Update 0-5 maturity rubric scores")
    p_score.add_argument("--session", required=True)
    p_score.add_argument("--problem", type=int)
    p_score.add_argument("--mechanism", type=int)
    p_score.add_argument("--falsifiability", type=int)
    p_score.add_argument("--prior-art", type=int)
    p_score.add_argument("--calibration", type=int)
    p_score.set_defaults(func=cmd_score)

    p_exp = sub.add_parser("export", help="Export session to a Markdown Research Brief")
    p_exp.add_argument("--session", required=True)
    p_exp.add_argument("--out", required=True)
    p_exp.set_defaults(func=cmd_export)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
