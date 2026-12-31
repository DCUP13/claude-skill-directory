# Metrics, diagnosis and experiments

Use for metric definitions, product health, cohort/funnel analysis and experiment decisions. Establish whether the data can answer the question before interpreting an effect.

For a persistent executable plan → observations → review loop, use [experiment execution](experiment-loop.md). For raw-count rates and percentage-point/relative changes, use [verifiable calculations](calculations.md). Those helpers do not perform statistical inference; preserve the method requirements below.

## Metric contract and diagnosis

Define event, entity (user/account/session), numerator, denominator, eligibility/exclusions, time window, timezone, cohort anchor/maturity, source/query, owner and definition version. Mark absent fields as unknown. Pair a value/outcome metric with appropriate diagnostic measures and guardrails; activity alone does not establish value.

Check missing data, duplicates, identity joins, instrumentation changes and denominator changes. Compare like populations and completed observation windows. Show counts with rates and distinguish percentage points from relative percentage change. If a baseline is zero, relative lift is undefined. Inspect relevant segments and acquisition mix before explaining an aggregate trend. Improved overall activation can coexist with deterioration in every segment. Correlation, a before/after comparison or a newer cohort does not by itself establish causality.

Report observed movement, plausible explanations with evidence/alternatives, decision consequence and the next diagnostic action. Do not force action when the evidence supports continuing the current course. Benchmarks require comparable definitions, segment, source and date; otherwise call them unverified heuristics.

## Experiment contract before exposure

Specify hypothesis and mechanism; eligible population; unit of randomization and exposure; primary metric; guardrails and harm limits; practically meaningful effect; baseline/variance; power and error rates or an explicit Bayesian/sequential method; achievable sample/duration; allocation; full business cycles; assignment persistence; interference/spillovers; instrumentation checks; stopping rule; owner; and rollout/rollback decision.

Use a validated statistical method appropriate to the metric and unit. Sample size depends on baseline/variance, effect, allocation, power, error rate and design. No universal N guarantees significance. Distinguish the effect worth acting on from the effect this design can reliably detect. If there is insufficient traffic, change the decision/method or acknowledge that the desired inference is unavailable.

## Interpret in this order

1. **Validity:** reconcile assignment, exposure and outcomes. Check sample-ratio mismatch (SRM), event loss, consent changes, exclusions, clustering and overlap. An unexplained SRM blocks a causal winner claim. Investigate the cause; extra time, post-hoc weighting or dropping the inconvenient segment does not automatically repair it.
2. **Integrity of inference:** honor the planned horizon/method. Repeated peeking and stopping at the first conventional p-value threshold inflates false positives. Do not extend a fixed-horizon test just because the current trend is promising. Use a justified, documented new plan or a pre-specified valid sequential method. Monitor material harm continuously.
3. **Magnitude and uncertainty:** show absolute effect, relative effect when defined, interval and relevant sample counts. Account for multiple comparisons and post-hoc segments. A non-significant result is not proof of no effect or equivalence.
4. **Decision:** combine practical value, uncertainty, guardrails and operating cost. Outputs may be invalid data, inconclusive, useful benefit, harm, or equivalence supported by a design intended for that question. State what additional evidence could change the recommendation.

When data is invalid, descriptive arithmetic may help diagnosis, but label it non-causal and do not present a significance calculation as permission to ship. For a rollout, specify scope, monitoring owner, stop conditions and follow-up outcomes rather than assuming 100% deployment is the next step.
