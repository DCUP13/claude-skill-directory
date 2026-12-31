# Summary-part contract and quality gates

## Contents

1. [Summary ledger](#1-summary-ledger)
2. [Title](#2-title)
3. [Abstract](#3-abstract)
4. [Index terms](#4-index-terms)
5. [Contribution list and roadmap](#5-contribution-list-and-roadmap)
6. [Conclusion](#6-conclusion)
7. [Future work](#7-future-work)
8. [Synchronization](#8-synchronization)
9. [Common failures and corrections](#9-common-failures-and-corrections)
10. [Hard quality gates](#10-hard-quality-gates)

All examples below are synthetic. They illustrate shapes, not wording to copy.

## 1. Summary ledger

The title, abstract, contribution list, and Conclusion compress claims made elsewhere. Build the ledger of Step 1 before drafting any of them, and give every row a source sentence in the result sections.

- A summary claim may be as strong as its source sentence and no stronger. If the source says `in the selected runs`, the summary says it too. [G-AC-claim]
- A claim that depends on an unmeasured intermediate step (`the saved energy is spent on more tasks`) stays out of every summary part.
- A component result does not become an overall advantage: when the source names an offsetting quantity, either keep the offset or drop the claim.
- Value judgments that no experiment measures (`demonstrates the practical value`, `paves the way for widespread deployment`) are not claims and are deleted.

## 2. Title

- Follow the shape matching the declared paper archetype:
  - **`System-Scenario`:** two parts joined by a colon (`<system and setting>: <approach type and objectives or mechanism>`), or a single clause when standard in the target venue or control/RL literature.
  - **`Task-Formulation` / `Algorithm-Mechanism`:** a single clause (`<Method> for <Problem or Task>` or `<Task> in <Problem Class> via <Method>`), or colon-joined form when both mechanism and setting carry distinct weight.
- Use the terms of the abstract. A coined shorthand term does not first appear in the title (the paper's proposed method or mechanism name is exempt, parallel to T1).
- No `Novel`, `Efficient`, `Towards`, or question forms; no undefined acronyms beyond those standard in the field.
- Check the word range of the house style (13–17 words typical for colon form, 8–18 words for single-clause form) or the venue. [G-AC-title]

Synthetic shapes: `Mobile Charging Station-Assisted Delivery Robots in Campus Networks: A Constrained Multi-Objective Evolutionary Approach` (`System-Scenario`); `State-Guided Constraint-Handling Selection for Dynamic Constrained Multi-Objective Optimization` (`Algorithm-Mechanism`).

## 3. Abstract

One paragraph, no citations, no equations or symbols, every abbreviation defined at first use. Follow the move order matching the paper archetype: [G-AC-abs]

1. **Setting or problem class.** The application setting (`System-Scenario`) or optimization task/problem class (`Task-Formulation` / `Algorithm-Mechanism`) in one sentence.
2. **Limiting assumption or bottleneck.** What existing approaches fix, assume, or struggle with, then the concrete consequence. State the mechanism, not a verdict (`existing approaches fix the station locations before operation` rather than `existing approaches are inadequate`). `... remain largely unexplored` and `these studies lack <method family>` are verdicts too. Name the assumption or bottleneck that fails, in the terms of the closing gap of Related Work.
3. **Target object (archetype-dependent).**
   - **`System-Scenario`:** **Scenario** (`To address this limitation, this study considers a scenario in which ...`, with the actors and cycle in plain words) followed by **Formulation** (decisions, objectives, constraint classes, and problem class).
   - **`Task-Formulation`:** **Formulation** (`To address this limitation, this study formulates <task> as a <problem class> ...`), stating decisions, competing objectives, and constraints without fabricating a multi-entity scenario.
   - **`Algorithm-Mechanism`:** skip Scenario and Formulation moves; state the **core insight or mechanism** directly addressing the bottleneck.
4. **Algorithm.** The solver family and the proposed mechanism or framework that answers the stated difficulty.
5. **Result.** Scoped quantitative evidence matching the experimental protocol: benchmark suite or instance count, number of baselines, headline metric values, and comparative outcome (percentage improvement range over the best-performing baseline, win/tie/loss summary and Friedman ranking across a multi-problem suite, or speedup factor paired with solution-quality preservation). [G-AC-num]
6. **Significance (optional).** One sentence naming the problem area that the study supports, without a superiority claim.

Result-move rules:

- Report concrete numbers rather than superlatives (`improving mean hypervolume by 6.2%–48.5% over the best-performing baseline across the three instances`, `achieving statistically better IGD on 18 of 24 benchmark problems and the top Friedman rank among six baselines`, or `reducing evaluation time by 4.2x–7.8x while maintaining comparable hypervolume across four test suites`), not `the highest` or `superior`.
- Name the scope that the result sections name: number of benchmark problems or instances, independent runs, or selected runs.
- When results are mixed across instances or benchmarks, report only what holds across the stated scope, or state the exception explicitly.

Synthetic result sentences: `Experiments on three campus instances show that the proposed algorithm outperforms four representative algorithms, achieving a 100% feasibility rate and reducing the mean delivery delay by 7.4%–21.9% relative to the best-performing baseline.` (`System-Scenario`); `Experiments across 24 dynamic benchmark problems demonstrate that the proposed algorithm achieves the top average Friedman rank among six representative baselines and outperforms the runner-up on 17 problems in mean IGD.` (`Algorithm-Mechanism`).

Length: stay inside the venue limit and the house-style range. When over the limit, shorten the setting and limitation moves first, never the result move.

## 4. Index terms

- Four or five terms ordered from broader context to specific solver or mechanism: for `System-Scenario`, `system or scenario -> application setting -> optional model term -> problem class -> solver family`; for `Task-Formulation` and `Algorithm-Mechanism`, `problem class or task -> challenge or modeling term -> solver family -> core mechanism`. [G-AC-kw]
- Reuse the exact terms of the title and the abstract; do not add a term that appears nowhere in the paper.
- No `and` before the last term; end with a period; capitalize only the first term, proper nouns, and acronyms.

## 5. Contribution list and roadmap

Contribution items: [G-AC-contrib]

- Two or three items ordered along the paper's actual novelty layers under the declared archetype. Never add a standalone experiment item.
  - **`System-Scenario`:** scenario or model, formulation, then algorithm (merge the scenario into the formulation item when the scenario is not itself a contribution).
  - **`Task-Formulation`:** formulation, then algorithm (splitting core mechanism and framework across items 2 and 3 when distinct).
  - **`Algorithm-Mechanism`:** conceptual insight or theoretical analysis, then core mechanism and framework (or two distinct mechanisms/stages when the formulation is standard or inherited).
- Each item opens with the author subject and an action verb on a new object (`This study formulates ...`, `This study proposes ...`, `This study develops ...`), then states what is jointly optimized or how the mechanism works.
- Only the last item carries a result sentence, with the scope used in the result sections.
- No `first`, `novel`, or `superior`; no standard algorithm presented as a contribution; no item that the experiments do not support.

Roadmap: one sentence per section, with the section as the subject of a reporting verb (`Section II reviews ...`, `Section III presents ...`, `Section IV introduces ...`, `Section VI concludes this study.`, adjusting numbering when Sec. III is omitted or the method spans two sections).

## 6. Conclusion

Default order: [G-AC-concl]

1. One or two sentences restating the problem, the formulation (when applicable), and the algorithm in the vocabulary of the abstract.
2. One sentence per experiment group, in the order of the experimental section. Each sentence carries the scope of its source (`across all tested instances, including those with up to twelve robots`, `across the 24 benchmark problems`, `in the selected runs`) and no stronger verb than the result paragraph.
3. Future work (Section 7).

Rules:

- Do not restate the contribution list (`The contributions of this study are threefold ...`).
- Do not add a result that the experimental section does not report, or a value judgment that no experiment measures.
- Attribute an ablation gain only to the component that the ablation isolates. A comparison with a fixed-operator variant isolates the operator selection, not the operator pool.
- When an experiment shows a trade-off or an offsetting cost, the Conclusion keeps it (`while the effect on total energy depends on the station's own travel cost`).
- Keep one to three paragraphs inside the widened house-style Conclusion band (165–346 words, 6–14 sentences), separating the summary and future work when the venue allows.

Synthetic summary sentence: `The scalability study shows that the proposed algorithm maintains a 100% feasibility rate on instances with up to twelve robots and sixty delivery zones, whereas the feasibility of the baselines declines as the problem scale increases.`

## 7. Future work

Write future work as a chain in which each step builds on the previous one and answers a limitation stated in the paper. [G-AC-future]

- **`System-Scenario` (model-extension chain):**
  1. Extend the model to remove a stated limitation (an omitted cost, an idealized assumption, a resource left outside the formulation).
  2. Build the method on the extended model (a decision rule, a look-ahead, a learned component that the extension requires).
  3. Address the computational or deployment cost that the extension creates (distributed, hierarchical, or incremental optimization).
- **`Task-Formulation` / `Algorithm-Mechanism` (assumption-relaxation chain):**
  1. Relax a stated algorithmic or formulation assumption (such as offline reference-front dependence, a fixed operator/CHT pool, or static discretization granularity).
  2. Extend or transfer the resulting mechanism to broader, unseen, or higher-dimensional problem classes.
  3. Address the computational, memory, or training overhead introduced by that generalization.

Rules:

- Delete directions that do not follow from a limitation of this study, even when they are popular.
- Name the limitation in the paper's own terms, not as a confession (`the station's battery is not included as a constraint`, `the reward computation currently relies on offline reference points`).
- Two or three sentences are enough.

Synthetic chains: `Future work will incorporate the station's battery limit and charging queue into the planning model. Building on this extended model, we will develop look-ahead selection rules that account for how current routes affect later charging opportunities. Distributed optimization will then be investigated to reduce the planning time for larger robot fleets.` (`System-Scenario`); `Future work will remove the reliance on offline reference fronts when computing reward signals during training. Building on this online reward formulation, we will extend the adaptive strategy selector to unseen many-objective constraint landscapes. Lightweight policy distillation will then be investigated to reduce the online inference overhead.` (`Algorithm-Mechanism`).

## 8. Synchronization

The title, abstract, index terms, contribution list, and Conclusion form one claim set with the result sections. [G-AC-sync]

- One term per quantity and per method in all summary parts and in the result sections.
- Every number in a summary part equals the number in its source artifact after rounding, and its range covers exactly the instances it names.
- After a rerun, a parameter change, or a model change, recheck every number, every direction word (`more`, `similar`, `less`), and every scope phrase in all summary parts and in any response letter that quotes them.
- The improvement range in the abstract and the result sentence of the last contribution item use the same baseline and the same metric.
- The limitation in the abstract states the same assumption as the closing gap of Related Work, in the same terms.

## 9. Common failures and corrections

| Failure | Correction |
|---|---|
| `achieves the highest hypervolume` | Report the improvement range over the best-performing baseline with the instance count |
| Abstract limitation written as a verdict (`existing methods are inadequate`) | State the assumption that existing methods make and its consequence |
| Abstract limitation `... remain largely unexplored` or `these studies lack multi-objective approaches` | State the assumption that the cited studies make, as the Related Work gap states it |
| Conclusion attributes an ablation gain to a component that the ablation did not isolate | Name only the isolated component, or state that the other cause is not established |
| Abstract over the word limit after adding the result | Shorten the setting and limitation moves |
| Conclusion lists the contributions again | Summarize the evidence by experiment group, in order |
| Conclusion drops the scope of a selected-run result | Restore `in the selected runs` |
| Conclusion adds `These results show the practical value of ...` | Delete; no experiment measures practical value |
| Future work lists multi-agent cooperation, real-world testbeds, and security without a link to the paper | Keep only directions that answer a stated limitation, ordered as a chain |
| Index terms add a term that the paper never uses | Reuse terms from the title and abstract |
| The abstract and the last contribution item report different baselines or ranges | Use one source row of the ledger for both |
| Numbers in the abstract still show pre-rerun values | Recheck every summary number against the regenerated artifacts |

## 10. Hard quality gates

- [ ] Every summary claim has a source sentence in the result sections and is no stronger than it.
- [ ] The abstract is one paragraph, follows the archetype's move order, defines every abbreviation, cites nothing, and stays inside the word limit.
- [ ] The abstract result move reports concrete numbers, scope, and comparative outcomes (percentage range over the best-performing baseline, win/tie/loss and ranking, or speedup-quality metrics), without `the highest` or `superior`.
- [ ] The title follows the archetype-appropriate form and stays in the word range; index terms follow the archetype's broad-to-specific order.
- [ ] Contribution items follow the archetype's novelty layers with no standalone experiment item; only the last carries a result sentence; none claims novelty by adjective.
- [ ] The Conclusion summarizes experiment groups in order with their scope, stays within the widened band (or records deviations), and does not restate the contribution list.
- [ ] Future work is a chain tied to stated limitations (model-extension or assumption-relaxation); unrelated directions are deleted.
- [ ] Terms, numbers, directions, and scope phrases agree across all summary parts and the result sections after the latest rerun.
- [ ] The house-style band, banned constructions, and author voice are satisfied, or every deviation is recorded.
