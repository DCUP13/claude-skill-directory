# Playbooks

Three ways to shape a project. Pick by the signals in
[SKILL.md](../SKILL.md#choosing-a-playbook), then follow the playbook's structure. All
three obey the universal rules; they differ in what the top level of the tree means and
how scope is controlled.

---

## Phase-gate

**Use when** work moves through stages, a date is fixed, or someone signs off between
stages. The default for a software project of a few weeks to a few months, and the only
sensible shape for work with external stakeholders.

**Top level is a deliverable stage.** Each phase produces something that the next phase
consumes. Between phases sits a milestone: the gate that says the previous stage is
genuinely finished.

### Structure

```
Project: Customer portal rebuild
├─ Phase: Discovery                      (Phase, 2026-10-01 → 2026-10-10)
│  ├─ Task: Interview 6 existing customers          (18h, Ana)
│  ├─ Task: Audit current portal analytics          (12h, Ben)
│  └─ Task: Write problem statement and success metrics  (12h, Ana)
├─ Milestone: Scope agreed                (Milestone, 2026-10-13)
├─ Phase: Design                         (Phase, 2026-10-14 → 2026-10-28)
│  ├─ Task: Information architecture                (18h, Ana)
│  ├─ Task: Component library decisions             (12h, Cara)
│  └─ Task: Accessibility review of designs         (6h, Ben)
├─ Milestone: Design signed off           (Milestone, 2026-10-30)
├─ Phase: Build                          (Phase, 2026-11-02 → 2026-12-11)
│  ├─ Task: Authentication flow                     (30h, Cara)
│  ├─ Task: Account dashboard                       (30h, Cara)
│  ├─ Task: Billing history view                    (24h, Ben)
│  └─ Task: Content migration script                (18h, Ben)
├─ Phase: Launch                         (Phase, 2026-12-14 → 2026-12-18)
│  ├─ Task: Staging soak and load test              (12h, Ben)
│  ├─ Task: Cutover runbook and rollback plan       (6h, Cara)
│  └─ Task: Production cutover                      (6h, Cara)
└─ Milestone: Portal live                 (Milestone, 2026-12-18)
```

Dependencies (a second pass, after the tree exists):

```
Discovery   precedes  Scope agreed
Scope agreed precedes Design
Design      precedes  Design signed off
Design signed off precedes Build
Authentication flow precedes Account dashboard      # dashboard needs a session
Build       precedes  Launch
Content migration script precedes Production cutover
Launch      precedes  Portal live
```

### Rules specific to this playbook

- **Name phases for their output**, not their activity: "Design", "Build", "Launch" are
  acceptable shorthand only because their deliverable is obvious. "Phase 2" and
  "Development work" are not.
- **Every gate has a checker and a written condition.** Put it in the milestone's description
  under `## Exit criteria`. A gate nobody owns is decoration. Where you are the only reviewer
  the gate still earns its place: its value is the deliberate stop to confirm the next phase is
  still the right one, which is exactly the check that gets skipped.
- **Relate phase to phase, not task to task, across a boundary.** One
  `Discovery precedes Scope agreed` edge beats eight task-level edges and says the same
  thing. Use task-level edges only for a real dependency inside or across a phase that the
  phase-level edge does not capture.
- **Four to seven phases.** More means the phases are really tasks; fewer usually means one
  phase is hiding a whole project inside it.
- **A milestone is not a phase's due date.** The phase ends when its work ends; the
  milestone is the separate event of confirming it. Give them the same date; they are still
  different objects and the gate is the one people look for.

---

## Agile

**Use when** delivery is continuous, scope is expected to change, and there is already a
sprint or a cadence in place. Do not impose it on people who do not work this way — the
structure only pays off if someone actually refines the backlog. On a project worked on in
whatever time turns up, keep the epic/story shape if it helps and drop the timeboxes; see
[Working solo, or in irregular bursts](#working-solo-or-in-irregular-bursts).

**Top level is an epic**: a body of user-visible value too big for one sprint. Stories
underneath are independently shippable. Sprints are **versions**, not work packages, which
is what lets a story move between sprints without being re-parented.

### Structure

```
Project: Customer portal
├─ Epic: Self-service billing            (Epic)
│  ├─ User story: See my invoice history       (Sprint 12, 5 pts)
│  ├─ User story: Download an invoice as PDF   (Sprint 12, 3 pts)
│  ├─ User story: Update my payment method     (Sprint 13, 5 pts)
│  └─ User story: Cancel my subscription       (backlog, 8 pts)
├─ Epic: Account security                (Epic)
│  ├─ User story: Enable two-factor auth       (Sprint 13, 8 pts)
│  └─ Spike: Evaluate WebAuthn support         (Sprint 12, 8h timebox)
└─ Milestone: Public beta                (Milestone, 2026-12-01)

Versions: Sprint 12 (10-01 → 10-14), Sprint 13 (10-15 → 10-28), Public beta 1.0
```

### Rules specific to this playbook

- **A story is a user outcome, not a layer.** "See my invoice history" is a story; "Add
  invoices table" and "Build invoice API" are tasks inside it. Splitting by technical layer
  gives you sprints where nothing is demonstrable.
- **Every story gets `## Done when`** in its description — acceptance criteria as
  conditions, ideally the Given/When/Then the tester will actually follow.
- **Sprints are versions.** `create_version(project_id, "Sprint 12", start_date=..., end_date=...)`
  first, then `version="Sprint 12"` on the stories. Moving work between sprints is
  `bulk_update_work_packages(ids, version="Sprint 13")` — dry run first.
- **Leave the backlog undated.** Only committed sprint work gets dates. Dates on backlog
  items are fiction that the project report will faithfully call overdue.
- **An unestimable story is a spike**, timeboxed, whose deliverable is the estimate or the
  breakdown. Never guess an estimate to avoid admitting the unknown.
- **Milestones still earn their place** for real commitments: beta, launch, a conference.
  Keep them as milestones even in a fully agile project — they are what anyone outside the
  work looks at first.
- **Story points or hours, not both.** OpenProject's `estimated_hours` is hours; if you
  estimate in points, keep them in a custom field and leave `estimated_hours` empty rather than
  writing points into an hours field, which corrupts every effort report. Points need a stable
  velocity to mean anything, so prefer hours wherever the time available per week varies.

---

## Formal WBS

**Use when** scope is contractual or audited, a baseline must be defensible, or someone
will ask whether the plan is 100% of the work. Heavier than most software work needs, and
the cost is real: expect the breakdown itself to take significant time.

**Top level is a scope element.** The discipline is the **100% rule**: the children of any
node are exactly, collectively, all of that node's work — no more, no less. A node with
work not covered by its children is a plan with a hole; a child doing work outside its
parent is scope creep with a ticket number.

### Structure

```
Project: ERP migration (WBS)
├─ 1 Project management                  (Phase)
│  ├─ 1.1 Planning and baseline
│  ├─ 1.2 Status reporting and governance
│  └─ 1.3 Change control
├─ 2 Requirements                        (Phase)
│  ├─ 2.1 Process inventory
│  ├─ 2.2 Gap analysis against target system
│  └─ 2.3 Requirements sign-off package
├─ 3 Data migration                      (Phase)
│  ├─ 3.1 Source data profiling
│  ├─ 3.2 Mapping specification
│  ├─ 3.3 Extract/transform build
│  └─ 3.4 Reconciliation and acceptance
├─ 4 Configuration and build             (Phase)
├─ 5 Testing                             (Phase)
│  ├─ 5.1 Unit and integration
│  ├─ 5.2 User acceptance testing
│  └─ 5.3 Performance testing
├─ 6 Training and change management      (Phase)
├─ 7 Cutover                             (Phase)
└─ M1 Go-live                            (Milestone)
```

### Rules specific to this playbook

- **Number the nodes** in the subject (`1.2 Status reporting`). OpenProject has no WBS code
  field by default; the number in the subject is what makes the structure quotable in a
  meeting. Keep the numbering stable once baselined — renumbering invalidates every
  reference to it.
- **Include project management as element 1.** It is real work with real cost and it is
  absent from every informal plan.
- **Write a WBS dictionary entry** in each element's description: scope included, scope
  excluded, deliverable, acceptance criteria, owner, estimate basis. This is the artefact
  that makes the baseline defensible, and `## Excluded` is the section that prevents the
  argument later.
- **Decompose to the control account**, the level where cost and schedule are actually
  tracked — typically 40–80 hours of work. Below that is the doer's business, not the
  baseline's.
- **Baseline explicitly.** After sign-off, record the agreed dates and estimates in the plan
  work package's description. OpenProject overwrites planning fields in place, so without a
  written baseline there is nothing to compare variance against.
- **Route changes through change control** (1.3): new scope is a new element with its own
  estimate and an explicit decision, never an enlarged existing one.
- **Then find the critical path** — see [dependencies.md](dependencies.md#the-critical-path).
  A formal plan without one has no basis for its end date.

---

## Working solo, or in irregular bursts

A personal project, a side project, something worked on in evenings and weekends. The
planning still pays off — arguably more, because there is nobody else to remember what the
plan was — but a different subset of it earns its keep.

**Use phase-gate.** It needs no ceremony and no second person to run, and phases answer the
question that matters most after a gap: *what part of this am I in?* Formal WBS is overkill
with no contract to defend. Agile without a team is mostly overhead: keep the epic/story shape
if the project is genuinely feature-shaped, and drop the sprints.

What changes:

- **Skip assignees.** On a one-person project they add nothing and make every list noisier.
- **Keep phases, and keep them few.** They are the map you read when you come back.
- **Milestones become checkpoints rather than commitments.** "Using it myself", "good enough to
  show someone". Their value is the deliberate stop to ask whether the next phase is still
  worth doing — the most useful question on a project nobody is waiting for. Date only the ones
  with a real external reason.
- **Versions become release buckets, not sprints.** Name them for what they deliver and leave
  them undated. See
  [estimating-and-scheduling.md](estimating-and-scheduling.md#versions-sprints-and-releases).
- **Park, do not delete.** Ideas you are not doing yet go under one parent — "Someday" — or
  simply stay undated and out of every version. Deleting loses the thinking; leaving them dated
  in the active plan makes the report useless.
- **The plan work package matters more, not less.** It is the only place the reasoning lives,
  and you are the person who will need it.

### Structure

```
Project: Trail-run tracker
├─ Task: Project plan                              (the living document)
├─ Phase: Make it work for me
│  ├─ Task: Import GPX from the watch export            (4h)  ──precedes──┐
│  ├─ Task: Store runs in SQLite                        (3h)  ◄───────────┘
│  ├─ Task: Summary page — distance, pace, elevation    (6h)
│  └─ Task: Deploy to the homelab box                   (2h)
├─ Milestone: Using it for my own runs                  (no date; stop and reassess here)
├─ Phase: Make it nice
│  ├─ Task: Map view per run                            (8h)
│  └─ Task: Month-over-month comparison                 (5h)
└─ Phase: Someday
   └─ Spike: Is multi-user support worth it at all?     (4h timebox)
```

No assignees, no dates, estimates in hours, one sequencing relation because it is real. That is
about 32 hours of work; at a good week of four hours it is two months, and at a quiet month it
is longer — which is why the plan records the 32 hours and not a finish date.

The scheduling half of this — what to measure, when dates help, how to leave a task you will
return to — is in
[estimating-and-scheduling.md](estimating-and-scheduling.md#when-the-work-happens-in-gaps).

## Mixing playbooks

The most common real structure is **phase-gate at the top, agile inside the build phase**:

```
├─ Phase: Discovery
├─ Milestone: Scope agreed
├─ Phase: Build                    ← contains epics and stories, planned into sprints
│  ├─ Epic: Self-service billing
│  │  └─ User story: ...           (version="Sprint 12")
│  └─ Epic: Account security
├─ Phase: Launch
└─ Milestone: Live
```

This works because hierarchy and versions are independent axes: the phase says *what part
of the project this belongs to*, the version says *when it ships*. Use both rather than
choosing.

What does not mix: **formal WBS with changing scope**. The 100% rule and a moving baseline
are contradictory, and maintaining the dictionary against weekly change costs more than it
returns. If scope is genuinely fluid, say so and use phase-gate.
