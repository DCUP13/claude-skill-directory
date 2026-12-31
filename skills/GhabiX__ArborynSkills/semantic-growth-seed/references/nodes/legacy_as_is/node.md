---
id: seed.legacy_as_is
parent: seed.root
status: active
version: 0.2.2
---

# Legacy As-Is Bootstrap

## Motivation

Existing projects often lack a `FormularDefTree/`. Before changing them,
capture how the relevant module currently behaves as an implementation
formular.

In the root model, this node handles the case where `I` already exists but `M`
is missing, stale, or implicit.

## Scope

Use for legacy or long-lived codebases. Do not formalize the whole project.
Cover only the current change-relevant subtree.

## Parent Contract

Inherited root invariants:

```text
I1 Lightweight Default
I2 Evidence Before Target
I5 Locality
I9 Project Facts Stay Local
```

This node must not invent a target abstraction before recording current facts.
It may record Design as `unknown` or `candidate`; otherwise it emits
Implementation I only.

## Formal Operator

```text
legacy_as_is : (I_scope, Evidence) -> I_as_is
```

where:

```text
I_scope
  The implementation slice relevant to the current task.

Evidence
  Code, tests, docs, logs, history, user statements.

I_as_is
  A minimal implementation formular for current inputs, state, events,
  transitions, projection, failures, invariants, debts, and ambiguities.
```

The operator must classify each nontrivial behavior:

```text
behavior ∈ { intended, accidental, bug, unknown, debt }
```

## Inputs

- User goal or module of interest.
- Relevant code, tests, docs, logs, history.
- Existing `FormularDefTree/`, if present.

## Outputs

A minimal node update with:

```text
Motivation
Snapshot Scope
Implementation Formular
Invariants
Gap(D, I) / Known Non-Refinements / Debt
Code Mapping
```

## Output Format

```text
Motivation:
  Why this module exists.

Snapshot Scope:
  Tree-level repo id plus paths covered by this node.

Implementation Formular:
  I_node : Input_impl x State_impl x Event_impl -> State_impl x Output_impl | Error_impl
  Input_impl:
  State_impl:
  Event_impl:
  Transition_impl:
  Projection_impl:
  Failure_impl:
  Code carriers:

Invariants:
  What must stay true.

Gap(D, I) / Known Non-Refinements / Debt:
  Suspicious, brittle, accidental, buggy, or unclear behavior with evidence.

Code Mapping:
  Main files, tests, and entry points.
```

## Procedure

1. Identify the change-relevant module.
2. Read code/tests/docs only within that scope.
3. Check tree-level repository snapshot metadata.
4. Record the current implementation formular: input, state, events,
   transition, projection, failure, and invariants.
5. Classify suspicious behavior as intended, accidental, bug, unknown, or debt.
6. Ask for user decision only when ambiguity blocks progress.

## Invariants

- Old code is evidence, not automatic authority.
- Do not propose a Design Formular unless there is a concrete goal; otherwise
  mark it `unknown` or `candidate`.
- Do not freeze accidental behavior as a requirement.
- Every implementation formular claim should have evidence or be marked unknown.
- The result should be small enough to guide the current change.

## Escalation

If the user wants a new behavior, continue with `semantic_change` or
`model_abstraction`.
