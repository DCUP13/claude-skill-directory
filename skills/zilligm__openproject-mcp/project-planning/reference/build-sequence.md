# Build sequence

The exact calls that turn a confirmed plan into an OpenProject project, in the order that
works, with a full worked example and what to do when part of it fails.

Tool arguments and error meanings are the **openproject** skill's job; this is the ordering
and the recovery.

## Why the order matters

OpenProject resolves names — types, priorities, versions, categories — against what exists in
the project *at the moment of the call*. So anything a plan refers to by name must already
exist, and the IDs relations need do not exist until the tree is created.

```
1. get_operational_diagnostics()             reachable? acting as whom? projects restricted?
2. create_project(...)                       empty; the tree comes at step 6
3. get_work_package_options(project_id)      which types exist HERE
4. create_version(...) × n                   before anything names a version
5. list_project_members(project_id)          principal_id → assignee_id
6. create_work_package_tree(...)             hierarchy, depth-first, returns IDs
7. create_work_package_relation(...) × n     dependencies, using those IDs
8. create_work_package(... "Project plan")   the living document
9. read back and report                      dates may have moved in step 7
```

### Why the project and its tree are two calls

The gap between step 2 and step 6 is where steps 3–5 belong. Creating the project and its
tree back to back leaves nowhere to create the versions a plan names, or to check which
types that project actually has — so the tree fails on the first name that does not
resolve, after the project already exists.

## Worked build

