# Dependencies

Getting these right is what makes a plan predictable. Getting them wrong produces a tree
that looks organised and tells you nothing about what can actually start.

## Two different axes

OpenProject models structure and time separately, and they answer different questions.

| | Set by | Means | Question it answers |
|---|---|---|---|
| **Hierarchy** | `parent_id` | The parent is *made of* the children | What is this part of? |
| **Relations** | `create_work_package_relation` | Ordering, blocking, reference | What has to happen first? |

**Never encode order as nesting.** Making "Write tests" a child of "Write code" claims the
code task is not finished until the tests exist, corrupts every rollup — estimates,
progress, effort — and hides the tests from any view of the phase's contents. It is the
single most common structural mistake. Siblings under the phase, with a `precedes`
relation between them.

Versions are a third, independent axis: hierarchy says what a thing belongs to, the version
says when it ships. A story can be in the "Billing" epic and in "Sprint 12" at once, and
moving it to Sprint 13 should not change what it belongs to.

## The relation types

`create_work_package_relation(source_wp_id, target_wp_id, relation_type)` reads left to
right: **source `<relation_type>` target**.

| Type | Reads as | Use for |
|---|---|---|
| `precedes` | source precedes target | **Scheduling.** Target cannot start until source finishes. The workhorse. |
| `follows` | source follows target | The same edge stated from the other end. Pick one direction per edge and keep it consistent. |
| `blocks` | source blocks target | Target cannot **finish** until source is done, though it can start. Also the flag that raises a ticket's visibility. |
| `blocked` (`blocked_by`) | source is blocked by target | The reverse of `blocks`. |
| `relates` | relates to | Context worth a reader's attention, with no timing claim. |
| `duplicates` / `duplicated` (`duplicated_by`) | duplicates | Two tickets describing the same work. Resolve one rather than leaving both. |
| `includes` / `partof` (`part_of`) | includes / is part of | A *non-hierarchical* whole-part link, e.g. something owned by another team's ticket. Do not use it for hierarchy inside your own project — use `parent_id`. |
| `requires` / `required` (`required_by`) | requires | A hard logical prerequisite that is not primarily about dates. |

Aliases accepted: `blocked_by`, `duplicated_by`, `part_of`, `required_by`, `related`,
`relates_to`. An unknown type fails listing all valid ones.

### precedes or blocks?

- **`precedes`** when the second thing cannot *begin*: the schema has to exist before the
  endpoint is written. This is the one that belongs in a plan, and the one that models a
  timeline.
- **`blocks`** when the second thing can be worked on but cannot *complete*: the release
  cannot go out until the security review passes, but everything else about it proceeds.
  `generate_project_progress_report` counts an item as blocked while any of its blockers is
  still open, so this is also how you make an obstruction visible in reporting.

When both could apply, use `precedes` in the plan and `blocks` for obstructions discovered
during execution. A plan full of `blocks` edges reads as a project already in trouble.

### lag_days

`lag_days` on a `precedes`/`follows` relation is the gap between the two, counted in
OpenProject's own working days. Use it for real waits that consume calendar but no effort: a
3-day security review queue, a 48-hour DNS propagation, a week of client review, a part that
has to arrive. Modelling those as lag instead of as a padded estimate keeps the estimate
honest and makes it visible that the delay is external.

Note that it is OpenProject's calendar, not yours: on a project worked on at weekends, a
two-day lag is not two days of your time. Lag is worth setting for a wait imposed from
outside, whose length you know. For anything else, leave it off — a gap that only reflects
when you happen to be free is noise in the schedule.

```
create_work_package_relation(140, 145, "precedes", lag_days=3,
                             description="External security review queue")
```

