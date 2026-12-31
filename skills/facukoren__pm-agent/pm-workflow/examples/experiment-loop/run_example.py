#!/usr/bin/env python3
"""Run a synthetic, retrospective measurement/review demonstration in a new directory."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / "scripts"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="New directory; existing directories are never overwritten")
    args = parser.parse_args()
    root = args.workspace.resolve()
    root.mkdir(parents=True, exist_ok=False)
    for name in ("context.json", "decision.json", "plan.json", "initial-results.json", "later-results.json"):
        shutil.copyfile(HERE / name, root / name)

    def run(helper, *arguments):
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / helper), *map(str, arguments)],
                                check=True, capture_output=True, text=True, encoding="utf-8")
        return json.loads(result.stdout)

    def save(name, data):
        path = root / name
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return path

    decision = json.loads((root / "decision.json").read_text())
    run("pm_decisions.py", "record", root, "--input", root / "decision.json", "--expect-revision", 0)
    run("pm_experiments.py", "register", root, "--input", root / "plan.json", "--expect-revision", 0)
    reports = []
    for index, name in enumerate(("initial-results.json", "later-results.json"), 1):
        raw = json.loads((root / name).read_text())
        obs = run("pm_experiments.py", "template", root, "pilot-test")
        obs.update(id=f"observed-{index}", observed_through="2020-02-08T00:00:00Z", complete=True,
                   samples={"pilot":raw["samples"]},
                   instrumentation={"valid":True, "missingness":"None in synthetic fixture", "exclusions":"None", "notes":"Synthetic full snapshot, not real instrumentation"},
                   evidence=[{"id":f"synthetic-result-{index}", "path":name, "claim":"Synthetic counts for this example only"}])
        for cell in obs["cells"]:
            cell.update(numerator=raw[cell["metric_id"]], denominator=raw["samples"])
        run("pm_experiments.py", "observe", root, "pilot-test", "--input", save(f"observation-{index}.json", obs), "--expect-revision", index)
        reports.append(run("pm_experiments.py", "evaluate", root, "pilot-test"))
        if index == 1:
            decision.update(choice="Keep the example under review; descriptive conditions met, no customer validation",
                            change_reason="Recorded first synthetic result; retain expectations and limitations.",
                            experiment_refs=[run("pm_experiments.py", "reference", root, "pilot-test")])
            run("pm_decisions.py", "record", root, "--input", save("first-review.json", decision), "--expect-revision", 1)
    stale = run("pm_decisions.py", "status", root)
    closure = {"disposition":"stopped_for_harm", "reason":"Synthetic complaint guardrail exceeded: 30/200 > 10%",
               "latest_observation_id":"observed-2", "outstanding_obligations":["example-owner: retain audit history; open"],
               "followup":"Investigate mechanism before a new plan; no real customer action", "rollback":"No live exposure exists in this simulation"}
    run("pm_experiments.py", "close", root, "pilot-test", "--input", save("closure.json", closure), "--expect-revision", 3)
    decision.update(choice="Stop the example pilot; retain audit obligations", change_reason="Latest synthetic complaints exceeded frozen guardrail; earlier favorable result retained.",
                    experiment_refs=[run("pm_experiments.py", "reference", root, "pilot-test")])
    run("pm_decisions.py", "record", root, "--input", save("final-review.json", decision), "--expect-revision", 2)
    history = run("pm_decisions.py", "show", root, "pilot")
    final = run("pm_experiments.py", "evaluate", root, "pilot-test")
    assert reports[0]["threshold_status"] == "met" and reports[1]["threshold_status"] == "harm"
    assert stale["decisions"][0]["freshness"] == "needs_review"
    assert len(history["revisions"]) == 3 and not final["customer_validation_established"]
    print(json.dumps({"workspace":str(root), "evidence_kind":"simulation", "registration_timing":final["registration_timing"],
                      "initial_threshold":reports[0]["threshold_status"], "latest_threshold":final["threshold_status"],
                      "linked_decision_before_review":stale["decisions"][0]["freshness"],
                      "decision_revisions":len(history["revisions"]), "closure":final["closure"],
                      "customer_validation_established":False}, indent=2))


if __name__ == "__main__":
    main()
