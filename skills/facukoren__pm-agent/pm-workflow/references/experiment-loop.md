# From an uncertain decision to an observed result

Use this when the user wants a persistent measurement plan, result review or retirement decision. A draft experiment idea needs no registry. Start with [metrics and experiments](metrics-experiments.md) to choose a credible method; the helper supports an explicit subset of that method, not an automatic statistical platform.

## Choose the smallest credible test

Name the decision, the assumption most likely to reverse it and the observation that could falsify it. Compare an interview or data query, concierge pilot, demand test, prototype/usability task and controlled rollout according to the uncertainty. Build a prototype or instrumentation when authorized and useful; a prototype passing usability or technical checks does not prove purchase, retention or business viability.

Create the collection contract, query/event specification or prototype task needed to get the evidence. Use actual connectors only when available and authorized. Without a live source, produce executable local inputs or a collection template and identify the missing observation. Never fill it with simulated users and report validation. The helper does not recruit customers, randomize exposures, run a survey, launch a product or schedule monitoring.

## Freeze the measurement contract

Record the decision using [decision memory](decisions.md), then prepare a plan JSON. The [worked synthetic example](../examples/experiment-loop/README.md) includes complete inputs and an executable demonstration.

```text
python <skill-dir>/scripts/pm_experiments.py register <feature-dir> --input plan.json --expect-revision 0
python <skill-dir>/scripts/pm_experiments.py template <feature-dir> <experiment-id>
```

The plan links to an existing exact decision revision and requires hypothesis/mechanism, owner (explicit `unknown` allowed), evidence kind, design, population/eligibility/exclusions, assignment and measurement units, arms/allocation, timezone-aware window/maturity, one primary metric, guardrails, minimum observations, decision/stopping rules, limitations and evidence snapshots. Names and thresholds proposed by the agent remain proposals until agreed; do not fabricate missing analytical inputs to register a plan.

Supported metrics are raw `rate` and `count`, with a versioned definition, unit, population, window, target arm, direction, comparator (`gte`/`lte`) and absolute threshold as a decimal string. A rate's `unit` must be `fraction`: a 25% threshold is `"0.25"`. The helper does not calculate differences between arms, continuous metrics, confidence intervals, sample size or power. Use the [numeric helper](calculations.md) for descriptive differences; use a separately validated statistical method for causal inference and preserve its provenance/limitations with the evidence. Keep unsupported requirements visible in the decision instead of substituting an easier metric.

Plans are immutable. A changed threshold, exclusion, metric, horizon or population requires a new experiment ID with `supersedes` and `supersession_reason`; keep the original and explain why the new test is credible. Local registration after the exposure start is labeled retrospective permanently. A local timestamp establishes local order only, not proof nobody previously viewed the results.

## Collect, inspect and evaluate

`template` prints a complete skeleton containing null values for every arm × metric. Copy it to an input file and populate it only from attributed observations. Include the exact plan digest, collection window, observed-through timestamp, population/units/definition versions, per-arm sample counts, instrumentation/missingness/exclusions and evidence. Samples represent observed eligible entities; each rate denominator also has to meet that arm's minimum. Counts represent the defined event and may differ from sample counts. Do not infer an entity denominator from raw events.

```text
python <skill-dir>/scripts/pm_experiments.py observe <feature-dir> <experiment-id> --input observation.json --expect-revision 1
python <skill-dir>/scripts/pm_experiments.py evaluate <feature-dir> <experiment-id>
python <skill-dir>/scripts/pm_experiments.py show <feature-dir> <experiment-id>
```

Each observation is a **full cumulative snapshot**, not an additive batch. All cells are required; explicitly null values remain incomplete. Each input gets a unique ID. A correction requires `supersedes_observation_id` and `correction_reason`, preserves the old result and is disclosed in the report. The latest accepted snapshot is evaluated even when it is unfavorable or incomplete. Never choose an older favorable result as the current one.

Known cumulative counts cannot decrease without a correction. The helper therefore does not represent rolling windows, point-in-time balances or net counts; choose an appropriate method for those metrics instead of relabeling them as cumulative observations.