Do not use lag as hidden buffer. Buffer belongs in a named task or a milestone gap where a
reader can see it. See
[estimating-and-scheduling.md](estimating-and-scheduling.md#buffers-and-contingency).

## How many edges, and where

**Relate at the coarsest level that is true.** If Design must finish before Build starts,
that is one `Design precedes Build` edge, not fifteen task-level edges. Coarse edges survive
replanning; fine ones have to be rebuilt every time a task is split.

Add task-level edges only for a dependency the phase-level edge does not already imply —
typically inside one phase ("auth flow precedes dashboard"), or a cross-phase link that
genuinely jumps the gate ("migration script precedes production cutover", even though
Build precedes Launch already, because this is the specific pair that matters).

**Rules of thumb.** Most tasks should have no relations at all: they sit in a phase and are
ordered by it. If more than roughly a third of your tasks have explicit dependencies, the
hierarchy is not doing its job. If one task has more than three or four, it is probably an
integration point that deserves to be a milestone.

**Do not relate a parent to its own child.** The hierarchy already states that link, and
adding a timing relation on top of it makes the constraint incoherent.

**Cycles are rejected.** OpenProject refuses a relation that would close a loop. If you hit
that, two items each genuinely need something from the other, which means the split is
wrong: merge them, or pull the shared prerequisite out into a third task both depend on.

## Relations change dates

`precedes`/`follows` feed OpenProject's scheduler, so adding one can move the dates of the
dependent item, and of whatever follows it. That is usually what you want — it is the
scheduler doing its job — but it means the dates you get are not always the dates you set.

The safe order, and the reason [build-sequence.md](build-sequence.md) uses it:

1. Create the tree with your intended dates.
2. Create the relations.
3. **Read the dates back** — `list_work_packages(project_id, status="all")` — and compare
   with the plan you showed the user.
4. If the scheduler has moved something past a committed milestone, say so explicitly. That
   is a finding, not a glitch: it means the plan as drafted did not fit.

## Access is a dependency too

A task can be blocked by something other than another task: the one machine that can reach
the router, an account that only one person has, a device that is only on the desk some
weeks, a network you have to be inside. OpenProject has no field for this, and the scheduler
cannot see it, so it has to be modelled deliberately.

- **Label the constrained work** so it can be found as a group — a category, a tag in the
  subject, or a parent task per access requirement ("needs router access"). Being able to list
  it is the whole point.
- **Schedule ground-truth gathering first.** Anything that captures reality from a system you
  can only sometimes reach — an export, a dump, a measurement — goes as early as possible,
  because everything that interprets it is blocked behind it and the window may not come back.
- **Find it at planning time, not mid-milestone.** The failure mode is finishing the one task
  that was possible today and discovering every remaining task needs the other machine. Walk
  the task list once and ask of each: *could this be started right now, by whoever will do
  it, where they are?*
- **Write the constraint into the task**, not just into your head. `## Context` saying "needs
  to run on the box with router access" is what makes a hand-over possible.

## Work that encodes someone else's behaviour

A task that reimplements how an external system behaves — a firewall's match semantics, an
API's pagination, a device's quirks — depends on the *specification* of that behaviour, not
just on the code it calls. If the spec is unwritten, the task is making guesses, and guesses
that are not recorded become indistinguishable from decisions.

Two acceptable shapes:

- The task **follows** the spec task: `create_work_package_relation(spec_id, task_id, "precedes")`.
- Or the task's `## Done when` includes **"assumptions listed with IDs and posted on the spec
  task"**, so the guesses are enumerated and handed somewhere they will be checked. Nine
  numbered assumptions are a work item; nine silent ones are a bug waiting to be found by
  whoever trusts the output.

The second shape is often the right one, because waiting for a complete spec can block all
the work that would inform it.

## The critical path

The longest chain of dependent work through the project. It sets the earliest possible end
date, and it is the only part of the plan where a one-day slip is a one-day slip to the whole
project. Everywhere else has slack.

To find it by hand, which is enough for the scale of plan these tools build:

1. List every dependency edge (`precedes`, `blocks`, and phase-to-phase).
2. Walk each chain from a task with no predecessors to one with no successors, summing effort
   — or elapsed time, if that is what you are planning in. Be consistent; mixing the two gives
   a number that means nothing.
3. The longest total is the critical path. Ties mean two critical paths — both matter.

What to do with it:

- **Report it.** "Ten weeks, driven by discovery → design → auth → migration → cutover", or
  "about 70 hours of work, in that order". That sentence is the most useful output of the whole
  planning exercise, and it is worth stating in hours whenever the calendar is not predictable.
- **Front-load its risk.** An uncertain task on the critical path should be scheduled as
  early as possible, or spiked before the plan is committed.
- **Protect it.** With several people, someone who owns four consecutive critical-path tasks is
  the plan's single point of failure — say so. With one person, the critical path simply *is*
  the order the work has to happen in, which makes it the most useful thing to know: it tells
  you what to pick up next without re-reading the whole plan.
- **Compress it, if a date demands it.** Only two honest options: run parts in parallel
  (accepting rework risk) or cut scope. Adding people to a late critical path rarely helps, and
  shortening estimates because the date requires it is not planning. Where the constraint is
  available hours rather than a deadline, cutting scope is the only one of the two that works.
- **Recheck it after every replan.** Compressing one path usually promotes another.

## Reading dependencies back

```
list_work_package_relations(wp_id)
```

Returns every relation involving the item, phrased from its point of view —
`is blocked by #12 Set up DB`, `precedes #20 Release` — with `other_id` and the relation's
own `id`, which is what `delete_work_package_relation` needs. There is no bulk relation
query: to audit a whole plan, walk the work packages you created.

`generate_project_progress_report(project_id)` names blocked items and counts them, which is
the fastest check that the dependency graph says what you meant. If it reports nothing
blocked in a project you know has a bottleneck, the edges are missing or pointed the wrong way.
