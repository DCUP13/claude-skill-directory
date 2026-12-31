---
id: seed.model_abstraction
parent: seed.root
status: active
version: 0.4.3
---

# Model Abstraction

## Motivation

Choose the right computational structure, not more prose.

In the root model, this node reduces `G_EM`: the gap between user expression and agent model.

## Scope

Use when a feature or module needs a better abstraction, or current names hide the true structure.

## Parent Contract

```text
I1 Lightweight Default
I4 Model Before Code
I5 Locality
I6 Refinement
```

## Formal Operator

```text
model_abstraction : (constraints, implementation_formular?, candidates) -> selected_model
```

Selected model must expose: source, state, alphabet, transitions, projection, invariants, loss, bridge, and parent refinement.
Implementation formulars are evidence, constraints, or counterexamples. They do
not select the model unless their mechanism is semantically justified by the
parent contract, user goal, or scenarios.

Rule:

```text
Prefer an existing abstraction when one fits. Choose the smallest abstraction or combination that explains the hard cases with the fewest ad hoc exceptions.
```

## Procedure

1. De-name domain terms into structural signatures.
2. Recall existing abstractions before inventing one.
3. Ask: source, state, transition, projection, loss, bridge.
4. Separate roles: core algorithm, persistence, projection, bridge, validation.
5. Test candidates against scenarios and future pressure.
6. Record the chosen abstraction in the node.

## Existing Abstraction Search

```text
linear stream + nested structure + online boundary handling -> parser / grammar / stack / shift-reduce
append-only facts + current derived view                   -> event sourcing / materialized view
current focus inside a tree + parent/sibling context       -> zipper
rollback / fork / snapshots                                -> persistent data structure / MVCC / checkpoint replay
incremental recomputation                                  -> dataflow / incremental computation
constraints over many choices                               -> SAT / SMT / constraint solving
authority / permission boundary                            -> capability model / effect system
```

These are recall handles, not answers. Accept a candidate only when its objects and operations line up with the problem.

## Output Format

```text
Surface:
  User/domain phrase before abstraction.

Structural Signature:
  Inputs, state, transitions, projection, invariants, loss.

Candidate Abstractions:
  Existing algorithms, data structures, or mathematical models considered.

Fit Check:
  Why the chosen abstraction fits hard cases better than rejected candidates.

Selected Kernel:
  Normal form -> semantic state -> transition -> projection -> behavior.

Bridge:
  How implementation evidence enters the semantic model.
```

## Fit Check

```text
Inputs:
  What does the algorithm consume?

State:
  What state does it maintain?

Operations:
  What are the primitive transitions?

Output / Projection:
  What does it produce for users or downstream code?

Boundary Cases:
  Which hard cases become natural instead of ad hoc?

Mismatch:
  Which parts of the current problem are not covered?
```

Reject a candidate if it only matches vocabulary but not operations.

## Role Separation

```text
core algorithm: the main semantic transformation.
persistence: how facts are stored and replayed.
projection: how internal state becomes visible behavior.
bridge: how host/runtime objects enter the model.
validation: how edge cases are checked.
```

## Surface To Kernel Transfer

```text
surface:
  User-facing phrase or metaphor.

structural signature:
  Inputs, state, transitions, projection, invariants, loss.

candidate abstractions:
  Mature algorithms, data structures, or mathematical models whose objects and operations match the signature.

selected kernel:
  normal form -> semantic state -> transition -> projection -> behavior

bridge:
  host evidence -> semantic event/object -> model transition
```

Optional calibration: read `references/nodes/spine_lr0_example/node.md` only to
calibrate abstraction depth or for stream/nesting problems where the fit may be
similar.

The chosen model is only accepted when the functional chain is explicit.

## Invariants

```text
Do not accept product nouns as semantic atoms without inspection.
Do not accept surface metaphors as models until they have a functional chain.
Do not invent a local algorithm before checking mature existing abstractions.
Do not cargo-cult a famous algorithm; require object/operation fit.
Prefer the model that explains boundary cases with fewer ad hoc rules.
Keep the abstraction local unless it changes parent invariants.
Record why rejected candidate models fail.
If the chosen abstraction changes parent guarantees, escalate to semantic_change.
```

## Escalation

If a candidate needs tool support, use validation proportional to risk: Hypothesis/proptest for generated examples, Alloy for relations, Quint for state traces.
