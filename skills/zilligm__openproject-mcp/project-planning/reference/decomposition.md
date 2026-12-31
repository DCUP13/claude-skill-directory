# Decomposition

How to get from "build a customer portal" to a list of tasks someone can pick up and finish.
Playbook-independent craft; the playbooks in [playbooks.md](playbooks.md) decide what the
top level means, this decides everything below it.

## Decompose by deliverable, then by sequence

Two passes, in this order.

**Pass 1 — what will exist?** List the things that will be true or will exist when the
project is done. Nouns: a schema, a screen, a signed contract, a trained team, a migrated
dataset, a published document. This list becomes the phases or epics.

**Pass 2 — what has to happen for each thing to exist?** Now activities are fine, because
they are attached to a deliverable that verifies them. These become tasks.

Doing it in the other order — activities first — produces a plan that is a to-do list with
no test for completeness. You cannot tell whether an activity list is finished; you can tell
whether a deliverable list is.

## When to stop splitting

Stop when a task satisfies all of these:

- **One owner.** Two people means two tasks, or one task and a collaboration nobody tracked.
  On a one-person project this is free, and assignees are not worth setting at all.
- **One to a few sittings — roughly two to twenty hours of effort.** State the band in effort,
  not in calendar: twenty hours is three days for someone on it full time and two months of
  Sunday afternoons, and the task is the same size either way. The band matters because it is
  the range a person can hold in their head and still finish before losing the thread.
- **One unambiguous finish.** You can name what makes it done without using "and".
- **Estimable with a straight face.** If the estimate is a guess, the task is really research.
- **No hidden handoff.** A task that stops halfway to wait for someone else is two tasks
  with a dependency between them.

### Too big

A task over roughly twenty hours of effort, one that cannot be finished in a few sittings, or
one you cannot estimate. Split it by:

- **Deliverable** — the natural first cut: "Billing" → invoice list, invoice detail, PDF export.
- **Interface boundary** — schema, API, UI as separate tasks when different people own them.
  Do not use this cut in an agile playbook, where it destroys demonstrability.
- **Risk** — pull the uncertain part out as its own task or spike so it can start first and
  fail cheaply.
- **Happy path vs. edge cases** — ship the path, then harden. Often the honest scope cut too.
- **Environment** — dev, staging, production are genuinely different work for deployment and
  migration tasks.

If none of these cuts work, you do not understand the work well enough to plan it, and the
correct output is a **spike**: a timeboxed investigation whose deliverable is the breakdown.
Give it a due date and a clear question. A spike that produces no answer has still succeeded
if it produced a better question.

### Too small

Under an hour or two — less than a single sitting. Merge into a sibling, or drop to a
checklist inside the parent's description:

```markdown
## Done when
- [ ] Migration runs clean on a copy of production
- [ ] Rollback tested
- [ ] Runbook reviewed by one other engineer
```

Ten one-hour tickets cost more in tracking overhead than the work they describe, and they
make the progress report useless — a project 60% done by ticket count and 10% done by effort.

## Naming

The subject is what appears in every list, report, and notification. It is read far more
often than the description.

| Instead of | Write |
|---|---|
| "Database" | "Add invoices and line_items tables" |
| "Fix login" | "Reject expired session tokens on refresh" |
| "Testing" | "UAT with 3 pilot customers" |
| "Work on API" | "Invoice list endpoint with pagination" |
| "Phase 2" | "Design" — or better, name its deliverable |

Rules: start with a verb for tasks, a noun phrase for deliverables and phases, a completed
state for milestones ("Scope agreed", not "Agree scope"). Keep it under about 70 characters
so lists stay scannable. Do not prefix with the parent's name — the hierarchy already says
that, and `list_work_packages` shows it.

## What to write in a description

Four sections cover almost everything. Omit what you have nothing to say about; an empty
heading is worse than no heading.

