# Estimating and scheduling

Turning a sequenced breakdown into estimates and dates that can be relied on — and being
honest about how far they can be, which depends less on the estimating and more on how
predictable the working time is.

## Estimate effort, not duration

Two different numbers, routinely confused:

- **Effort** — person-hours the work takes. Goes in `estimated_hours`.
- **Duration** — calendar time between start and finish. Expressed by `start_date` and
  `due_date`.

The gap between them is set by how much time is actually available. Six hours of work is four
days for someone half-allocated with a review wait in the middle, and three weeks for someone
with a couple of free evenings a week. **The effort estimate is six hours in both cases.**

Estimate the effort; derive the duration from the time available and the dependencies. Writing
32 hours because the task "takes a week" destroys every effort report, and
the effort report will faithfully report the fiction. It also throws away the one
number that stays true when the cadence changes.

## Getting estimates that are worth having

**Estimate leaves only.** Set `estimated_hours` on tasks; let OpenProject roll up to phases.
An estimate on a parent competes with the sum of its children and makes the totals
unreadable.

**Compare, do not introspect.** "About like the invoice export, which took three days" is
more reliable than any amount of thinking about the task in isolation. Use completed work as
the yardstick where it exists — `generate_project_progress_report(include_effort_breakdown=True)`
on a finished project shows estimated against spent per task, which is the real calibration.

**Use a coarse scale, in hours.** 1h, 2h, 4h, 8h, 16h. Hours because that is what
`estimated_hours` holds and what stays true when the cadence changes; coarse because finer
precision than the underlying uncertainty is noise. If you think in sittings rather than hours,
estimate that way and convert before writing the field. Uniform estimates across a plan —
everything exactly 4h — are the signature of estimates that were filled in rather than made.

**Include the whole task.** Code review, addressing review comments, writing the test, the
one deployment that goes wrong. If the definition of done includes it, the estimate
includes it. This is where most underestimation lives.

**Never guess to avoid an unknown.** An unestimable task is a spike: timebox it, state the
question, and let its output be the estimate. Recording a guess as an estimate launders
uncertainty into a commitment.

