---
id: seed.storage_schema
parent: seed.root
status: active
version: 0.2.2
---

# FormularDefTree Storage Schema

## Motivation

Store project formular definitions in a lightweight, reviewable,
tool-readable tree.

In the root model, this node defines how `M` is serialized into a project-local
tree `T` without turning the process into heavy documentation.

## Scope

Use when initializing or updating `FormularDefTree/` layout.

## Parent Contract

Inherited root invariants:

```text
I1 Lightweight Default
I5 Locality
I9 Project Facts Stay Local
```

This node must preserve a minimal, stable representation of the project tree:
tree-level repository snapshot metadata, node-local formulars, and explicit
refinement relations.

## Formal Operator

```text
storage_schema : M_project -> T_files
```

where:

```text
M_project
  Project's FormularDefTree model.

T_files
  `FormularDefTree/` files: tree.yml, node.md files, optional validation.
```

Representation invariant:

```text
tree.yml gives stable identity, links, and repository snapshot metadata;
node.md gives local Design/Implementation Formulars and refinement obligations;
validation/ gives bulky evidence.
parent/children links define refinement, not file ownership.
```

## Minimal Layout

```text
FormularDefTree/
  README.md
  tree.yml
  nodes/
    root/
      node.md
    <semantic-path>/
      node.md
      <child>/
        node.md
  templates/
    node.md
```

Do not create extra directories until they are needed.

## `tree.yml`

Keep it small. It is the default place for repository snapshot metadata:

```yaml
version: 0
root: root
repositories:
  project:
    path: .
    commit: unknown
    branch: unknown
    dirty: unknown
    captured_at: unknown
nodes:
  root:
    path: nodes/root/node.md
    status: active
    version: 0.1.0
    children: []
```

Optional fields:

```text
parent
code
tests
validation
```

Default rule:

```text
One tree-level snapshot is enough for normal projects.
Do not repeat commit metadata in every node.
```

Node-level commit metadata is only for explicit exceptions: a different repo,
vendored snapshot, generated artifact snapshot, or historical comparison.

## Node Rule

`node.md` contains definition and lightweight notes. Prefer Quint-style
semantic kernels and unambiguous formulars over prose:

```text
quint-pseudo kernel:
  Evidence
  Event
  State
  Effect
  Error
  Observation
  Transition
  Invariants
  Equivalence / Refinement
  Counterexample Shape
function signature
state variables
event alphabet
transition relation/table
projection
invariants
pre/postconditions
refinement equation
```

`validation/` contains large evidence: reference model notes, harness results,
property tests, formal tool experiments, counterexamples.

Every non-root node should state:

```text
Snapshot Scope
Parent Contract
Quint-Style Kernel
Design Formular
Implementation Formular
Refinement Map
Gap(D, I) / Known Non-Refinements / Debt
Refinement To Parent
Validation
```

Local validation proves the local abstraction. If it breaks parent invariants,
record `semantic_change` at the parent instead of hiding the conflict.

Each node should record a validation choice:

```text
Validation Choice:
  none / examples / review / property tests / harness / Alloy / Quint
Reason:
  Why this is the lightest sufficient check for this node.
Result:
  Pass, counterexample, open risk, or link to validation evidence.
```

Do not create `scenarios/`, `decisions/`, or `debts/` directories by default.
Use sections in `node.md` first.

## Invariants

- `tree.yml` is an index, not a long design document.
- `tree.yml` owns the default repository snapshot metadata.
- Node id should be stable even if paths move.
- Each node should be analyzable without reading sibling nodes.
- Child nodes must preserve or explicitly challenge parent invariants.
- Project-specific facts stay in the project tree.
- Do not use stale implementation formulars for correctness claims.

## Output Format

When initializing a tree, create only:

```text
FormularDefTree/README.md
FormularDefTree/tree.yml
FormularDefTree/nodes/root/node.md
FormularDefTree/templates/node.md
```

For a specific node, create it at the semantic depth the model needs:

```text
FormularDefTree/nodes/<semantic-path>/node.md
```

`<semantic-path>` may be one segment or many segments. Directory depth is an
organization choice; `tree.yml` parent/children links define refinement.

Create `validation/` only when there is real validation evidence.
