---
id: seed.model_to_code
parent: seed.root
status: active
version: 0.2.5
---

# Model To Code Alignment

## Motivation

A good model can still be misimplemented if code follows host objects instead of semantic objects.

In the root model, this node reduces `G_MI` and watches `G_IB`.

## Scope

Use when implementing or reviewing code against a formal/module abstraction.

## Parent Contract

Inherited root invariants:

```text
I4 Model Before Code
I5 Locality
I6 Refinement
I8 Validation Proportional To Risk
```

This node must convert a model into implementation constraints instead of
trusting natural-language memory.

## Formal Operator

```text
model_to_code : M -> C_impl
```

where:

```text
M
  Semantic node model.

C_impl
  Implementation contract: bridge spec, typed IR, one-way boundary, derived
  tests, harness, and review questions.
```

Correctness target:

```text
beta_result(step_impl(x_impl, s_impl, e_impl))
  refines step_model(alpha_input(x_impl), alpha_state(s_impl), alpha_event(e_impl))
```

or for durable/interrupted operations:

```text
recovered_or_committed(s_impl) maps to a valid model state under alpha_state,
or the implementation is explicitly fail-closed.
```

## Output Format

```text
Model Rule:
  Invariant, grammar rule, or transition.

Host Bias:
  Host objects likely to pull implementation off-model.

Bridge Spec:
  Host evidence -> semantic event/object.

Typed IR:
  Types or builders that make illegal states hard to represent.

Derived Tests:
  Positive and negative cases.

Review Questions:
  Checks that prove refinement.

Implementation Closure:
  Model Rule -> Boundary Adapter -> Typed IR -> Core Transition/Projection
  -> Tests/Harness -> Review -> Observed Behavior
```

## Procedure

1. Identify host objects that may bias implementation.
2. State the model rule that implementation must refine.
3. Define the boundary adapter: host evidence -> semantic IR.
4. Keep core transition/projection over semantic IR, not host objects.
5. Derive positive/negative tests and harness checks from invariants and transitions.
6. Review by model-rule refinement, then observe behavior as new evidence.

## Invariants

- Do not jump from high-level model directly into production code.
- Do not let host API objects become semantic atoms.
- Every shortcut that bypasses semantic IR must be listed as forbidden or debt.
- E2E tests do not replace bridge/adapter/runtime conformance checks.
- Tests should include negative cases.
- Harness checks should exercise the semantic boundary, not only public happy paths.
- Review findings should cite the violated model rule.

## Escalation

If the model is unclear, return to `model_abstraction`. If user intent is
unclear, return to `scenario_oracle`.
