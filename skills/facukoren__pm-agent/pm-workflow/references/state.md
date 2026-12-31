# Optional integrity checks

The authoritative workflow record remains v0.5's `state.json`: revisions, review, approvals, deliveries, epic verification and next action. Read [progress and recovery](progress.md) for that contract before creating/updating persistent product work. Preserve existing state and its approval evidence.

The optional helper below stores **only freshness snapshots** in a separate `integrity.json`. It never creates, migrates or replaces `state.json`. A successful integrity check is not scope approval, a product-quality verdict or implementation authorization.

## Meaning of completion

Inspect artifact content and current inputs. Empty files, BLOCKED reviews, unresolved corrections and reviews of an older PRD do not clear dependent work. When a relevant input/output/dependency changes, recheck affected work while preserving unaffected research and historical evidence. External facts and code/diff changes also require review even if the saved files are unchanged.

`status` must remain read-only, including on malformed, missing or legacy state. Report substantive progress, blockers, stale review/epic verification and next useful step, not merely which files exist. Resolve `resume <feature>` and `implement <feature>/<epic>` unambiguously. Never infer authority from `next_action` or silence.

When the feature has `decisions.json`, also use [decision memory](decisions.md) to inspect linked evidence and recover the latest rationale. Report decisions needing review or whose sources are unavailable. On resume, interpret the change before revising affected work. A decision snapshot never clears a stale technical review, proves product value or grants implementation authority. Missing decision memory does not require migrating an existing project or repeating completed discovery.

When `experiments.json` exists, read its [measurement/outcome status](experiment-loop.md), including the latest observation, validity limits, closure and outstanding obligations. A completed or stopped experiment does not close support, retention or delivery obligations and does not alter `state.json`. Recover the exact experiment result referenced by the decision before recommending the next action.

## Helper (optional Python 3.10+, standard library)

Invoke `scripts/pm_state.py` through its absolute installed path. `status` only reads; `record` explicitly writes the chosen existing feature directory's `integrity.json`. Allow one writer per feature. No network, shell execution or third-party package is required.

```text
python <skill-dir>/scripts/pm_state.py status .pm-agent/csv-export
python <skill-dir>/scripts/pm_state.py record .pm-agent/csv-export prd --status complete --output prd.md
python <skill-dir>/scripts/pm_state.py record .pm-agent/csv-export review --status complete --output review.md --input prd.md --depends prd --verdict PASS
python <skill-dir>/scripts/pm_state.py record .pm-agent/csv-export delivery --status complete --output delivery-receipt.md --depends review
```

The final line is only an example if an optional receipt exists; it does not require creating that document. Record real inputs and dependencies rather than blindly copying an example. For optional research/design artifacts, add them as inputs/dependencies of the relevant phase. The helper also recognizes legacy phase `validation`, but current workflow uses `review.md` and phase `review`.

Use `--status draft` or `blocked` for incomplete work; outputs must exist but can be empty. `complete` requires nonempty outputs and fresh completed dependencies. Review completion requires PASS and `prd.md` as an input. Delivery and implementation completion require a review dependency; this still does not establish user authorization. Read the content before recording any verdict.

Snapshots contain SHA-256 hashes of relative input/output files and dependency records. Paths must remain inside the feature directory; authoritative `state.json` and the snapshot file cannot be tracked as artifacts. Code revision/diff fingerprints and external source locators belong in the canonical review/state and must be checked separately. Hashes establish file freshness, not truth or semantic consistency. Do not hand-edit hashes to make checks pass.

`status` returns effective phase states and reasons in JSON: complete/draft/blocked/stale/invalid. No snapshot file returns `unverified`. Normal reports, including stale states, exit 0; inspect phase results instead of treating process success as clearance. Invalid metadata/input exits 2 and preserves existing files.

If Python is unavailable or snapshots add no value, follow the existing manual revision/hash/content checks in progress.md using available host tools. The optional helper must not become a dependency for ordinary PM advice.

## Migration

No change to the v0.5 `state.json` schema is required. Existing approvals, delivery URLs, verified code references and historical reports remain authoritative under the original recovery rules. Pre-0.5 files are inspected and imported conservatively; conditional passes need rechecks, and unknown approvals remain unknown. Never perform migration during read-only status.
