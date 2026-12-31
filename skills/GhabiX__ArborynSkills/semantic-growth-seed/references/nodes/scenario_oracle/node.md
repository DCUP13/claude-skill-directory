---
id: seed.scenario_oracle
parent: seed.root
status: active
version: 0.1.2
---

# Scenario Oracle Loop

## Motivation

Users often cannot express what they really need. Natural language is poor,
partial evidence, so the agent should infer a provisional latent need and
clarify it through concrete scenarios.

In the root model, this node reduces `G_WN` and `G_NE`: the gap between real
world, latent need, and user expression.

## Scope

Use when requirements are underspecified, disputed, or likely to hide boundary
cases.

## Parent Contract

Inherited root invariants:

```text
I1 Lightweight Default
I3 Scenario Before Formality
I5 Locality
```

This node must translate formal uncertainty into user-checkable concrete cases.

## Formal Operator

```text
scenario_oracle : (E, W?, M?, U) -> (N_hat, Q, J_user, Constraint)
```

where:

```text
E
  User expression as noisy evidence.

W?
  Optional real-world/domain context.

M?
  Optional current candidate model.

U
  Uncertainty set: ambiguous concepts, missing boundaries, conflicting goals.

N_hat
  Agent-inferred provisional latent need.

Q
  Scenario question.

J_user
  User's judgment over expected behavior.

Constraint
  A model or implementation constraint derived from user judgment.
```

The loop shrinks candidate semantics:

```text
V_{t+1} = { m ∈ V_t | m satisfies Constraint_t }
```

## Inputs

- User description.
- Existing implementation formular or domain context.
- Candidate interpretations.

## Outputs

Small scenario set with user-oracle decisions:

```text
Candidate need
Typical case
Boundary case
Counterintuitive case
User decision
Derived constraint
```

## Output Format

```text
Candidate Need:
  Agent's inferred latent need, stated as provisional.

Open Question:
  The ambiguous concept.

Scenario:
  Concrete situation the user can judge.

Options:
  Two or three possible expected behaviors.

User Decision:
  The selected behavior.

Derived Constraint:
  Model or implementation rule implied by the decision.
```

## Procedure

1. Infer the provisional latent need from expression, context, and constraints.
2. Extract ambiguous concepts and risky assumptions.
3. Generate a few concrete scenarios, not abstract questionnaires.
4. Ask the user to choose expected behavior.
5. Translate decisions into constraints or invariants.
6. Feed the constraints into model abstraction or semantic change.

## Invariants

- Do not ask the user to understand formal machinery.
- Do not treat inferred need as confirmed before user or behavior validation.
- Scenario questions should be answerable from product intuition.
- Each decision should shrink the candidate model space.
- Prefer 2-4 high-information scenarios over broad questionnaires.
- If a scenario changes a previous decision, record semantic change instead of hiding conflict.

## Escalation

If decisions imply a new abstraction, continue with `model_abstraction`.
