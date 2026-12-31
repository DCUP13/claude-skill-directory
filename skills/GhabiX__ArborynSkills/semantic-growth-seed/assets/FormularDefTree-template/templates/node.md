---
id: <node-id>
parent: <parent-node-id>
status: draft
version: 0.1.3
---

# <Node Name> FormularDef Node

## Motivation

What real-world need this node serves.

## Scope

What this node governs and what it does not govern.

## Snapshot Scope

Which part of the tree-level repository snapshot this node describes.

```text
repo: <repo-id>
paths:
  - <code-or-doc-path>
status: current|needs_catchup|stale|unknown
```

Do not duplicate commit metadata here unless this node intentionally describes
a different repository snapshot than `FormularDefTree/tree.yml`.

## Parent Contract

Parent motivation, scope, invariants, and allowed refinement space this node
must preserve.

## Quint-Style Kernel

Describe this node as a small Quint-style state machine before describing code.
Default to `quint-pseudo` inside Markdown. Do not create a real `.qnt` file
unless the user explicitly asks for executable Quint modeling or validation.
Unless labeled implementation-specific, this is the Design kernel.

```quint-pseudo
module <node_name> {
  type Evidence = ...
  type Event = ...
  type State = ...
  type Effect = ...
  type Error = ...
  type Obs = ...

  pure def obs(s: State): Obs = ...

  action step(s: State, e: Event):
    Either[(State, Effect), Error] = ...

  pure def inv(s: State): bool = ...
}
```

The kernel must make explicit:

```text
Evidence:
Event:
State:
Effect:
Error:
Observation:
Transition:
Invariants:
Equivalence / Refinement:
Counterexample Shape:
```

Prefer algebraic data types, inference rules, transition tables, equations, and
refinement maps over prose. Use prose only to explain the symbols.

## Design Formular

Target or intended local semantics.

```text
D_node : Input_abs x State_abs x Event_abs -> State_abs x Output_abs | Error_abs
```

Define:

```text
Input_abs:
State_abs:
Event_abs:
Transition_abs:
Projection_abs:
Invariants_abs:
Failure_abs:
```

If there is no approved target yet, write `unknown` or `candidate` explicitly.

## Implementation Formular

Observed current implementation behavior at the recorded snapshot.

```text
I_node : Input_impl x State_impl x Event_impl -> State_impl x Output_impl | Error_impl
```

Define:

```text
Input_impl:
State_impl:
Event_impl:
Transition_impl:
Projection_impl:
Failure_impl:
Code carriers:
```

Classify nontrivial behavior as intended, accidental, bug, unknown, or debt.

## Refinement Map

How implementation objects map to design objects.

```text
alpha_state(State_impl) = State_abs
alpha_input(Input_impl) = Input_abs
alpha_event(Event_impl) = Event_abs
beta_output(Output_impl) = Output_abs
beta_error(Error_impl) = Error_abs

beta_result(Ok(s_impl', out_impl)) =
  Ok(alpha_state(s_impl'), beta_output(out_impl))

beta_result(Err(err_impl)) =
  Err(beta_error(err_impl))
```

Required local obligation:

```text
beta_result(I_node(x, s, e))
  refines D_node(alpha_input(x), alpha_state(s), alpha_event(e))
```

If the obligation is not proven, state the remaining proof or review obligation.

## Invariants

Relationships that must remain true in both design and implementation.

## Gap(D, I) / Known Non-Refinements / Debt

Observed mismatches, brittle implementation details, stale assumptions, or
places where `I_node` does not refine `D_node`.

## Scenarios

Important typical and boundary scenarios.

## Decisions

Important semantic decisions.

## Refinement To Parent

How this node preserves or refines the parent contract. If it cannot, record a
semantic change at the parent.

## Validation

Local scenarios, reference model, harness, property tests, review checks, or
formal tool results that validate this node's abstraction.

Validation Choice:
  none / examples / review / property tests / harness / Alloy / Quint

Reason:
  Why this is the lightest sufficient check.

Result:
  Pass, counterexample, open risk, or link to validation evidence.

## Code Mapping

Related production code and tests. Keep this as an index; semantics belong in
the formular sections above.

## Evolution Log

Important semantic changes and snapshot catchups.
