# Introduction style, evidence, and quality gates

Apply this document whenever `write-introductions` drafts, revises, or audits an Introduction for an engineering, computer-science, or optimization paper.

## Contents

1. [Paragraph centers and hierarchy](#paragraph-centers-and-hierarchy)
2. [Paragraph functions and length](#paragraph-functions-and-length)
3. [MECE classification](#mece-classification)
4. [Citation accuracy, placement, and deduplication](#citation-accuracy-placement-and-deduplication)
5. [Target-object motivation and description](#target-object-motivation-and-description)
6. [Algorithm motivation and module mapping](#algorithm-motivation-and-module-mapping)
7. [Language and expression](#language-and-expression)
8. [Contributions](#contributions)
9. [Hard failures and scoring](#hard-failures-and-scoring)

## Paragraph centers and hierarchy

### Primary center sentence

The first sentence states the paragraph's main conclusion or advance. It should answer one question: why the topic matters, what the concrete problem is, how research is classified, which boundary remains, what the paper's scenario, formulation, or algorithmic bottleneck is, why it is hard to solve, or how the paper responds.

Avoid empty centers:

- Weak: `Recently, the proposed system has attracted extensive attention.`
- Strong: `Although distributed sensing reduces response time in remote operations, intermittent connectivity makes reliable data delivery depend on local buffering.`

### Subordinate center sentences

A paragraph may use one or two subordinate centers for parallel branches or causal substeps. They must satisfy all conditions:

1. without the primary center, they do not form an unrelated paragraph topic;
2. every supporting sentence points back to the primary center;
3. subordinate centers are coequal or causally ordered;
4. none introduces a separate literature set, scenario, or method.

### Recommended microstructure

```text
Primary center: the paragraph's advance.
Support 1: why it holds or why the problem arises.
Support 2: necessary fact, category, or operational consequence.
Subordinate center (optional): one directly related branch.
Support 3: why that branch matters to the primary conclusion.
Transition (optional): pass the result to the next paragraph.
```

Copy all paragraph-opening sentences into one block. Repair their logic and order before polishing transitions.

## Paragraph functions and length

Sentence count is a soft constraint; number of rhetorical jobs is a hard constraint.

Declare the length range for the paragraphs from the scale statement (protocol S in [the reader and terminology contract](reader-and-terminology-contract.md)): with supplied references, measure them; without references, use the matching domain pack or the non-MEC archetype table in [the paper archetypes guide](paper-archetypes.md) as a weak prior and say so. Every range is a default. Deviate when the venue limits length or an extra independent boundary needs its own sentence, and record the reason. [G-INT-scale]

| Paragraph function | Must answer | Normally excludes |
|---|---|---|
| Background and position | What matters and why | Method details, long application lists |
| Hotspot and difficulty | What is currently difficult and where this paper focuses | Every possible challenge |
| Research classification (when used in Intro) | Criterion, categories, and relevant capability | Author lists, internal algorithms |
| Synthesis and target-object motivation | Shared boundary and why it requires this scenario, formulation, or algorithmic insight | A second literature review |
| Target object (`System-Scenario`: scenario description; `Task-Formulation`: formulation overview; `Algorithm-Mechanism`: bottleneck and conceptual insight) | Active archetype's object: controller/cycle/decisions (`System-Scenario`), new mathematical task model (`Task-Formulation`), or search/learning/evaluation bottleneck (`Algorithm-Mechanism`) | Detailed model derivations, protocol branches, training hyperparameters |
| Problem or difficulty form | Joint decisions, objective conflict, and constraints (`System-Scenario` / `Task-Formulation`), or structural failure mode of standard solvers (`Algorithm-Mechanism`) | Full modeling derivations, pseudocode |
| Algorithm motivation and method | Structural or algorithmic difficulty, general-solver boundary, module mapping | Pseudocode, training hyperparameters |
| Contribution item | New object/action and bounded effect | Background restatement, inflated result, standalone experiment item |

Default merge rule: in `System-Scenario` papers, the scenario, its decisions, and their coupling form one paragraph; objectives, conflicts, constraints, and problem form follow in the next. Merge the two when the result keeps one rhetorical job and stays inside the declared range, and record the merge. In `Task-Formulation` and `Algorithm-Mechanism` papers, keep the bottleneck or formulation motivation separate from the module-mapping paragraph unless merging preserves one rhetorical job. [G-INT-merge] Compression order when over range: drop restated background, then drop second-order consequences, then merge adjacent paragraphs sharing one causal job.

Split or compress when:

- one paragraph needs two unrelated function labels;
- two separate uses of `however`, `moreover`, or `on the other hand` introduce new problems;
- a classification paragraph begins describing the complete proposed scenario or algorithm;
- a target-object paragraph defines several terms and explains the full algorithm;
- an algorithm paragraph surveys multiple solver families before detailing the method;
- the paragraph cannot be summarized by one contribution to the next paragraph.

Do not force equal paragraph lengths. Classification and algorithm-motivation paragraphs may be longer while retaining one controlling center.

## MECE classification

### Select the classification axis

Choose a criterion that directly determines the capability or boundary motivating the paper, for example:

- deployment or service architecture;
- entity responsible for a computation or sensing function;
- information availability or observability;
- state-transfer or update timing;
- decision timescale;
- optimization or learning mechanism, when it determines the motivating boundary.

Do not mix levels:

- Wrong: `fixed-cloud methods, robot methods, and recent methods`—platform and chronology overlap.
- Wrong: `scheduling mechanisms, optimization algorithms, and experimental systems`—process, solver, and validation form are different levels.
- Correct: `According to when state is updated relative to execution, methods can be grouped into periodic, event-triggered, and continuous-update schemes.`

### MECE checks

1. **Mutually exclusive:** Does each work have one primary category under the stated criterion?
2. **Collectively exhaustive:** Do the categories cover the literature needed for this argument, without claiming to cover the whole field?
3. **Coequal:** Do category names answer the same question at the same level?
4. **Useful:** Would deleting a category break the motivation for the target scenario, formulation, or mechanism?
5. **Synthesizable:** Can the categories lead to one shared boundary rather than unrelated paper-level criticism?

For a binary axis such as `whether X is present`, the categories must be strict complementary values. Do not replace one side with a narrower application subtype. For example, `event-triggered maintenance` is only one instance of `operation with a hard deadline`; it is not the logical complement of `operation without a hard deadline`.

### Maximum category resolution

In the Introduction, each category normally needs only:

```text
category definition or shared mechanism
+ one capability or limitation directly relevant to this paper
+ citation
```

Do not continue with authors, algorithm names, optimized variables, and experimental results.

## Citation accuracy, placement, and deduplication

### Accuracy before quantity

For every cited proposition, record:

| Claim | Source | Exact supporting passage/section | Direct or indirect evidence | Scope match | Citation used elsewhere? |
|---|---|---|---|---|---|

Require all of the following:

1. The source text directly supports the proposition at the same scope.
2. A method paper is not used as generic evidence merely because its Introduction mentions the topic.
3. A review may establish a field-level taxonomy; a primary paper should establish its own mechanism or result.
4. A citation cluster contains only sources supporting the same grammatical claim.
5. Negative comparisons are limited to what the source actually assumes or models.
6. Publication status, year, venue, and citation key match the bibliography.

Title relevance, a search snippet, or another paper's description is not sufficient evidence.

### Allowed citation functions in an Introduction

- establish field importance, a representative application, or a recognized problem;
- establish a taxonomy and category-level characteristic;
- support one shared assumption or boundary of an existing paradigm;
- support the capability or known limitation of a general solver family;
- when indispensable, identify one closest paper's decisive assumption in one sentence.

### Content that belongs in Related Work

- `Author et al. proposed/designed/jointly optimized/demonstrated ...`;
- a paper's algorithm name, full network entity set, decision vector, or loss;
- fixed workload values, known handover time, hardware details, or experiment numbers;
- sequential explanations of two or more papers;
- complete mechanism workflows, multiple advantages/disadvantages, or failure cases;
- paper-level novelty comparisons;
- a contrast with an alternative solver paradigm (for example, learned policies against search) that takes more than one clause.

In `System-Scenario` papers, modeling premises that justify an actor's role (why one entity does not perform a task) belong in the opening paragraph of the System Model. The Introduction keeps at most one clause on them.

### Citation placement

Place a citation immediately after the smallest complete proposition it supports. Avoid end-of-paragraph citation piles that appear to support several different claims.

For a taxonomy, choose one of these patterns:

- cite the umbrella taxonomy sentence once, then describe categories without repeating those same sources; or
- cite each category sentence with its specific evidence and omit a redundant umbrella cluster.

Do not use both patterns with the same references.

### One-source-one-primary-role rule

Assign every source one primary Introduction claim. The default is one appearance per reference number across the entire Introduction.

Hard rules:

- When the sources give two causes for one weakness, state both, each with its own citation, and put each citation in the sentence that states its cause.
- Never cite the same reference more than once in one paragraph.
- Do not repeat a source in successive paragraphs to support adjacent steps of one argument.
- Do not repeat an identical citation cluster in background, classification, and gap paragraphs.
- Do not cite a closest paper once as a scenario example and again for the same limiting assumption.
- Do not swap in a weaker or only tangentially relevant paper merely to achieve unique numbering.

If one source is uniquely authoritative for two materially independent claims, an exception may be defensible. Record the two exact claims and why no equally accurate source can support either one. The default publishable draft still aims for zero repeated references.

### Format-independent duplicate audit

Use the target manuscript's native citation representation together with the citation-role ledger. Do not require a format-specific parser.

Interpret every repeated source:

1. **Same paragraph, same claim family:** consolidate; this is redundant.
2. **Adjacent paragraphs, continuous argument:** assign the source to the narrowest claim and remove the other use.
3. **Different sections of the argument but same evidence fact:** merge or move the paper-level comparison to Related Work.
4. **Materially independent facts with unique authority:** document the exception explicitly; do not silently pass it.

Non-repetition alone does not prove that citations are accurate, sufficient, or primary.

### Quick granularity test

Move a sentence toward Related Work when:

- two or more author names appear in one paragraph;
- `for example` introduces papers more than once;
- the main information is which variables one paper optimized;
- explaining a limitation requires the paper's internal workflow;
- the citation is being used to prove novelty against one paper rather than motivate the scenario.

Citation count alone does not determine granularity. A concise background sentence can carry a small accurate cluster, while a two-citation algorithm narrative may still be Related Work.

### Compression example

Too detailed for the Introduction:

> One study jointly optimized sensor placement and update scheduling while fixing communication delay; another adapted the controller using a known update interval.

Introduction resolution:

> Existing control models generally treat update volume or transfer duration as given, and therefore do not represent their joint evolution with the system state.

Support the second sentence with one minimal, accurately scoped citation cluster and reserve paper-level comparison for Related Work.

## Target-object motivation and description

### Derive the target object from the literature boundary

Do not introduce a scenario, formulation, or algorithmic mechanism merely because it is `more complex` or `more realistic`. Use three causal steps adapted to the declared archetype:

1. state the assumption or condition under which an existing paradigm works;
2. identify the relation, task requirement, or search/evaluation bottleneck that violates that assumption;
3. explain why that breakdown requires the proposed operating scenario (`System-Scenario`), new mathematical formulation (`Task-Formulation`), or algorithmic mechanism (`Algorithm-Mechanism`).

Functional patterns:

```text
System-Scenario:
Existing methods optimize X under condition A.
When B changes with task execution, platform motion, or the previous decision, X and Y can no longer be determined independently.
Therefore, this study considers scenario C, in which B evolves jointly with decisions X and Y.

Task-Formulation:
Existing approaches address task T via heuristic tuning or single-objective surrogates under assumption A.
When quality metric Q and feasibility constraint R trade off across feasible candidates, single-objective or unconstrained tuning fails to balance them.
Therefore, this study formulates T as a constrained multi-objective optimization problem balancing Q1 and Q2 under R.

Algorithm-Mechanism:
Existing solvers handle problem class P by fixed strategy S or full-resolution evaluation E.
When landscape structure or constraint boundaries shift across search stages or environments, S fails to adapt (or E dominates computational budget).
Therefore, this study introduces mechanism M to adapt S (or accelerate E) using observed search-state information.
```

### Scenario paragraph pattern (System-Scenario only)

Default (`System-Scenario` archetype only; mark `NOT APPLICABLE` for `Task-Formulation` and `Algorithm-Mechanism`): write the scenario as one paragraph in this order (see the scale statement for length). Deviate when the venue or the model needs a different split, such as merging the scenario with the objectives, and record the reason. [G-INT-scenario]

1. One sentence naming the system and its controller.
2. One sentence listing the recurring functional cycle as parallel verbs (`adjusts its position, responds to requests, collects data, fuses it, and returns the result`).
3. One sentence of the form `To accomplish these operations, the controller jointly decides N types of decisions.`
4. Each decision in plain words with a purpose clause (`planning the trajectory to improve link quality`), never a variable-like name.
5. One sentence on the main coupling between decisions.

State a trigger, waiting rule, or completion boundary here only when the later timing model cannot be followed without it; otherwise leave it to the System Model. Apply the reader-question test to every verb in the cycle. Move state symbols, set definitions, physical formulas, protocol branches, repair operations, and pseudocode to later sections. If a detail does not help explain why the decisions are necessary, omit it from the scenario paragraph.

### Non-scenario target-object patterns (Task-Formulation and Algorithm-Mechanism)

Do not fabricate a multi-entity operating scenario or controller when the paper archetype is `Task-Formulation` or `Algorithm-Mechanism`:

- **`Task-Formulation`:** explain why the task requires constrained, dynamic, or multi-objective optimization; state the decision space, competing objectives, and feasibility requirement at Introduction resolution; then transition directly to why standard solvers struggle on this formulation.
- **`Algorithm-Mechanism`:** state the standard or inherited problem class and name the exact bottleneck (such as static constraint-handling sequence, non-stationary strategy selection, schema disruption, or expensive per-candidate constraint evaluation); introduce the conceptual insight motivating the proposed mechanism, and transition directly to module mapping.
- **Permitted Introduction aids (non-scenario archetypes):** a conceptual motivation figure (`Fig. 1`), a high-level capability comparison table (`Table I`), a standard textbook problem-class definition (such as canonical CMOP equations without task-specific derivations), or a concise forward pointer to an empirical motivation subsection in Related Work are permitted when they directly ground the bottleneck. Keep detailed modeling equations, algorithmic pseudocode, and experimental results out of the Introduction.

### Decisions, objectives, and conflicts

- Default: name each decision by what it does in the problem or system, and gloss it in plain words when it is first listed (a short `i.e.` clause is enough). Do not use a variable-like compound before the reader knows why the quantity exists. Deviate when a standard term of the field is already known to the reader, and record the reason. [G-INT-name]
- Default: name each objective in plain domain or problem words with a one-clause meaning (plus its owner when modeled entities exist, as in `the average waiting time of the users` or `feature diversity, which governs representational coverage`). Deviate when the venue requires the symbolic name first, and record the reason. [G-INT-obj]
- Default: explain a conflict with one causal step per direction. Raising A requires X, which raises B; lowering B requires limiting X, which lowers A. Leave second- and third-order consequences to the model or the experiments. Deviate when the closest literature needs a two-step chain to make the conflict understandable, and record the reason. [G-INT-conflict]
- Default: explain a trade-off or gap in one paragraph; later mentions are one clause. Deviate when a second paragraph adds an independent fact, and record the reason. [G-INT-home]

### State concrete engineering or algorithmic difficulties

Describe how a relationship or search behavior breaks instead of saying the problem is complex:

- movement changes observation quality, connectivity, energy, or reachability (`System-Scenario`);
- arrivals change queues, workload, and state evolution (`System-Scenario`);
- an upstream assignment changes which downstream variables are meaningful;
- shared resources couple otherwise separate decisions;
- a previous decision updates the state and reshapes the next feasible region;
- high-dimensional decision spaces leave most variations unproductive for the target objective (`Task-Formulation`);
- constraint boundaries or Pareto fronts shift across environments, invalidating fixed response strategies (`Algorithm-Mechanism`);
- a single constraint-handling technique or operator order fits only one stage of constrained search (`Algorithm-Mechanism`);
- per-candidate geometric or physical feasibility checks dominate total evaluation time (`Algorithm-Mechanism`).

## Algorithm motivation and module mapping

### Correct order

```text
problem, scenario, or bottleneck structure
-> exact consequence for optimization or learning
-> why the general solver family is suitable
-> why its standard mechanism is limited here
-> proposed module
-> capability restored by that module
```

### Difficulty-module matrix

Build this matrix before drafting the algorithm paragraph:

| Structural or algorithmic difficulty | Effect on a general method | Paper module | Verifiable role |
|---|---|---|---|
| Cascaded variable dependency | Independent variation propagates violations | Dependency-ordered generation | Reduces infeasibility caused by predecessor decisions |
| Future assignment conflict | Immediate masks check only the current selection | Residual matching check | Preserves conflict-free assignments for later events |
| Decision-shaped or shifting feasible region | Historical candidates or fixed responses fail after change | State-guided repair or adaptive response selection | Restores feasible convergence under updated constraints |
| Expensive per-candidate feasibility evaluation | Exact geometric checks consume most of the search budget | Spatial discretization evaluation | Reduces evaluation time while preserving feasibility accuracy |

Every highlighted module must map to one row. Do not claim that a difficulty is solved when no corresponding module exists.

The Introduction states only first-order modules. Give each module at most one sentence explaining what it checks, generates, or corrects and which capability it restores. Put subchecks, certificate construction, predictive bounds, risk allocation, update equations, and execution order in the method section.

### Invalid algorithm motivations

- `Recently, DRL/evolutionary algorithms have been widely used ...`
- `Because the problem is NP-hard, an intelligent algorithm is adopted.`
- `Traditional methods cannot handle this complex environment.`
- introducing an acronym first and reverse-engineering the motivation;
- calling PPO, a Transformer, attention, or multi-agent control itself the scenario innovation.

Claims involving NP-hardness, convergence, optimality, guaranteed safety, or reduced complexity require model, proof, or experimental evidence. Tag each with a claim type from the reader and terminology contract before keeping it.

## Language and expression

### Prefer concrete causal language

| Prefer | Avoid or qualify | Reason |
|---|---|---|
| `Existing methods assume ...` | `A research gap remains` | States a verifiable boundary |
| `When B changes, X changes Y` | `In a complex dynamic scenario` | Explains why the difficulty arises |
| `This makes the current action affect future feasibility` | `This creates a huge challenge` | Names the changed relation |
| `This paper studies/considers ...` | `This paper is the first to ...` | Avoids unsupported novelty |
| `According to criterion Z, studies fall into A and B` | `Studies approach the topic from many angles` | Declares the classification axis |
| `The controller must jointly determine ...` | `An efficient solution is urgently needed` | Derives the actual decision need |
| `The module checks/corrects/generates ...` | `The module significantly improves ...` | Avoids pre-claiming results |

Do not place internal writing vocabulary such as `storyline`, `narrative tension`, `coordinate system`, `fill the gap`, or `close the loop` in the manuscript prose. State the problem, cause, boundary, and advance directly.

Control sentence burden:

- express one core causal relation per sentence;
- keep one term for one concept;
- expand an abbreviation only at first use;
- avoid long stacked modifiers;
- do not use transition words to insert unrelated topics;
- use `therefore` only for a real causal consequence.

### Functional English sentence patterns

- Background: `X has emerged as a key enabler of ..., where ...` or `<Problem class> arises across ..., requiring ...`
- Narrowing: `However, X remains constrained by ...`
- Classification: `Existing studies can be classified into N kinds of approach according to ..., namely, ...`
- Synthesis: `Across these approaches, ...`
- Target object (`System-Scenario`): `To address this limitation, this study considers ...` and `In this scenario, the controller jointly determines ...`
- Target object (`Task-Formulation`): `To address this limitation, this study formulates <task> as a <problem class> ...`
- Target object (`Algorithm-Mechanism`): `A central bottleneck in solving <problem class> lies in ...`
- Algorithm motivation: `Solving the formulated problem poses ...` or `Adapting existing solvers to this difficulty requires ...`
- Method: `To address this challenge, this study proposes ...`

Use these as functional prompts, not fill-in-the-blank prose. Use each prompt at most once per paper, and only in a paragraph that already has its function. Follow the target paper family on classification placement: omit a classification paragraph in the Introduction when target papers classify the literature exclusively in Related Work (and mark Classification `NOT APPLICABLE` in the scoring table); when target papers classify at a high level in the Introduction and expand along the same axis in Related Work, keep both synchronized.

Avoid:

- `Recently, many researchers have paid increasing attention to ...`
- `It is worth noting that ...`
- `As is well known ...`
- opening every paragraph with `However`;
- repeated `significantly`, `novel`, `efficient`, or `superior` without evidence;
- nominalization that hides the acting subject.

### Transitions

Prefer reusing the prior paragraph's concluding entity or relation:

```text
Prior conclusion: Both scheduling families predetermine the resource allocation for each site.
Next opening: Allowing allocations to follow measured demand requires the controller to determine placement, assignment, and resources jointly.
```

This is clearer than `Based on the above analysis` unless only one immediately preceding problem exists.

Default: the Introduction follows one main line. Each body paragraph opens from the gap or conclusion of the previous paragraph, and no paragraph starts a parallel research line with `On the other hand` or `In addition, another line of research`. Background paragraphs stay general; trigger, threshold, and protocol details belong in the target-object paragraph or later sections. Deviate when the problem genuinely has two coequal difficulties that merge before the proposed object is introduced, and state the merge explicitly. [G-INT-line]

## Contributions

Default: write two or three items ordered along the paper's actual novelty layers under the declared archetype. Do not add a standalone experiment item. Deviate only when the venue explicitly asks for a separate evidence item, and record the reason. [G-INT-contrib]

- **`System-Scenario`:** 1. **Scenario/model** (new operating scenario, architecture, or state process; merge into item 2 if not itself a contribution); 2. **Formulation** (joint decisions and newly modeled coupling, objective, or constraint); 3. **Algorithm** (module and corresponding structural difficulty, closed by one result sentence with its scope).
- **`Task-Formulation`:** 1. **Formulation** (new constrained, dynamic, or multi-objective mathematical formulation for the target task); 2–3. **Algorithm** (core mechanism and integrated solver framework, with the last item closed by one scoped result sentence).
- **`Algorithm-Mechanism`:** 1. **Conceptual insight or theoretical analysis** (or first core mechanism); 2–3. **Core mechanism and framework** (second mechanism or full solver integration, with the last item closed by one scoped result sentence). For a single-mechanism paper, separate its structural/complexity analysis or sub-stage design from the integrated framework rather than adding a scenario or standalone experiment item.

Evidence is not an item of its own. Only conclusions supported by completed experiments, analysis, or proof enter that result sentence.

Write each item as `action + object + bounded distinction/role + evidence scope`.

Avoid:

- treating `first` as a contribution;
- treating use of a standard algorithm as a contribution;
- packing model, algorithm, and experiments into one item;
- claiming superiority in a research idea without results;
- contributions that do not correspond to the preceding problem.

## Hard failures and scoring

### Hard failures

Revise rather than deliver if any applicable item occurs:

1. Opening sentences do not form a complete causal chain.
2. Classification (when present) mixes criteria, overlaps, or uses inconsistent levels.
3. A binary taxonomy does not use complementary values.
4. The Introduction describes two or more papers sequentially.
5. The target scenario, task formulation, or algorithmic bottleneck does not follow from the synthesized boundary.
6. The algorithm appears only because it is popular, general, or the problem is `complex`.
7. A highlighted module has no previously stated structural or algorithmic difficulty.
8. The Introduction includes detailed modeling derivations, internal subchecks, pseudocode, training settings, or detailed experiment results (canonical problem-class definitions, conceptual motivation figures, and high-level capability comparison tables are allowed for non-scenario archetypes when they clarify the bottleneck).
9. `First`, `optimal`, `guaranteed`, or `significantly better` lacks evidence.
10. A citation cannot be traced to direct supporting text at the claimed scope.
11. One citation cluster contains papers supporting different claims.
12. A reference number repeats in the Introduction without an explicit, defensible independent-role exception.
13. The same reference appears twice in one paragraph.
14. A duplicate is hidden by replacing it with a weaker or inaccurate source.
15. (`System-Scenario` only) The scenario paragraph narrates a trigger-to-completion timeline instead of a functional cycle. [G-INT-15]
16. A decision, objective, or constraint is named by a coined compound before its function is stated. [G-INT-16]
17. The same trade-off or gap is explained in full in two paragraphs, unless the second paragraph adds an independent fact (recorded). [G-INT-17]
18. A definite expression has no antecedent in the same paragraph, the preceding paragraph, or standard field terminology. [G-INT-18]

### Scoring table

Score each applicable item from 0 to 2: 0 missing/incorrect, 1 present but vague, 2 clear and evidenced. Mark archetype-inapplicable items `NOT APPLICABLE` and exclude them from the denominator. Require at least **86% of the maximum applicable score** (for example, 28 of 32 when all 16 items apply, 26 of 30 when 1 item is `NOT APPLICABLE`, 25 of 28 when 2 items are `NOT APPLICABLE`) and no hard failure.

| Item | Applicability | Two-point standard |
|---|---|---|
| Importance | All | Background, concrete problem, and field position form a causal argument |
| Focus | All | Hotspot and difficulty narrow to the paper's actual object |
| Classification | All (or `NOT APPLICABLE` if target family classifies exclusively in Related Work) | One criterion, MECE categories, motivation relevance |
| Status synthesis | All | Existing capability and shared limiting condition are explicit |
| Target-object motivation | All | The scenario, task formulation, or algorithmic bottleneck follows naturally from the synthesized boundary |
| Scenario completeness | `System-Scenario` only (`NOT APPLICABLE` otherwise) | Controller, functional cycle, decision types, and coupling are sufficient; trigger and boundary appear only when needed |
| Problem or bottleneck form | All (`System-Scenario` / `Task-Formulation`: decisions, conflicts, constraints; `Algorithm-Mechanism`: exact search/learning/evaluation bottleneck) | Core mathematical/structural difficulty is clear without full modeling or method derivations |
| Algorithm motivation | All | Exact failure of a general method under the scenario, formulation, or bottleneck structure |
| Module mapping | All | Every core module maps to one prior difficulty |
| Paragraph organization | All | One primary advance with clear subordinate centers |
| Citation accuracy | All | Every source directly supports the exact local claim |
| Citation economy | All | Minimal clusters; one primary role per source; zero unjustified repeats |
| Introduction/RW boundary | All | Category-level evidence stays here; paper-level evidence moves to Related Work |
| Expression | All | Concrete actors and causal relations replace vague or inflated prose |
| Terminology and antecedents | All | Decisions and objectives use plain-word names; every coined term is defined by function; every definite expression has an antecedent [G-INT-term] |
| Scale | All | Paragraph and sentence counts fall inside the declared scale range, or each deviation is recorded [G-INT-score-scale] |

### Final reverse audit

Trace backward from the algorithm paragraph:

1. Does each module address a difficulty stated immediately before it?
2. Does that difficulty arise from the scenario workflow, task formulation, or stated algorithmic bottleneck?
3. Does that target object arise from a shared boundary of existing research?
4. Is that boundary supported by a coherent classification or difficulty set?
5. Does each cited source have one verified role in that chain?
6. Can any repeated citation be removed by assigning it to the narrowest supported claim?
7. Is any trade-off or gap explained in full in two paragraphs, and does every entry in the proposition ledger have exactly one home paragraph?

The Introduction is closed only when every answer points to the preceding layer and the citation audit is clean.
