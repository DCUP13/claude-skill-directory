---
name: write-methods
description: Use when drafting, revising, or auditing an engineering-paper Method, Proposed Algorithm, or Solution section, especially when model-to-algorithm traceability, novelty boundaries, constraint semantics, executable pseudocode, deployment behavior, or complexity analysis are weak, including evolutionary and reinforcement-learning methods.
---

# Write Methods

## Purpose

Explain a method as an executable solution to the previously formulated problem. Every representation, operator, network, loss, repair, fallback, and loop must answer a stated model or search difficulty. Separate inherited machinery from the new mechanism and bound novelty claims to verifiable differences.

## Required resources and routing

1. Always read [the paper archetypes guide](references/core/paper-archetypes.md) first and declare one archetype (`System-Scenario`, `Task-Formulation`, or `Algorithm-Mechanism`).
2. Always read [the core contract and quality gates](references/core/contract-and-quality-gates.md) in full.
3. Always read [the reader and terminology contract](references/core/reader-and-terminology-contract.md).
4. Read [the house-style card](references/styles/house-style-card.md) unless the user names another venue or team style. It governs author voice, sentence rhythm, connectives, section and subsection titles, paragraph openers, captions, and equation lead-ins, and it overrides the generic example sentences of this skill where they differ. When drafting or revising, also read Sections 8, 9, and 13 (titles, algorithm openers, captions and equation lead-ins) of [the full team house style](references/styles/team-house-style.md); read its other sections only when the card's last table names them.
5. Read [the Chinese manuscript adapter](references/languages/zh.md) when the manuscript is written in Chinese.
6. For population-based, Pareto, constrained, or dynamic evolutionary optimization, read [the evolutionary-algorithm route](references/methods/evolutionary-algorithms.md).
7. For MDP or POMDP, value-based, policy-gradient, actor-critic, single-agent, multi-agent, or RL-assisted optimization / hyper-heuristic learning, read [the reinforcement-learning route](references/methods/reinforcement-learning.md).
8. Read [the MEC domain pack](references/domains/mec.md) only when the target problem is MEC or a directly adjacent edge-computing system. It also holds the MEC order-of-magnitude scale table; when no domain pack matches, use the non-MEC weak prior in [the paper archetypes guide](references/core/paper-archetypes.md).
9. When several routes apply (for example, RL-assisted evolutionary optimization), read all applicable references and state which component each route governs.
10. Run [the fingerprint script](scripts/style_fingerprint.py) on the draft before delivery when Python is available, with the ranges of the scale statement as `--scale` and the term ledger as `--terms`. `--spine --section method` prints the paragraph-opening sentences for the center-sentence audit.

## Workflow

### 1. Recover the method contract

Declare the paper archetype, then read the formulation or problem definition and identify the decision variables, state or observations, objectives, constraints, decision cadence (when dynamic), uncertainty, and operational owner (when modeled). Then build:

| Method component | Model or search/evaluation difficulty | Inputs | Outputs | Constraints handled | Novel or inherited | Evidence |
|---|---|---|---|---|---|---|

A component without a model-side or search/learning/evaluation-bottleneck purpose is unjustified. A formulated decision without a representation or output is unimplemented.

### 2. Bound novelty

Create a novelty ledger that separates standard family machinery, adapted machinery, and genuinely new mechanisms. For each claimed novelty, record its closest baseline, exact operational difference, model-side or algorithmic bottleneck reason, and experimental isolation. Do not rename a standard operator and present it as a contribution.

### 3. Establish the executable map

Before details, state:

- what the solver receives;
- how physical or problem-domain decisions (and search-level actions, if hyper-heuristic) are represented;
- where feasibility is constructed, repaired, masked, penalized, or checked;
- how objectives, fitness, reward, or losses use the problem definition or model;
- which component updates which state or population;
- termination or training completion;
- what solution, approximation set, or action is returned or executed;
- what happens when no feasible output is available.

Use subsection order (or a two-section layout splitting core mechanism/concept from full framework in `Algorithm-Mechanism` / `Task-Formulation` papers) that follows execution or data flow.

### 4. Explain components by contract

For each component, write:

`difficulty -> role -> inputs -> transformation -> output -> downstream consumer -> boundary`

Define equation symbols locally and explain why the transformation is appropriate for the stated structure. Do not rederive physical or formulation equations already established earlier; cite or cross-reference them when computing objectives, fitness, reward, or feasibility.

### 5. Make pseudocode and prose agree

Pseudocode must expose initialization, loop bounds, conditionals, state updates, feasibility handling, termination, and returned output. Every named step must have defined inputs and effects. Prose may explain purpose and semantics, but must not introduce operations absent from the pseudocode.

### 6. State deployment and fallback behavior

Match closure to the declared archetype:
- **`System-Scenario` (online physical/service control):** name the executor, execution location, cadence, required observations, offline and online phases, synchronization or communication needs, output consumed by the system, computational deadline, and safe fallback when infeasible.
- **`Task-Formulation` / `Algorithm-Mechanism` (offline or in-loop solver):** state the solver input, termination budget, returned artifact (such as an approximate Pareto front, best feasible candidate under a stated rule, or augmented dataset), how an empty feasible set is handled, and whether any learned selector is trained offline vs updated online.

### 7. Derive complexity honestly

Define size parameters before using them. Derive time and space complexity by nested loops and dominant operations, including feasibility checks, simulation or model evaluation, sorting, archive operations, network inference or training, and inter-agent communication when applicable. Distinguish offline training or planning from online inference or decision time.

### 8. Run the selected gates

Apply the core traceability, novelty, executability, feasibility, deployment, complexity, and claim gates. Then apply every relevant method-family route and the selected domain pack. Verify exact correspondence among the model, equations, pseudocode, implementation description, and claimed evidence.

## Reader gates (check before delivering)

1. Every coined term is defined by function at first use (T); no variable-like names for decisions or objectives.
2. Every definite expression has an antecedent (A); every action has a purpose or a cost (Q).
3. Each proposition has one home (D); each universal or negative claim is tagged and supported (C).
4. Length is inside the declared scale range, or the deviation is recorded (S).
5. Sentence rhythm and connectives are inside the house-style band, or each remaining flag and its reason are listed in the delivery note, not in the manuscript (R).
6. Ledgers and notes stay out of the manuscript (H).

## Output constraints

- Match the manuscript's notation, terminology, language, and citation style.
- Preserve correct standard machinery and identify it as inherited.
- Keep ledgers, term tables, and audit notes out of the manuscript text and appendices unless the user asks for them.
- When auditing, report contract failures before stylistic issues.
- Do not change the system model, experiments, bibliography, or code unless authorized.

