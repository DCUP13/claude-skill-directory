# Synthetic experiment loop

All inputs are fictional. This historical replay is retrospective and cannot establish customer demand, causal impact or permission to launch. It demonstrates the runtime contract and retained history.

From any directory, run the installed example with Python 3.10+ and a **new** workspace path:

```text
python <skill-dir>/examples/experiment-loop/run_example.py <new-example-directory>
```

The script refuses to overwrite an existing directory. It uses the real helpers in fresh processes: records a decision, registers the frozen plan, generates and fills collection templates with explicitly synthetic results, records a favorable result and a later guardrail breach, observes that the linked decision needs review, closes the pilot with an open audit obligation, and records a reasoned decision revision. No external service is contacted.

The first snapshot is 40 conversions and 2 complaints per 100 accounts; the later cumulative snapshot is 50 conversions and 30 complaints per 200 accounts. Conversion meets the 25% threshold both times, but the later 15% complaints exceeds the frozen 10% maximum. Both snapshots remain visible. The first review remains intact; the final decision acknowledges the latest result and closure.

Inspect `plan.json` and `decision.json` for complete input schemas. `context.json`, `initial-results.json` and `later-results.json` are synthetic source files. The generated workspace contains the actual journals, collection inputs and review/closure requests. Use the [execution reference](../../references/experiment-loop.md) for real work; create a plan from actual constraints and collect real observations rather than adapting these numbers into claimed evidence.
