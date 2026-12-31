---
id: root
status: active
version: 0.1.3
---

# Root FormularDef Node

## Motivation

Why this project or subsystem exists.

## Scope

What this root covers and what it does not cover.

## Snapshot Scope

Root scope for the tree-level repository snapshot recorded in `tree.yml`.

```text
repo: project
paths:
  - .
status: current|needs_catchup|stale|unknown
```

## Parent Contract

Root has no parent.

## Quint-Style Kernel

Top-level project semantics should be stated as a Quint-style state machine
before code mapping. Default to `quint-pseudo` inside Markdown. Do not create a
real `.qnt` file unless the user explicitly asks for executable Quint modeling
or validation.
Unless labeled implementation-specific, this is the Design kernel.

```quint-pseudo
module root {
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

Define project evidence, events, abstract state, observable behavior,
transition, invariants, equivalence/refinement, and counterexample shape.

## Design Formular

Top-level intended semantics.

```text
D_root : Input_abs x State_abs x Event_abs -> State_abs x Output_abs | Error_abs
```

Define evidence source, abstract state, transition, projection, invariants,
loss, and allowed child refinement space.

## Implementation Formular

Observed top-level implementation behavior at the tree-level snapshot.

```text
I_root : Input_impl x State_impl x Event_impl -> State_impl x Output_impl | Error_impl
```

Classify important behavior as intended, accidental, bug, unknown, or debt.

## Refinement Map

How implementation-level project facts map to the root design formular.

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

Root-local obligation:

```text
beta_result(I_root(x, s, e))
  refines D_root(alpha_input(x), alpha_state(s), alpha_event(e))
```

## Invariants

Relationships that must remain true in both design and implementation.

## Gap(D, I) / Known Non-Refinements / Debt

Known design debts, implementation drift, brittle behavior, or unclear
assumptions.

## Scenarios

Key user or system scenarios.

## Decisions

Important semantic decisions.

## Refinement To Parent

Root has no parent.

## Validation

Project-level scenarios, reference model, harness, property tests, review
checks, or formal tool results, if any.

Validation Choice:
  none / examples / review / property tests / harness / Alloy / Quint

Reason:
  Why this is the lightest sufficient check.

Result:
  Pass, counterexample, open risk, or link to validation evidence.

## Code Mapping

Primary code and tests governed by this node. Keep semantics in the formular
sections above.

## Evolution Log

Important semantic changes and snapshot catchups.
