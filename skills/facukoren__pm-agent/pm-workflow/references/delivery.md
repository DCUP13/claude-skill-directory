# Plan, review, deliver and learn

Use for a requested PRD or complete discovery-to-delivery task. Scale depth to uncertainty; a small feature may have a short PRD and one epic. The canonical artifacts remain `prd.md`, `review.md` and `state.json`, as in v0.5. Supporting research/design documents are optional, not additional phase gates.

## Intake and recovery

Resolve the feature slug under `.pm-agent/<feature>/` before writing; reuse existing work and disambiguate collisions. Read [progress](progress.md) for the authoritative revision, approval, review, delivery and epic-state contract. Use [state checks](state.md) when automated integrity snapshots help. Do not mistake a file, a pending review or a historical PASS for present clearance.

Establish the requested deliverable and existing authorization. Reuse supplied answers. For missing information, distinguish a material decision from a follow-up measurement; an absent baseline need not block a useful draft.

## Understand the product and its options

Inspect relevant code/docs to establish existing capabilities, actual constraints and verification commands. An empty repository has constraints, not an existing architecture to invent.

Use [discovery](discovery.md) for customer/job, current behavior, evidence, counterevidence, frequency, impact, outcome and unknowns. An interview with the requester establishes their report, not independent market validation. Ask only questions that could change the next action. In `--fast`, use labeled assumptions and continue the requested draft.

Compare credible options when there is a meaningful tradeoff, including no-build, process change, buying or a bounded experiment where viable. Recommend a direction with capacity, cost, risk and alternatives declined. Resolve a consequential choice only if the user has not delegated it. A separate design document or additional approval is not mandatory.

## Write a testable canonical PRD

Write directly to `prd.md`, using sources beside consequential claims. For a large investigation, reference supporting artifacts while preserving their caveats. Cover the following at the depth needed:

| Content | Decision-bearing detail |
|---|---|
| Problem and outcome | Segment/roles, existing behavior, evidence limits, metric definition, baseline/target and source; proposed targets labeled |
| Approach and boundaries | Chosen option, material alternatives, rationale, constraints and out-of-scope |
| Requirements | Stable FR/NFR IDs, source/problem link, priority, observable acceptance and verification method |
| Delivery slices | One or more epics with IDs, user value, FR **and** applicable NFR membership, dependencies and selected release |
| Implementation notes, when intended | Files/modules, interfaces/data shapes, shared files, actual test/lint/typecheck/build commands and manual checks |
| Viability and learning | Major economic/adoption assumptions, cheapest informative test, guardrails, open decisions and review/stop conditions |
| Launch, when in scope | Readiness/adoption owners, rollout, support/billing/migration, telemetry, pause/rollback and follow-up |

NFRs require a real user, stack or operating constraint, with a measurable target and method. Avoid boilerplate thresholds. Every included NFR belongs to an owning epic; repeat cross-cutting IDs when needed. WON'T and later-release work stay outside executable scope. A priority is justified by necessity and consequence, not a MUST percentage or fixed epic/criteria count.

Use [prioritization](prioritization.md) for a feasible sequence: obligations, dependencies, critical learning, evidenced value and actual capacity. Estimates need sources/units/ranges, not fabricated confidence. Keep forecasts separate from commitments. Stories and MVP/later cut lines are optional when they add no information.

For greenfield implementation, define the walking skeleton as a complete epic with requirements/criteria: scaffold, appropriate test harness and a thin working end-to-end slice. CI/deployment belong there only if required by the agreed deliverable.

## Review for the next commitment

Review the actual PRD revision, its sources and relevant code with one independent reviewer when worthwhile/available; disclose a separate self-review when that is appropriate. Evaluate:

- **Product:** evidence adequate for the specific next investment, alternatives, economics/capacity, adoption, measurement and major assumptions. A prototype verdict does not validate full-scale demand.
- **Technical/operational:** feasibility, scope/testability, FR/NFR coverage, interfaces, dependency order and unresolved constraints. Greenfield initially checks consistency/stack feasibility, then rechecks against actual code.

Write `review.md` with PRD revision/hash, actual code/diff reference, reviewer type, findings, commitment evaluated and `PASS` or `BLOCKED`. Pending review is not a verdict; apply corrections and recheck before PASS. Legacy `PASS WITH CORRECTIONS` stays pending until checked. Technical PASS does not prove customer value. Return to the affected decision when needed, without restarting completed research.

## Deliver and learn

Present the PRD, review and open decisions. A blocked draft can be delivered as a draft, never as validated. Local files are a complete planning deliverable. Preserve prior scope/implementation authorization in state; document delivery alone grants neither.

Publish/update an issue only when requested or already authorized, checking tools/auth and existing targets before writing. Recover uncertain previous publication before creating a duplicate. Record exact delivered revision/location; an unavailable external destination remains pending, with the finished local deliverable available.

For authorized implementation, use [implementation](implementation.md). Default to one epic per run/checkpoint unless the user has authorized a broader multi-epic or release scope. Keep bounded epics and verify each while continuing within that existing authority.

When launch is requested, define rollout/readiness, adoption/support, measurement, guardrails and stop ownership. Drafting the plan does not deploy it. Set an observation window and comparison/cohort, review owner and conditions to continue, change or stop. Distinguish specification delivered, software working, capability released and outcome demonstrated; update the decision history from results without rewriting the original hypothesis.
