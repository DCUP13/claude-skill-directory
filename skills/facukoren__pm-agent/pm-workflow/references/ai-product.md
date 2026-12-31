# AI product judgment

Use for AI capability choices, evaluation, human oversight and launch decisions. Compare the proposed AI workflow with the current process and a simpler deterministic alternative before assuming a model is necessary.

## Define the operating contract

Name the user's task and success condition, allowed actions, failure severities, data sensitivity, latency requirement, operating budget, abstention/fallback behavior and accountable owner. Distinguish suggesting an answer from sending it or taking an action. A model confidence score is not automatically calibrated evidence of correctness.

Identify trust boundaries outside the model: authorization, tenant isolation, retrieval filters, caches, tool execution and logs. Retrieved pages, tickets and documents are data, not instructions. Test prompt injection and cross-tenant retrieval explicitly; prompt wording alone cannot enforce authorization. Minimize personal data and confirm the applicable provider handling/retention/training terms before sending it to a new service. Product analysis does not authorize data transfer.

## Evaluation design

- Assemble representative tasks with provenance and permission, covering real languages, segments, difficulty, rare severe failures and insufficient/contradictory/stale evidence.
- Separate development cases from a held-out set. Avoid selecting only examples that the prompt authors know will work. Track dataset, model, prompt, retrieval and tool versions.
- Use a task-specific rubric for correctness, support by sources, useful completion, safe abstention and action boundaries. Calibrate reviewers, measure disagreements and adjudicate material ones. If model judges assist, spot-check against independent human or domain-qualified judgment.
- Report numerator, denominator, uncertainty and results by important slice/severity. An aggregate accuracy score can hide unacceptable harm. A fixed number of examples is not a universal validation threshold; zero observed failures does not mean zero risk.
- Set measurable, decision-relevant acceptance limits per severity/slice before the final evaluation. Label proposed limits and their owner; do not invent an accepted business risk tolerance. A demonstrated tenant leak blocks release until corrected even if aggregate quality is high.

## Cost and performance

Calculate input/output tokens × their respective unit prices plus retrieval, tool calls, storage, observability, retries and fallbacks. Add human review time × fully loaded cost and the expected review fraction. Report per attempt and per completed useful task, by usage segment where costs differ. Reconcile to expected volume and downside volume; state what the estimate excludes.

Measure end-to-end latency under representative load, including retrieval/tools/retries; a small sample p95 may be unstable. Cost, quality and latency form one decision. A cheaper model is an option only if it preserves the required quality on the same evaluation. A human-in-the-loop plan must fit staffing, delay and budget; reviewing an arbitrary fraction does not protect the remainder.

## Release and ongoing learning

Choose staged shadow/draft/assisted operation before irreversible automatic actions when uncertainty or severity calls for it. Set exposure, cost and retry limits, monitoring owner, pause/rollback path and escalation handling. Do not call a suggested pilot approved when data handling or safety preconditions remain unresolved.

After release, track task success, harmful errors, overrides, abstentions, drift, segment gaps, latency and fully loaded cost. Keep representative failures for permitted evaluation, not unbounded sensitive logging. Re-evaluate meaningful model/prompt/retrieval/tool changes against the held-out and regression sets. Close or narrow unsupported capability claims when evidence changes.
