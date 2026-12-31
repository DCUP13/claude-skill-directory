<!-- GENERATED FILE - DO NOT EDIT BY HAND.
     Regenerate with: uv run scripts/generate_tool_docs.py -->

# Tool Index

Every OpenProject tool, grouped by area. First sentence of each tool's own
description; see SKILL.md for routing and reference/workflows.md for recipes.


## Projects

- `create_project` — Create an empty project.
- `delete_project` — Permanently delete a project with all its work packages, time entries, and documents.
- `get_project` — Get a project's metadata: identifier, description, parent, visibility, and health status (on track / at risk / off track) with its explanation.
- `list_projects` — List the projects you can see, optionally narrowed by a name or identifier search.
- `update_project` — Update a project's name, description, visibility, or health status — e.g.

## Work Packages

- `bulk_update_work_packages` — Apply the same change to many work packages: status, assignee, priority, version, dates, progress, description append, or clearing fields.
- `create_work_package` — Create one work package in a project, with any of its planning fields set up front: type, parent, assignee, priority, version, dates, estimate, and custom fields.
- `create_work_package_tree` — Create a nested hierarchy of work packages — e.g.
- `delete_work_package` — Permanently delete a work package — and all its descendants.
- `get_work_package` — Get one work package in full: description, dates, priority, version, assignee and responsible, effort (estimated/remaining/spent hours), progress, child IDs, and custom fields by name.
- `get_work_package_options` — List the valid values for work package fields in a project, in one call: statuses (with is_closed), types (with is_milestone), priorities, versions (sprints/releases, with dates and open/locked/closed status), and categories.
- `list_allowed_work_package_status_transitions` — List the statuses this work package may move to next under its workflow.
- `list_work_packages` — Find work packages, optionally filtered by status, type, assignee, priority, version, parent, due date, overdue, update time, or full-text search, and sorted.
- `update_work_package` — Change any planning field of one work package: subject, description, type, parent, assignee, responsible, priority, version, category, dates, effort, progress, or custom fields — and unset fields via `clear`.
- `update_work_package_status` — Move a work package to a new status, enforcing its workflow.

## Versions (Sprints and Releases)

- `create_version` — Create a version in a project — a sprint, release, or milestone bucket that work packages are planned into.
- `delete_version` — Delete a version.
- `update_version` — Change a version: rename it, move its dates, or change its status — e.g.

## Notes and History

- `add_work_package_note` — Post a markdown note to a work package's activity feed — the timestamped, attributed log the team reads.
- `list_work_package_activities` — Read a work package's history, newest first: comments (notes) and field changes such as 'Status changed from New to In progress'.

## Relations

- `create_work_package_relation` — Link two work packages: 'source <relation_type> target', e.g.
- `delete_work_package_relation` — Remove a relation between two work packages.
- `list_work_package_relations` — List every relation involving a work package, each phrased from its point of view — e.g.

## Members

- `list_project_members` — List the people (and groups) who are members of a project, with their roles.

## Time Tracking

- `create_time_entry` — Log time spent on a work package.
- `delete_time_entry` — Delete a time entry.
- `get_time_entry` — Get one time entry: hours, date, activity, comment, and what it was logged on.
- `list_time_entries` — List logged time, filtered by project, work package, user (or mine), and date range, newest first.
- `update_time_entry` — Correct a time entry's hours, date, comment, or activity.

## Reporting

- `generate_project_progress_report` — Snapshot a project's (or one version's) progress across ALL work packages, open and closed: counts by backlog / in progress / blocked / done, completion percentage, schedule health (overdue, due in 7 days, no due date, unassigned), effort totals, the blocked and most overdue items by name, and a ready-to-post markdown summary.

## Documents

- `get_document` — Read a project document: title and full markdown body.
- `list_project_documents` — List the documents in a project's Documents module — project-level markdown such as an architecture overview, roadmap, or runbook.

## Attachments

- `list_work_package_attachments` — List the files attached to a work package, and whether you may add more.
- `read_work_package_attachment` — Read an attachment.
- `upload_work_package_attachment` — Attach a file to a work package — typically a markdown document written by the agent, passed as `content` with a `file_name`.

## Diagnostics

- `get_operational_diagnostics` — Check the connection end to end: whether OpenProject is reachable, its version, which user your calls act as, whether tools are restricted to certain projects (OPENPROJECT_ALLOWED_PROJECTS), and recent error counts.
