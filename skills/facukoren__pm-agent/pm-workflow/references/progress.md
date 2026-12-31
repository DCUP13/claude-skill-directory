# Progress and recovery

Use `prd.md` as the canonical plan, `review.md` as review evidence, and `state.json` as the resumable record. Implementation adds `implementation/<epic>/report.md`. Optional notes are sources, not extra phase gates.

Optional [decision memory](decisions.md) stores choices and evidence history in `decisions.json`. It supplements this record and never changes its approval semantics. A changed decision may require an explicit PRD revision under the rules below; the decision helper only records history and detects local evidence changes.

Initialize this record with real values; `null` means unknown or not yet obtained:

```json
{
  "schema_version": 1,
  "feature": "csv-export",
  "revision": 1,
  "prd_sha256": null,
  "plan_status": "draft",
  "plan_approval": null,
  "review": { "verdict": "pending", "revision": null, "prd_sha256": null, "code_ref": null },
  "implementation_approval": null,
  "deliveries": [],
  "epics": {},
  "next_action": "Draft the plan from the user's request."
}
```

- `plan_status`: `draft`, `awaiting_approval`, or `approved`. Approval requires a user instruction/evidence, not a generated document. Store `plan_approval` as `{revision, evidence}`.
- `review.verdict`: `pending`, `PASS`, or `BLOCKED`; include matching revision/hash and the code reference inspected. Findings and reviewer identity/type belong in `review.md`.
- `implementation_approval`: `{revision, epics, evidence}` recording the user's authorized epic IDs and instruction. Plan approval alone does not authorize code changes.
- `deliveries`: entries `{revision, kind, location}` for actual files, issues or PRs; keep old revisions identifiable. Record failed/pending publication in `next_action`, not as an accomplished delivery.
- `epics`: per-ID `{status, prd_revision, branch, base_ref, verified_ref, report, pr_url}`. Status is `pending`, `in_progress`, `blocked`, `verified`, or `merged`. A draft PR is not a merge; `verified_ref` identifies the exact code checked.

## Write and resume

1. Read the record, canonical PRD and evidence before choosing an action. `status` is read-only, including when state is missing or malformed; report uncertainty and the recovery needed.
2. On a PRD edit, increment its revision (first draft is revision 1), hash the saved file bytes with an available host tool, and set review to pending. Clear approvals for changed scope. Previously authorized, unchanged scope can retain authorization: rebind it to the new revision with the original instruction and the reason it still applies. Never infer approval from silence.
3. Write documents first, then replace the state file atomically using a temporary file. A crash, missing file, mismatched hash or invalid JSON makes state untrusted: read what exists and recover conservatively, without overwriting the evidence. Permit one writer per feature.
4. On resume, compare the saved PRD hash with the file. An unrecorded edit starts a new revision with pending review. Compare current code with `review.code_ref`; changed relevant contracts require another review. Unrelated changes can be recorded as checked without repeating discovery. Include a dirty-tree diff fingerprint when reviewing uncommitted code; HEAD alone is insufficient. Without git, record the files/hashes inspected.
5. Respect a BLOCKED verdict and unresolved decisions. Pending review runs before readiness; pending approval is presented to the user. Implementation requires current PASS, applicable scope approval, and explicit implementation authorization for the requested epic. `next_action` is a reminder, not permission to bypass these checks.

Do not restart completed research merely because review needs an update. A PRD change also makes affected epic verification stale; retain historical reports but return those epics to pending review of the changed criteria. Before continuing another epic, confirm that earlier dependencies still satisfy the current plan.

Before reusing an epic's verification, compare the current delivery revision/diff with its `verified_ref`. Code changes can invalidate evidence even when the PRD and interfaces are unchanged. Recheck affected criteria and gates on the new revision; preserve historical results as historical. `status` reports a stale verification without rewriting state. Record merge status separately from whether the resulting code is currently verified.

## Existing installations

For pre-0.5 artifacts without state, inspect contents and conversation evidence. Reuse `prd.md` and supporting discovery/design documents. Import the latest validation result: BLOCKED remains blocked; PASS WITH CORRECTIONS becomes pending until corrections are checked. Legacy PASS is only a candidate: verify it applies to the current PRD and code before recording a fresh PASS with hashes. Unknown approvals remain unknown.

Keep old `sections/`, `validation.md`, `delivery.md` and implementation reports as historical sources; revise the canonical PRD directly from now on. Preserve known delivery URLs to avoid duplicates. For a flat `.pm-agent/` layout, resolve the feature slug and copy artifacts into it without deleting the originals. Do not perform migration on `status`.

Before publishing after interruption, check recorded targets and the remote for a matching feature/epic, including a request that may have succeeded before the state write. Resolve uncertainty before creating a duplicate.