```markdown
## Context
Why this exists and what depends on it. One or two sentences. This is what someone
picking the task up in three weeks needs and cannot reconstruct.

## Done when
- [ ] Conditions, checkable by someone other than the author
- [ ] Including the review, test, and deploy steps if they are part of this task

## Approach
Only when there is a decision worth recording, or a non-obvious constraint.
Leave it out rather than narrating the obvious.

## Links
Designs, specs, tickets elsewhere, the branch and PR once they exist.
```

**Read the two against each other before you save.** Every `## Done when` item has to be
achievable within the scope as written — if one of them needs an outcome the scope forbids,
one of the two is wrong, and the session that implements it will have to deviate and justify
itself. A real case: scope said "returns a bool" while the criteria required a third,
partial outcome for clients with no address of their own. Neither was unreasonable; they just
had not been read together.

The habit that prevents it: **specify outcomes precisely and interfaces loosely.** "Returns
the outcome with its reasons" leaves room for a third case; "returns a bool" has already
decided there are two.

`## Done when` is the one that matters. It is the difference between a task that gets closed
because it feels finished and one that gets closed because it is. Write it at plan time —
retrofitting acceptance criteria to work already in progress almost never happens.

`## Status` and `## Links` are maintained during execution via
`update_work_package(description_section_heading=...)`, which rewrites a single section in
place. Creating the headings at plan time means execution has somewhere to write.

## Anti-patterns

**Mirroring the org chart.** "Frontend work / Backend work / QA work" as phases. Nothing is
ever deliverable, every phase is 60% done for a month, and no one can say what ships when.
Decompose by deliverable and let the assignees fall out.

**Sequence as hierarchy.** Making "Write tests" a child of "Write code" because it comes
after. Hierarchy means composition; use a `precedes` relation. See
[dependencies.md](dependencies.md).

**A phase per sprint.** "Sprint 1" and "Sprint 2" as work packages. Sprints are versions.
Phases as sprints means moving one story between sprints re-parents it, losing the structural
information about what it belongs to.

**One giant task.** "Implement the portal", 200 hours. It will be 90% done for as long as the
project lasts, because there is no point at which anything becomes true. Anything over roughly
twenty hours of effort is hiding structure.

**The forgotten tail.** No tasks for code review, test data, migration dry runs,
documentation, the security review, training, or the two weeks of waiting for legal. Walk the
definition of done and add one task per step nobody has claimed.

**Fake precision.** Twelve tasks of exactly 4 hours each. Real work is lumpy; uniform
estimates mean nobody estimated. See
[estimating-and-scheduling.md](estimating-and-scheduling.md).

**Descriptions that restate the subject.** "Add invoices table — This task is to add the
invoices table." Write context and acceptance criteria, or write nothing.

## A completeness check

Before presenting the plan, walk these. Each catches a class of omission that is expensive
to discover later.

1. **The 100% question.** For each parent: if all its children are done, is the parent done?
   If not, something is missing. (Mandatory in formal WBS, useful everywhere.)
2. **The overlap question.** Could two tasks both reasonably claim the same work? Ambiguous
   ownership means it gets done twice or not at all.
3. **The first-day question.** Can each task be started by its owner without waiting on
   something unplanned? If not, the thing it waits for is missing or unlinked.
4. **The done-walk.** Follow the deliverable from "code written" to "in production and
   someone was told": review, test, migrate, deploy, monitor, document, announce, train.
   Which of those has no task?
5. **The unknowns question.** Is anything estimated by guess? That is a spike you have not
   created yet.
6. **The milestone question.** For each milestone: who checks it, and against what? If you
   cannot answer, it is a date, not a gate.
7. **The continuity question.** With more than one person: does anyone own so much of the
   critical path that they are the plan's single point of failure? With one person: if the
   project goes quiet for two months, is each unfinished task written down well enough to
   resume — a `## Done when` list, and a next step in `## Status`? Say what you find either way.
