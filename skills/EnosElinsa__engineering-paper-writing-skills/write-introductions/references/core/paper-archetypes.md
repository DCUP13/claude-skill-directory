# Paper archetypes and structural routing

Declare one paper archetype before drafting or auditing any section. Paper archetype governs **structural slots, section layout, and conditional quality gates**. A domain pack (such as `mec.md`) governs **domain physics, terminology, and domain-specific checks**. The two layers are orthogonal: a non-MEC robotics or power-grid paper can be `System-Scenario`, whereas a UAV path-planning algorithm paper on an inherited formulation is `Algorithm-Mechanism`. [G-SH-arch]

## Two-question router

Answer in order using only the manuscript and supplied sources:

1. **Q1 — Operating scenario:** Does this paper propose a new physical or service operating scenario with multi-entity control flow?
   - **Yes** -> **`System-Scenario`**.
   - **No** -> go to Q2.
2. **Q2 — Mathematical formulation:** Does this paper introduce a new mathematical optimization formulation for a specific domain task?
   - **Yes** -> **`Task-Formulation`**.
   - **No** (standard benchmark problem class or inherited task formulation) -> **`Algorithm-Mechanism`**.

Record the selected archetype in the opening working note or delivery note, never in the manuscript prose.

## Structural slot map

| Dimension | `System-Scenario` | `Task-Formulation` | `Algorithm-Mechanism` |
|---|---|---|---|
| **Title shape** | Two colon-joined parts (`<system in setting>: <approach>`) or single clause if venue/family prefers | Single clause (`<Method> for <Task/Problem>`) or colon form when mechanism and setting both carry weight | Single clause (`<Method> for <Problem>` or `<Task> in <Problem> via <Method>`) |
| **Abstract middle** | Setting -> limiting assumption -> scenario -> formulation -> algorithm -> scoped result | Task limitation -> why new constrained/multi-objective formulation is needed -> formulation -> algorithm -> scoped result | Problem class -> search, learning, or evaluation bottleneck -> core insight or mechanism -> framework -> scoped result |
| **Introduction middle** | Literature boundary -> scenario motivation -> scenario cycle -> problem form -> solver failure -> module mapping | Task limitation -> formulation motivation -> formulation overview -> solver failure -> module mapping | Problem class & bottleneck -> existing strategy boundary -> conceptual insight or bottleneck analysis -> module mapping (no fabricated scenario) |
| **Related Work** | System/service line + solver-family line, closed by target-setting mechanism chain | Task/application line + solver-family line (optional definitions or motivation subsection) | Algorithmic/methodology lines (single-axis or multi-axis; optional `Definitions` or empirical `Motivation` subsection) |
| **Model / Formulation (Sec. III)** | Required: operational flow (`System Model and Problem Formulation`) | Required: mathematical task modeling (`<Task> Modeling` or `Problem Formulation`; no fabricated controller or time grid) | Optional: skip for standard benchmark problem classes, or write a compact inherited-problem definition section |
| **Method layout** | Usually one top-level section; online control loop + safe fallback | One or two top-level sections; task-domain solver output and feasibility closure | Often two top-level sections (core mechanism/concept + full framework and complexity); offline/in-loop solver termination |
| **Contribution order** | `scenario/model -> formulation -> algorithm` (2–3 items; no standalone experiment item) | `formulation -> algorithm` (or 2–3 items splitting core mechanism and framework; no standalone experiment item) | `conceptual insight/analysis -> mechanism` or `mechanism 1 -> mechanism 2` (2–3 items; no standalone experiment item) |
| **Experiments** | Scenario validation first when scenario is a contribution with main-text artifacts (`G-EX-order`), then overall comparison and ablations | Benchmark/task effectiveness, component isolation, cross-architecture or real-world/simulator validation | Multi-benchmark comparison (per-problem Wilcoxon `+/-/=` + cross-suite Friedman rank), mechanism ablations, sensitivity/case study, efficiency-quality trade-off |
| **Future work chain** | System-model extension -> method built on extended model -> computational or deployment cost | Formulation assumption relaxation -> adaptive mechanism -> deployment or scalability | Algorithmic assumption relaxation (such as removing offline reference dependence or fixed action pools) -> transfer/generalization -> computational cost |

## Conditional gate activation

- **Always active across all archetypes:** causality, citation accuracy and economy, terminology and antecedent hygiene, evidence-bounded claims, no standalone experiment contribution item, and team house-style prose voice, banned constructions, and rhythm.
- **Active only for `System-Scenario` (otherwise `NOT APPLICABLE`):** scenario paragraph functional-cycle gates (`G-INT-scenario`, `G-INT-15`, scenario-motivation hard failure), controller/multi-entity operational-flow checks in `write-system-models`, online physical-controller fallback checks in `write-methods`, and scenario-first experiment ordering (`G-EX-order`).
- **Scoring denominator rule:** whenever a scoring item is `NOT APPLICABLE` under the declared archetype, drop it from the denominator and keep the 86% pass threshold on applicable items.

## Non-MEC reference scale (weak prior)

Use supplied target-family reference papers first (protocol S in [the reader and terminology contract](reader-and-terminology-contract.md)). When no reference papers are supplied and no domain pack matches, use the measured ranges below as a weak prior for `Task-Formulation` and `Algorithm-Mechanism` papers (counted with protocol S on five published constrained evolutionary algorithm/task papers and one author manuscript):

| Section | Published range (5 papers) | With author manuscript (6 papers) | Structural note |
|---|---|---|---|
| Introduction | 877–1086 words, 8–10 paragraphs | 877–1086 words, 8–10 paragraphs | Shorter than `System-Scenario`; conceptual figure, capability table, or standard CMOP definition allowed |
| Related Work | 748–1054 words, 6–11 paragraphs | 652–1054 words, 4–11 paragraphs | May include a `Definitions` or empirical `Motivation` subsection |
| Model / Formulation | 571–1595 words, 6–20 paragraphs (3 of 5) | 571–1595 words, 6–20 paragraphs (4 of 6) | Omitted in pure benchmark-algorithm papers |
| Method (all method sections combined) | 1138–3219 words, 14–34 paragraphs | 1138–3219 words, 14–34 paragraphs | Often spans two top-level sections when Sec. III is omitted or compact |
| Experiments | 1638–2501 words, 19–35 paragraphs | 1491–2501 words, 13–35 paragraphs | Larger share of the paper; opening experiment roadmap with `E1–En` or bullets is common |
| Conclusion | 198–346 words, 7–14 sentences (2–3 paragraphs) | 198–346 words, 7–14 sentences (2–3 paragraphs) | Wider than four-paper MEC calibration; algorithm-assumption future-work chain |
