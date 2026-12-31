# Implement an approved epic

## Readiness

For AI, pricing or other material product risks, confirm that the review covers the specific next commitment, its operating limits and evidence gaps. Technical PASS does not imply validated customer demand; preserve the hypothesis and measurement plan.

Read the canonical PRD, state and review. Require current PASS, scope approval and explicit implementation authorization for this epic. Recover legacy or stale state using [progress.md](progress.md). Resolve any decision that blocks this epic; a measurement follow-up does not automatically block implementation.

Confirm the epic's FR/NFR membership and current release; exclude WON'T and later work. Complete its file/interface map and discover actual test, lint, typecheck and build commands. Establish a harness when the change needs automated checks and none is available; a content-only change with entirely manual criteria does not require new infrastructure. In greenfield, start with the defined skeleton, work mostly sequentially, then record real paths, interfaces and commands and recheck the remaining plan against the new code.

Inspect git status and protect existing work. Use the host's isolation mechanism when available; without it, serialize edits in a dedicated branch. Without git, work locally and describe that limitation. Verify dependencies exist in the chosen base: either wait for a predecessor's merge or use an explicitly recorded stacked branch/PR. A predecessor's draft PR alone does not put its code in the base.

## Tests and implementation

Start `implementation/<epic>/report.md` with a coverage table:

| Requirement / criterion | Verification method | Evidence / result |
|---|---|---|
| Every included FR and applicable NFR criterion | Test path/command or concrete manual steps | Pending until actually checked |

Use a test-first cycle for behaviour changes: reproduce the missing behaviour, implement it, then run affected tests. Do not count unrelated setup/import failures as evidence of the intended failure. Manual criteria need observed results; if the necessary tool/person is unavailable, report the criterion as unverified and do not close the epic as verified.

Own files before parallelizing **any** writers, including tests, fixtures, lockfiles and harness setup. Default to sequential work. Delegate independent groups only when the host supports it and the benefit justifies it. Give each group its criteria, applicable NFRs, interfaces, owned paths and a base that contains its tests. Shared writers stay sequential.

Each implementer returns the changed paths, tests/results and an exact checkout reference: worktree path, branch and commit, or a captured diff fingerprint for uncommitted work. A verifier must receive that reference and inspect it, not an assumed main checkout. Do not have reviewers inspect a worktree while another agent is changing it.

## Review and integrate

Use one independent review per epic when available and worthwhile, covering acceptance criteria, NFRs, regressions and consistency. Add a specialist only for a concrete risk. For a small low-risk change or unavailable delegation, perform a separate review pass and label it self-review; do not claim independence. Evidence quality matters more than the number of agents.

Fix concrete findings and recheck affected criteria. Cap review/fix cycles at three per epic. If findings remain, stop the loop, record blocked/unverified work and present options. A user may accept a limitation or change scope; record that decision and revise the plan where necessary, without describing failing criteria as passing.

Each finding needs a reproducible trigger, consequence and resolution condition. Close objections when the evidence resolves them; do not manufacture disagreement or move the standard after a correction.

Integrate isolated changes into the epic's delivery branch, then run the full applicable suite and current lint/typecheck/build gates there. Refresh commands when the harness changes. Recheck acceptance and manual evidence affected by integration; earlier worktree results cannot certify changed integrated code. Record the final verified commit/diff, actual commands, outcomes, coverage and deviations in the report. Preserve unrelated baseline failures and report their impact rather than claiming a green suite.

## Deliver

If a draft PR is requested or already authorized, use an available GitHub connector or authenticated CLI, reference existing issues when present and include scope, evidence and limitations. Check for an existing PR before creating one. If remote, authentication, permission or tooling is unavailable, deliver the local branch/diff and report; record publication as pending. No issue is required to create a PR.

Mark an epic verified only when its applicable criteria and gates have evidence on the delivered revision. Track PR creation separately from merge. Record its delivery in state, summarize what changed and what was tested, and continue only within existing authorization. Starting a dependent epic requires both an appropriate base and current dependency verification.
