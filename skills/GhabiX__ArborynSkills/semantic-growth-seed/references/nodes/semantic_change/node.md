---
id: seed.semantic_change
parent: seed.root
status: active
version: 0.1.3
---

# Semantic Change

## Motivation

Requirements evolve. Sometimes a new request changes concept definitions, not
just code behavior.

In the root model, this node handles changes in `W`, `N`, or `E` that invalidate
existing `M`.

## Scope

Use when a new goal breaks an old assumption or makes a module's abstraction no
longer elegant.

## Parent Contract

Inherited root invariants:

```text
I1 Lightweight Default
I4 Model Before Code
I6 Refinement
I7 Explicit Gap / Debt
```

This node must make concept changes explicit before implementation changes.

## Formal Operator

```text
semantic_change : (M_old, ΔW|ΔN|ΔE, Goal) -> (M_new?, ΔM, Impact)
```

where:

```text
M_old
  Existing model node or subtree.

ΔW|ΔN|ΔE
  Change in real-world constraints, user need, or user expression.

Goal
  Desired real-world effect.

ΔM
  Semantic delta: assumptions broken, objects changed, invariants changed.

Impact
  Classification over affected nodes and code paths.
```

Impact classification:

```text
Impact(x) ∈ { must_change, defer_with_debt, no_change, need_user_decision, migration_required }
```

## Inputs

- New user goal.
- Existing node design/implementation formulars and invariants.
- Broken assumptions or new scenarios.

## Outputs

Semantic impact summary:

```text
Goal
Broken Assumption
Must Change
Can Defer With Debt
No Change
Migration / Compatibility if needed
```

## Output Format

```text
Goal:
  The real-world effect the user wants.

Broken Assumption:
  Existing node assumption that no longer holds.

Semantic Delta:
  Local / parent / root-level concept change.

Must Change:
  Required changes for correctness.

Can Defer With Debt:
  Acceptable temporary gaps and their risk.

No Change:
  Parts still covered by existing invariants.

Migration:
  Old data, traces, APIs, or tests needing handling.
```

## Procedure

1. State the real-world effect the user wants.
2. Identify which assumption is broken.
3. Decide whether the change is local node, parent, or root level.
4. Split impact into Must Change, Defer With Debt, and No Change.
5. Update the Design Formular, Refinement Map, and Gap(D, I) / Known
   Non-Refinements / Debt in the relevant node.

## Invariants

- Explain motivation before listing changes.
- Do not call everything debt; debt is an intentional `Gap(D, I)`.
- Do not force broad rewrites when a local semantic update is enough.
- If a child can no longer refine its parent, update or version the parent.
- Must Change items are correctness requirements, not polish.

## Escalation

If implementation must change, continue with `model_to_code`.
