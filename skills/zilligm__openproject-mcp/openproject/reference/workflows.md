# OpenProject Workflows

Step-by-step recipes. Each assumes a `project_id` from `list_projects(search=...)`.
Names such as `"High"` or `"Sprint 4"` come from `get_work_package_options(project_id)`.

## Catch up on a project

```
generate_project_progress_report(project_id)
```

Counts across **all** work (open and closed), completion percentage, schedule health
(overdue, due in 7 days, no due date, unassigned), blocked and most-overdue items by
name, effort totals, and a markdown summary ready to post. Add `version="Sprint 4"` for
one sprint or release.

## Find work

```
list_work_packages(assigned_to_me=True, sort_by="due_date:asc")          # my queue, all projects
list_work_packages(project_id, overdue=True)                              # late, open items
list_work_packages(project_id, due_before="2026-10-01", sort_by="due_date:asc")
list_work_packages(project_id, version_ids=[3], status="all")             # a sprint, including done
list_work_packages(project_id, unassigned=True, priority_ids=[8])         # untriaged high priority
list_work_packages(project_id, parent_id=120, status="all")               # children of an epic
list_work_packages(search="payment timeout")                              # full text, everywhere
```

Results are summaries: dates, priority, assignee, progress, version. `has_more` means
there is another `page`; `all_pages=True` fetches everything (capped at 2000).
`filters_applied` states exactly what the result reflects.

## Read one ticket properly

```
get_work_package(wp_id)                          # description, effort, children, custom fields
list_work_package_activities(wp_id, limit=10)    # latest comments and changes
list_work_package_relations(wp_id)               # "is blocked by #12 ...", "precedes #20 ..."
```

## Create work

```
create_work_package(project_id, subject="Add rate limiting",
                    type="Feature", priority="High", version="Sprint 4",
                    start_date="2026-10-01", due_date="2026-10-08",
                    estimated_hours=6, assignee_id=4,
                    description="## Plan\n\n...\n\n## Status\n\nNot started.\n")
```

Omit `type` for the project default. A milestone takes one date: pass `due_date`.

## Break a feature down

```
create_work_package_tree(project_id, parent_id=120, work_packages=[
    {"subject": "Design", "type": "Task", "due_date": "2026-10-03", "children": [
        {"subject": "API contract", "estimated_hours": 2},
        {"subject": "Schema changes", "estimated_hours": 3},
    ]},
    {"subject": "Implementation", "type": "Task", "due_date": "2026-10-08"},
    {"subject": "Released", "type": "Milestone", "due_date": "2026-10-10"},
])
```

Created depth-first; if one item fails, the result lists everything created so far and
the failing item, so the tree is never half-known. For a brand-new project, call
`create_project` first and pass its ID.

## Change a ticket

```
update_work_package(wp_id, due_date="2026-10-15", priority="Normal")
update_work_package(wp_id, version="Sprint 5", assignee_id=7)
update_work_package(wp_id, clear=["assignee", "due_date"])       # unset fields
update_work_package(wp_id, custom_fields={"PR URL": "https://..."})
update_work_package(wp_id, percentage_done=80, validate_only=True)  # would it save?
```

Only the fields you pass change; values already current are skipped, and the result's
`changed_fields` says what really changed.

## Move a status

```
update_work_package_status(wp_id, "In progress")
```

If the workflow forbids it, the error lists the statuses allowed from the current one.
`list_allowed_work_package_status_transitions(wp_id)` shows them up front.

## Track progress on a coding task

Give the description stable sections and keep them current:

```
update_work_package(wp_id, description_section_heading="Status",
                    description_section_markdown="- API done, tests passing\n- Next: migration",
                    percentage_done=60, notify=False)
update_work_package(wp_id, description_section_heading="Links",
                    description_section_markdown="- Branch: `feat/rate-limit`\n- PR: https://git.example/pr/42")
```

Only the named section is rewritten; everything a person wrote elsewhere is preserved.
Then log the milestone in the timeline:

```
add_work_package_note(wp_id, "Merged the API change (PR #42). Migration next.", notify=False)
create_time_entry(wp_id, hours=2.5, comment="Rate limiter + tests", activity="Development")
```

A longer design document belongs in an attachment:

```
upload_work_package_attachment(wp_id, file_name="rate-limiting-design.md", content="# Design\n...")
```

## Run a sprint

```
sprint = create_version(project_id, "Sprint 5", start_date="2026-10-01", end_date="2026-10-14",
                        description="Goal: ship rate limiting")
bulk_update_work_packages([...ids], version="Sprint 5")                          # dry run
bulk_update_work_packages([...ids], version="Sprint 5", dry_run=False, confirm=True)
generate_project_progress_report(project_id, version="Sprint 5")                 # mid-sprint check
update_version(sprint.id, status="closed")                                       # sprint done
```

A new version is usable immediately. Unfinished work moves to the next sprint with
another bulk update. `delete_version` refuses while work is still assigned — close
finished sprints rather than deleting them, to keep their history.

## Change many tickets at once

```
matches = list_work_packages(project_id, version_ids=[3], status="open")
bulk_update_work_packages([...ids], version="Sprint 5")                            # dry run: validates each
bulk_update_work_packages([...ids], version="Sprint 5", dry_run=False, confirm=True)
```

The dry run asks OpenProject to validate each item — workflow, permissions, field rules
— and reports per-item eligibility. Changes combine: `status`, `assignee_id`,
`priority`, `version`, dates, `percentage_done`, `append_description_markdown`, `clear`.
Report failures individually.

## Dependencies

```
create_work_package_relation(12, 15, "blocks")              # #12 blocks #15
create_work_package_relation(20, 21, "precedes", lag_days=2)
list_work_package_relations(15)                             # "is blocked by #12 ..."
delete_work_package_relation(relation_id)                   # dry run first
```

The progress report counts an item as blocked while any of its blockers is still open.

## Time

```
create_time_entry(wp_id, hours=1.5, comment="Code review")          # spent_on defaults to today
list_time_entries(mine=True, spent_from="2026-09-14", spent_to="2026-09-20")   # includes total_hours
update_time_entry(entry_id, hours=2)
```

If the instance requires an activity, the error lists the valid ones.

## Project health

```
report = generate_project_progress_report(project_id)
update_project(project_id, status="at_risk",
               status_explanation="3 items overdue on the auth epic; see the latest report.")
```

## Project-level living documents

Project documents are read-only through the API (`list_project_documents`,
`get_document`) — read them for context. For a document an agent maintains, create one
work package to hold it and keep its description in sections:

```
doc = create_work_package(project_id, "Architecture notes", type="Summary task",
                          description="## Overview\n\n...\n\n## Decisions\n\n...\n")
update_work_package(doc.id, description_section_heading="Decisions",
                    description_section_markdown="- Use Postgres advisory locks", notify=False)
```

## Delete something

```
delete_work_package(wp_id)                               # dry run: subject, children, logged hours
delete_work_package(wp_id, dry_run=False, confirm=True)
```

Deleting a work package deletes its children too. `delete_project` works the same way
and reports how many work packages go with it.
