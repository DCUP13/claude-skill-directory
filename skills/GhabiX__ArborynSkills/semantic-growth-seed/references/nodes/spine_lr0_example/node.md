---
id: seed.spine_lr0_example
parent: seed.model_abstraction
status: reference
version: 0.1.0
---

# Spine LR0 Example

This is a calibration example for `model_abstraction`, not the template for every project.

## Surface

```text
Use a tree to manage agent context. When a task is complete, compact that task so later work keeps useful memory instead of raw history.
```

## Problem Shape

```text
Input:
  online linear stream of messages and tool transactions.

Structure:
  nested task scopes opened and closed over that stream.

Recovery:
  resume, fork, rollback, and replay must rebuild equivalent state.
```

## Existing Abstractions

```text
zipper:
  current focus plus parent/sibling context.

event sourcing:
  append-only evidence and replay.

parser / shift-reduce stack:
  online construction of nested structure from a linear stream.
```

Why parser wins:

```text
The hard part is not storing a tree. The hard part is turning an online stream into a legal nested task structure while preserving replay and projection.
```

## Selected Kernel

```text
raw trace -> lex -> token stream -> shift/reduce parse stack -> projection h(PS)
```

Mapping:

```text
message/tool history -> input stream
msg/toolreq/toolresp -> lexer alphabet
toolreq toolresp+    -> one toolcall token
open/close/compact   -> control tokens
task tree            -> parse result
visible context      -> h(ParseStack)
resume/fork/rollback -> replay/checkpoint equivalence
```

## Lesson

```text
surface metaphor -> de-named problem shape -> existing abstraction candidates -> object/operation fit -> smallest kernel
```