**Range where it matters.** For a critical-path task with real uncertainty, put the range in
the description (`## Approach`: "2–5 days depending on whether the legacy export is
reusable") and the pessimistic number in `estimated_hours`. The field holds one number; the
reasoning belongs where a reader will find it.

### Story points

If you estimate in points, keep them in a custom field and leave `estimated_hours` empty.
Writing points into an hours field makes every effort total meaningless, and the error is
almost impossible to spot later.

## Placing dates

Work forwards from a start, or backwards from a fixed date, and expect the two to disagree.
Where the calendar is not predictable, the third option — dating almost nothing — is often
the honest one.

**Forwards:** first task starts at the project start; each subsequent task starts when its
predecessors finish, plus any `lag_days`. The end of the critical path is the earliest
honest end date.

**Backwards:** from the committed date, subtract each critical-path task in reverse. If that
walks back past today, the plan does not fit. Say so, with the gap in days, and offer the
three real options: cut scope, add parallelism, or move the date. Do not close the gap by
shrinking estimates — that produces a plan that is wrong on paper before work begins.

**Or neither.** Dating work whose timing nobody controls is not planning, it is generating
future overdue items. Where the calendar is unpredictable, keep the sequence and the estimates,
date only what is genuinely committed, and see
[When the work happens in gaps](#when-the-work-happens-in-gaps) below.

### Practicalities

- **Dates are `YYYY-MM-DD`.** Milestones take a single date: pass `due_date` and leave
  `start_date` unset.
- **Schedule against the calendar the work actually follows.** For office-hours work that means
  skipping weekends and holidays; for a project worked on at weekends it means the opposite.
  OpenProject counts `lag_days` in its own working days regardless, so treat its arithmetic as
  approximate unless its calendar matches yours.
- **Nobody is fully available.** For someone full time on it, 60–70% of the day on project work
  is realistic, less with support duties or a second project. Outside that, the honest unit is
  hours per week, and the only reliable source for it is a few weeks of observation rather than
  an intention.
- **Leave backlog items undated.** A date on unscheduled work becomes an overdue item in
  every report. Only committed work gets dates.
- **Let phases inherit.** A phase's dates should span its children; OpenProject derives this.
  Setting phase dates that contradict the children's is a guaranteed inconsistency.
- **Relations can move dates.** Adding `precedes` feeds the scheduler. Read the dates back
  after the relation pass — see [dependencies.md](dependencies.md#relations-change-dates).

## Milestones

A milestone is a **verifiable event on one date, with no duration and no work of its own.**
Test it three ways: Is it a state, not an activity? Can it be confirmed objectively? Does it
matter to someone beyond whoever is doing the work — or, on a solo project, would you want to
stop and take stock when you reach it? Two out of three is a real milestone.

| Good | Why |
|---|---|
| "Scope agreed with stakeholders" | Checkable — there is a signed-off document |
| "v1.0 in production" | Observable by anyone |
| "Security review passed" | A named person confirms it |
| "Migration dry run reconciled" | Pass/fail, with a criterion |

| Bad | Why |
|---|---|
| "Development" | An activity with duration — that is a phase |
| "Mostly done" | Not verifiable |
| "Sprint 12" | That is a version |
| "Start building" | Not an achievement; it is implied by the schedule |

Give each one `## Exit criteria` in its description — the conditions and who checks them.
A gate nobody owns will be passed by default.

Four to eight milestones is right for a project of a few months. One per phase boundary plus
the external commitments. More than that and they stop being read.

## Versions: sprints and releases

Versions are the scheduling axis that hierarchy does not cover.

```
create_version(project_id, "Sprint 12", start_date="2026-10-01", end_date="2026-10-14",
               description="Goal: invoice history end to end")
create_version(project_id, "1.0", description="Public launch")     # a release needs no dates
```

- **Create versions before the tree**, or before any `update_work_package(version=...)`. A
  plan naming an unknown version fails, and the version cannot be created after the fact
  without editing every work package that should have named it.
- **One goal per sprint**, in the version description. A sprint whose goal cannot be stated
  in a sentence is a container, not a plan.
- **Do not create a year of sprints up front.** Two or three ahead; the rest is speculation
  that someone will have to clean up.
- **Releases are versions too**, with no dates, collecting what ships together.
- **Prefer undated release buckets to timeboxes when the cadence is irregular.** A two-week
  sprint only works if two weeks reliably contains a predictable amount of work. Where it does
  not, a timebox you miss most of the time teaches you nothing and makes every report look like
  failure. Versions named for what they deliver — "0.2 — offline mode" — carry the same grouping
  and planning value with no date to be wrong about.
- **Move work with `bulk_update_work_packages(ids, version=...)`** — dry run first. Close
  finished sprints with `update_version(status="closed")` rather than deleting them;
  `delete_version` refuses while work is assigned, and deleting loses the history that makes
  the next estimate better.

A work package can hold several versions on OpenProject 17.8+ ("Target versions"). Writing
`version=...` sets exactly one and replaces any others.

## Buffers and contingency

Every plan needs slack. The question is whether it is visible.

**Do this:** put the buffer in the open — a gap between the last task and the milestone, a
named "Contingency" task with hours on it, or an explicit statement that the end date carries
two weeks of float. A reader can then judge it, and spending it is a visible decision.

**Not this:** padding every estimate by 30%. The padding is invisible, so it gets spent
invisibly, it destroys the estimate data the next plan depends on, and it compounds —
a hundred padded tasks is a plan nobody believes.

How much: 15–25% of the critical path for familiar work done on a predictable schedule, more
where there is a hard external date or a genuinely new technology. Where the working time
itself is the variable, the honest buffer is far larger than that — large enough that a range
("four to eight weeks") or no date at all says more than a single date plus padding.

Put it before each committed milestone rather than all of it at the end, where the first slip
consumes the lot.

## When the work happens in gaps

Evenings, weekends, whenever there is time. The planning ideas above all still apply; what
changes is which of them are worth the effort.

**Keep: sequence, effort estimates, acceptance criteria.** None of them depend on the calendar.
The order the work has to happen in, how big each piece is, and what makes it done are exactly
as useful at two hours a week as at forty, and they are what lets you pick something up without
re-planning first.

**Drop, or hold loosely: dates.** A start and due date on every task produces a project that is
entirely overdue within a month, at which point the dates carry no information and the overdue
count carries none either. Date the few things that genuinely have a deadline, date the task in
progress if it helps, and leave the rest undated. `generate_project_progress_report` is then
reporting something real.

**Measure instead of assuming.** After a few weeks, `list_time_entries(mine=True, spent_from=...)`
gives the hours the project actually got, and
`generate_project_progress_report(include_effort_breakdown=True)` gives estimated against spent. Two or three weeks of that is worth more than any up-front guess about available time,
and it converts a remaining-effort total into a believable finish date.

**Size tasks to one sitting.** This matters more here than anywhere else, and for a reason that
has nothing to do with tracking: an unfinished task carries the cost of remembering where you
were, and that cost grows with the gap before you return. A task that fits one session rarely
pays it.

**Write down where you stopped.** When a task is put down unfinished, put the next concrete step
in its `## Status` section with
`update_work_package(wp_id, description_section_heading="Status", description_section_markdown=..., notify=False)`.
This is the single highest-value habit for intermittent work: it converts "I need an hour to
remember what I was doing" into "I have twenty minutes, I can do this".

**Expect quiet periods and plan for the return, not against it.** A month with no activity is
normal, not a failure. What makes the difference is whether the plan is readable when you come
back: the plan work package holding the reasoning, `## Done when` on each task, and a next step
on whatever was in progress.

**Let scope absorb the variance.** With a fixed deadline and variable hours, scope is the only
thing left to move — and on a project with no external deadline, moving it is free. Parking a
phase is a legitimate outcome and is better recorded than left to rot as an overdue item.

## Sanity checks before presenting

- Does the total effort fit the time actually available? Sum `estimated_hours` and divide by
  the hours per week the project really gets. That gives a number of weeks; compare it with the
  span you were about to promise. If it does not fit, no arrangement of dates will make it fit.
- Is anyone committed to more than the hours they have, in any week?
- Does the critical path end before any committed date, with buffer left?
- Is every dated item actually committed, and every uncommitted item undated?
- Does any estimate look like a guess? Name it as a spike instead.
- Are there tasks for review, test, deploy, documentation, and handover — and are they
  estimated, not just listed?
- Is the hours-per-week figure the plan rests on something observed, or something hoped for?
  If it is hoped for, say so when presenting the plan, and prefer a range to a date.