A four-phase plan with a sprint, for the phase-gate example in
[playbooks.md](playbooks.md#phase-gate).

### 1–2. Check the connection, create the project

```python
get_operational_diagnostics()
# Confirm: reachable, the acting user, and whether project_restriction.active is set.
# If restricted, creating projects is refused — say so rather than looking for a way round.

project = create_project(
    name="Customer portal rebuild",
    description="Rebuild the customer portal on the new component library.\n\n"
                "Objective: self-service billing and account management, live by 2026-12-18.",
)
```

Let OpenProject derive the `identifier` unless the user asked for a specific one.

### 3. Read what this project actually offers

```python
options = get_work_package_options(project.id)
```

Check before using them:

- **`types`** — is there a `Phase`? an `Epic`? Each carries `is_milestone`; only a type with
  `is_milestone: true` takes a single date. Defaults are usually Task, Milestone, Phase,
  Feature, Epic, User story, Bug, but any instance can rename or remove them.
- **`priorities`** — exact names ("High", not "high").
- **`statuses`** — with `is_closed`, which matters for reporting later.

**Missing types degrade, they do not fail.** No `Phase` type? Use `Task` for the phase nodes
and keep the hierarchy — the structure is what carries the meaning, the type is a label. Tell
the user you substituted. Do not let one absent type abort the build.

### 4. Versions before the tree

```python
create_version(project.id, "Sprint 1", start_date="2026-11-02", end_date="2026-11-15",
               description="Goal: authentication flow working end to end")
create_version(project.id, "Sprint 2", start_date="2026-11-16", end_date="2026-11-29",
               description="Goal: dashboard and billing history")
create_version(project.id, "1.0", description="Public launch")
```

Sprint dates are right when a fixed span reliably holds a predictable amount of work. When it
does not — a project worked on in whatever time turns up — create undated buckets named for what
they deliver instead (`create_version(project.id, "0.2 — offline mode")`) and skip the dates.

Newly created versions are usable immediately by name. Option lists are cached for a few
minutes, so do not re-read `get_work_package_options` expecting to see them and conclude
something failed.

### 5. Members, if the plan assigns anyone

```python
members = list_project_members(project.id)   # principal_id is the assignee_id value
```

A new project may have only its creator. If the plan names people who are not members yet,
create the tree unassigned and say which assignments are pending — the API cannot add members.

On a one-person project, skip this step and leave `assignee_id` unset throughout. Assigning
everything to yourself adds a column of identical values to every list and tells nobody
anything.

### 6. The tree

```python
tree = create_work_package_tree(project.id, notify=False, work_packages=[
    {"subject": "Discovery", "type": "Phase",
     "start_date": "2026-10-01", "due_date": "2026-10-10",
     "children": [
        {"subject": "Interview 6 existing customers", "type": "Task",
         "estimated_hours": 18, "assignee_id": 4,
         "description": "## Context\n...\n\n## Done when\n- [ ] 6 interviews recorded\n"
                        "- [ ] Findings written up\n"},
        {"subject": "Audit current portal analytics", "type": "Task", "estimated_hours": 12},
        {"subject": "Write problem statement and success metrics", "type": "Task",
         "estimated_hours": 12},
     ]},
    {"subject": "Scope agreed", "type": "Milestone", "due_date": "2026-10-13",
     "description": "## Exit criteria\n- [ ] Problem statement approved by the product lead\n"
                    "- [ ] Success metrics agreed\n"},
    {"subject": "Build", "type": "Phase",
     "start_date": "2026-11-02", "due_date": "2026-12-11",
     "children": [
        {"subject": "Authentication flow", "type": "Feature",
         "version": "Sprint 1", "estimated_hours": 30, "priority": "High"},
        {"subject": "Account dashboard", "type": "Feature",
         "version": "Sprint 2", "estimated_hours": 30},
     ]},
    {"subject": "Portal live", "type": "Milestone", "due_date": "2026-12-18"},
])
```

**`notify=False` for the build.** A fifty-item tree notifies watchers fifty times otherwise.
Announce the plan once yourself, in a note on the plan work package.

**Milestones take `due_date` only** — no `start_date`.

**What `WorkPackagePlan` accepts**, and nothing else: `subject`, `type`, `description`,
`start_date`, `due_date`, `assignee_id`, `priority`, `version`, `estimated_hours`, `children`.
For `responsible_id`, `category`, `percentage_done`, or custom fields, follow up with
`update_work_package`, or create those few items with `create_work_package` instead.

**Depth.** Three levels is the working maximum: phase → task → subtask. Deeper means the phase
is really a subproject.

The result gives you `created: [{id, subject, parent_id, depth}]` — the subject-to-ID map the
next step needs — plus `complete`, and on failure `failed_subject` and `error`.

### 7. Relations

```python
by_subject = {wp.subject: wp.id for wp in tree.created}

create_work_package_relation(by_subject["Discovery"], by_subject["Scope agreed"], "precedes")
create_work_package_relation(by_subject["Scope agreed"], by_subject["Build"], "precedes")
create_work_package_relation(by_subject["Authentication flow"],
                             by_subject["Account dashboard"], "precedes")
create_work_package_relation(by_subject["Build"], by_subject["Portal live"], "precedes")
```

Prefer passing these to `create_work_package_tree` as `relations=[{"from_subject": "Discovery",
"to_subject": "Scope agreed", "type": "precedes"}]`, which does the tree and the edges in one
call. `create_work_package_relation` is for edges to work that already existed. Keep the count low — phase-level edges
where possible, task-level only for real dependencies the phase edge does not imply. See
[dependencies.md](dependencies.md#how-many-edges-and-where).

Duplicate subjects break the map. If the plan has two tasks called "Testing", they were badly
named anyway — fix the names in the plan, not the mapping code.

### 8. The plan document

```python
plan = create_work_package(project.id, subject="Project plan", type="Task", notify=False,
    description="""## Objective
Self-service billing and account management live by 2026-12-18.

## Scope
- Invoice history and PDF export
- Payment method management
- Two-factor authentication

## Out of scope
- Refund processing (deferred to 2027)
- Mobile app changes

## Approach
Four phases with gates at scope and design. Build runs in two-week sprints.

## Assumptions
- Ana at 60%, Ben and Cara full-time from 2026-11-02
- The existing component library needs no changes

## Critical path
Discovery → Scope agreed → Design → Authentication flow → cutover. About 120 hours,
ten weeks at the assumed availability, with one week of buffer before Portal live.

## Risks
- Legacy invoice export may not be reusable; spiked in Discovery
- Security review is an external queue, modelled as 3 days of lag

## Decisions
- 2026-09-28: phase-gate over pure agile, because the launch date is contractual
""")
```

`## Assumptions` is the section that ages worst and matters most: it is where the available
hours per week go, and it is what makes a slipped date interpretable later. On a project worked
on irregularly, write the hours you expect to get and revisit it once you know — see
[estimating-and-scheduling.md](estimating-and-scheduling.md#when-the-work-happens-in-gaps).

This is the project's living document — project documents are read-only through the API. Keep
it current with `update_work_package(plan_id, description_section_heading="Decisions",
description_section_markdown=...)`, which rewrites one section and leaves the rest alone.

### 9. Read it back, then report

```python
generate_project_progress_report(project.id)
list_work_packages(project.id, status="all", all_pages=True)
```

Check, and say out loud:

- Item count matches the confirmed plan.
- Phase dates span their children; nothing is undated that should not be — and nothing is dated
  that should not be, which is the more common error on a plan with no external deadline.
- **No date moved past a committed milestone.** Step 7's relations feed the scheduler, so
  dates can shift. If something moved, the plan as drafted did not fit — report it as a
  finding with the new date, not as a glitch.
- Effort total matches what you presented.
- Blocked items, if any, are the ones you intended.

Then report: project ID and URL, the counts by type, the critical path and end date, total
effort, what you substituted or assumed, and anything still pending (unassigned work, people
not yet members).

## When something fails

### The tree stops partway

`create_work_package_tree` is depth-first and stops at the first error, returning
`complete: false`, everything in `created`, plus `failed_subject` and `error`. Nothing is
lost and nothing is unknown.

**Do not re-run the whole tree.** You will duplicate everything in `created`. Instead:

1. Read `error`. Usually an unknown type, priority, or version name — it lists the valid
   values.
2. Fix that one item.
3. Find its intended parent's real ID in `created`.
4. Create **only the remainder** with
   `create_work_package_tree(project_id, parent_id=<that id>, work_packages=[<the rest>])`.
5. If several subtrees are left, repeat per parent.

For a single stubborn item, `create_work_package` with explicit arguments gives a clearer
error than a tree node does.

### Common failures

| Error | Cause | Fix |
|---|---|---|
| `Unknown type 'Phase'. Available types: ...` | The instance does not have it | Substitute `Task`, keep the hierarchy, tell the user |
| `Unknown version 'Sprint 1'` | Step 4 skipped | Create the version, then the remainder |
| `Unknown priority 'high'` | Case or name mismatch | Use the exact name from `get_work_package_options` |
| 422 naming `start_date` on a milestone | Milestone types take one date | Pass `due_date` only |
| 422 on dates | Parent/child or scheduler conflict | Let the phase inherit; fix the child's dates |
| `OutOfScopeError` | `OPENPROJECT_ALLOWED_PROJECTS` excludes it | Configuration, not a bug. Tell the user; do not route around it |
| Creating projects is refused | The server is restricted to named projects | Build into an existing allowed project with `create_work_package_tree` |
| 403 on create | The acting user lacks the permission | Report which; do not retry |

### The structure is wrong after the fact

Re-parent, do not recreate: `update_work_package(wp_id, parent_id=<new parent>)` keeps
history, comments, and logged time. `delete_work_package` takes every descendant with it, so
it is the wrong tool for restructuring — and its dry run is the check on whether you are about
to lose more than you meant to.

### Starting over

If the whole plan is wrong and nothing has been worked on, `delete_project(project_id)` —
dry run first, read the work package count, then `dry_run=False, confirm=True`. Note that
deleting projects needs an administrator: a project admin can create subprojects but not
delete them. Check `permitted` in the dry run before creating a project you may need to throw
away.

## Adding a plan to an existing project

Steps 3–9, skipping project creation, plus one thing first: **read what is already there.**

```python
get_work_package_options(project_id)
list_work_packages(project_id, status="all", all_pages=True)
```

Then decide where the new work attaches — under an existing phase, under a new one, or as a
subproject if it is really its own thing. Do not create a parallel structure next to one that
already exists; a project with two competing hierarchies is worse than either alone.

If the existing project has a convention — numbered WBS elements, a naming style, types used a
particular way — follow it. Consistency with what its readers already expect matters more than
the structure you would have chosen.
