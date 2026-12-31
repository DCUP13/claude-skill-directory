---
id: seed.root
status: active
version: 0.6.5
---

# Semantic Growth Seed Root

## Motivation

Agent-era software development has three main semantic gaps:

```text
G1 Reality Gap:
  user intent <-> real-world need

G2 Understanding Gap:
  user expression -> agent model

G3 Realization Gap:
  agent model -> implementation / behavior
```

User expression is often poor evidence for the real need. The agent must infer
a provisional latent need, but must not treat that inference as true until it is
checked through user-judged scenarios, real-world constraints, or observed
behavior.

## Scope

This root defines the seed's own formal model. It does not define any concrete
project. A project grows its own `FormularDefTree/` from this seed.

## Formal Core: Functional Semantic Growth

Functional Semantic Growth models development as a typed semantic feedback loop:

```text
Evidence -> Candidate Need/Model -> Scenario -> User Judgment -> Refine -> Realize -> Observe -> Evidence
```

In short:

```text
E_t -> (N_hat_t, M_t) -> Q_t -> J_user(Q_t) -> M_{t+1} -> C_impl -> I_t -> B_t -> E_{t+1}
```

where:

```text
Evidence
  User expression, existing code, runtime behavior, tests, traces, docs, and
  historical decisions.

N_hat
  Agent-inferred provisional latent need. It is useful for thinking, but is not
  confirmed until checked by scenarios, constraints, or behavior.

Model
  A local semantic abstraction with source of truth, state, transitions,
  projection, invariants, loss, and implementation bridge.

Scenario
  A concrete user-checkable query generated from need/model uncertainty.

User Judgment
  The user's decision over concrete scenarios. This is the oracle signal for
  intent alignment; the user need not understand the formal model.

Refine
  A need/model update that explains new evidence while preserving parent
  contracts.

Realize
  Implementation through bridge specs, typed IR, tests, harnesses, and review.

Observe
  Runtime/user-visible behavior fed back as new evidence.
```

The seed's job is not to formalize everything. Its job is to force the agent to
separate data, functions, projection, loss, and bridge before code becomes the
de facto model.

## Development Situation

Define a development situation as:

```text
S = (W, N, E, M, I, B)
```

where:

```text
W  RealWorld: domain facts and constraints.
N  Need: latent goal or desired effect.
E  Expression: natural-language or example evidence.
M  Model: explicit semantic abstraction.
I  Implementation: code, tests, runtime, storage, CI.
B  Behavior: observed results, failures, metrics, feedback.
```

The loss surfaces are:

```text
Core:
  G1 = Reality Gap
  G2 = Understanding Gap
  G3 = Realization Gap

Diagnostic refinements:
G_WN: World <-> Need gap
  desired effect may not fit reality. Refines G1.

G_NE: Need -> Expression gap
  latent need is lossy in language. Refines G1/G2.

G_EM: Expression -> Model gap
  agent may choose the wrong abstraction. Refines G2.

G_MI: Model -> Implementation gap
  code may follow host bias instead of model. Refines G3.

G_IB: Implementation -> Behavior gap
  behavior may drift under runtime pressure. Refines G3.
```

FSG manages these gaps by maintaining a living `FormularDefTree`:

```text
T = (V, root, parent, node, refine, validate, evolve)
```

where each node is self-contained:

```text
node = (
  motivation,
  scope,
  snapshot_scope,
  parent_contract,
  quint_style_kernel,
  design_formular,
  implementation_formular,
  refinement_map,
  gap_d_i?,
  non_refinements?,
  validation?
)
```

The minimal local model inside a node should be functional:

```text
M_v = (
  K_v,
  D_v,
  I_v,
  alpha_v,
  beta_result_v,
  gap_d_i_v,
  invariants_v,
  validation_v
)
```

where:

```text
K_v = Quint-style kernel:
  evidence, event, state, effect, error, observation, transition,
  invariants, equivalence/refinement, and counterexample shape

D_v = design formular:
  abstract input/state/event -> abstract state/output/error

I_v = implementation formular:
  concrete input/state/event -> concrete state/output/error

alpha_v = state/input/event refinement maps:
  concrete state/input/event -> abstract state/input/event

beta_result_v = result refinement map:
  concrete state/output/error -> abstract state/output/error
```

The desired abstraction shape is:

```text
semantic_kernel = (Evidence, Event, State, Effect, Error, Step, Obs, Inv, Eq, Counterexample)
behavior = projection(transition*(normalize(evidence)))
beta_result_v(I_v(x, s, e)) refines D_v(alpha(x), alpha(s), alpha(e))
```

The seed should help agents move from surface phrases to this kind of functional
kernel before implementation begins.

## Root Operators

Each child workflow is an operator over `S` and the project tree `T`.

```text
legacy_as_is:
  (I_scope, Evidence) -> I_as_is

scenario_oracle:
  (E, W?, M?, U) -> (N_hat, Q, J_user, Constraint)

model_abstraction:
  (constraints, implementation_formular?, candidates) -> selected_model

semantic_change:
  (M_old, ΔW|ΔN|ΔE, Goal) -> (M_new?, ΔM, Impact)

model_to_code:
  M -> C_impl

storage_schema:
  M_project -> T_files
```

## Invariants

All child workflows inherit these invariants:

```text
I1. Lightweight Default
    Do not create a heavy process unless the risk justifies it.

I2. Evidence Before Target
    For existing systems, first record current facts as Implementation I before
    proposing or changing Design D. I is evidence, not authority for D.

I3. Scenario Before Formality
    If user intent is unclear, ask concrete scenarios instead of asking the user
    to understand formal machinery.

I4. Model Before Code
    Semantic changes should pass through explicit model/artifact updates before
    production implementation.

I5. Locality
    Attach definitions, debt, and validation to the smallest relevant node.

I6. Refinement
    Child abstractions must preserve parent guarantees. If they cannot, record a
    semantic change at the parent.

I7. Explicit Gap / Debt
    If implementation behavior is retained but no longer matches the target
    abstraction, record `Gap(D, I)` or debt instead of silently normalizing it.

I8. Validation Proportional To Risk
    Use examples, property tests, Alloy, Quint, or harnesses only when the gap is
    risky enough to justify them.

I9. Project Facts Stay Local
    This skill defines how to grow a tree. The concrete tree lives in the
    project's `FormularDefTree/`.

I10. Precise Formulars Before Prose
    Use functions, relations, state machines, transition tables, invariants,
    and refinement equations when possible. Prose explains; it should not
    replace the local formular.

I11. Snapshot Awareness
    `tree.yml` records the default repository snapshot for implementation
    formulars. Stale implementation formulars must not support correctness
    claims.

I12. Quint-Style Kernel Before Code
    Nontrivial nodes should expose syntax/evidence, semantic domain, transition
    judgment, projection, laws, equivalence/refinement, and counterexample
    shape before code mapping.
```

## Child Workflows

```text
legacy_as_is       handles G_IB / existing implementation -> I_as_is
scenario_oracle    handles G_WN and G_NE
model_abstraction  handles G_EM
semantic_change    handles changing W/N/E and its effect on M
model_to_code      handles G_MI and G_IB
storage_schema     stores T with minimal friction
```
`semantic-growth-seed` is the reusable workflow; the project tree lives in
`FormularDefTree/`.