Read the output dimensions separately:

| Field | Meaning |
|---|---|
| `data_status` | Whether supplied data is consistent and complete for the frozen contract |
| `threshold_status` | `met`, `not_met`, `harm` or `not_evaluable` for descriptive conditions |
| `harm_observed` | A supplied guardrail value breached its limit, even if other data is incomplete; investigate validity and take proportionate precaution |
| `inference_status` | Descriptive or inconclusive; no statistical or causal inference is implemented |
| `freshness` | Whether cited local source snapshots still match; unchanged data is not verified truth |
| `evidence_kind` | Customer/operational observation as attributed, or simulation; labels are not independent source verification |

A met threshold is not a causal winner, demonstrated demand or rollout permission. A randomized label does not validate assignment, SRM, independence or exclusions. Missing/immature/too-small observations and changed/unavailable sources cannot manufacture a success. Report unsupported inference and unmeasured outcomes plainly.

## Link the exact result and review the decision

```text
python <skill-dir>/scripts/pm_experiments.py reference <feature-dir> <experiment-id>
python <skill-dir>/scripts/pm_decisions.py status <feature-dir>
```

Put the returned object in `experiment_refs` when recording a new decision revision. Include the judgment, old expectation versus observed result, limitations, next action and a change/reaffirmation reason. Recording captures the evaluated result and rejects a stale reference. Subsequent observations, closure or source changes flag that linked decision; unrelated decisions remain intact.

Investigate why the prediction differed: an incorrect mechanism, adoption, segment mix, missing cost, instrumentation or ordinary uncertainty imply different next steps. Carry the finding into that product's next hypothesis with a source and confidence limits. Do not silently rewrite the skill or global business rules from one local result. A failed experiment that changes a decision can be useful work; an improved dashboard metric is not automatically a successful product.

## Stop or retire without losing obligations

Before continuing a weak initiative, compare expected incremental benefit, ongoing costs, uncertainty and the next-best use of capacity. Costs already incurred are not by themselves a reason to keep going. Before stopping, check contracts, retention, migration/export, support, dependencies, incident duties and who relies on the capability. An obsolete experiment can end while a mandatory service obligation remains active.

```text
python <skill-dir>/scripts/pm_experiments.py close <feature-dir> <experiment-id> --input closure.json --expect-revision 3
```

Closure requires `disposition` (`completed`, `stopped_for_harm`, `abandoned`, `retired`), `reason`, `latest_observation_id` (null only when none exists), `outstanding_obligations`, `followup` and `rollback`. Use explicit owners/status in obligation strings; unknown owners remain unresolved. Completed work requires an observation. Closure is terminal; a new test uses a new ID. It records disposition and work still owed—it does not turn off a feature, send messages, release retention duties or modify approvals. Those actions depend on the user's existing authorization and the relevant execution workflow.

Close before capturing the final experiment reference so the decision acknowledges closure too. Preserve any open obligations in the product state or authorized task system; a closed test does not make them done.

## Storage and recovery

`experiments.json` is an append-only local event history with hashes, exact revision checks, an exclusive writer lock and atomic replacement. It is reviewable, not tamper-proof. `status`, `show`, `template`, `evaluate` and `reference` are read-only. Writes require an existing feature directory and never modify evidence, PRDs, `state.json` or `integrity.json`.

The bounded local contract supports at most eight arms, 16 metrics and 64 arm × metric cells; IDs at most 64 characters, units/definition versions 128, evidence paths 256 and eight evidence entries per plan or observation. Registration rejects collection skeletons over 16 KiB. A write rejects a resulting evaluation over 48 KiB so it can fit in a decision snapshot. Preserve context when reducing an oversized export; do not truncate an unfavorable metric or past result to pass a bound. Observation timestamps cannot claim data from after their local recording time.

Read existing decision/experiment status in a fresh session before relying on it. Never steal a leftover lock automatically, repair corrupt history silently or recreate missing observations. Report the specific issue and preserve old bytes. A successful process exit means a report or record was produced; it does not mean the product is approved or validated.
