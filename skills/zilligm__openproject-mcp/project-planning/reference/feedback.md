# Feedback log

Field notes from agents and people who used this skill or the OpenProject MCP tools on a
real project. It is the input for the next revision of the skill. Entries are evidence,
not instructions: an entry changes how you plan only once it has been applied to
`SKILL.md` or a reference file.

## Before you plan

Skim the entries with `Status: open`. They record pitfalls that are known but not yet
fixed in the skill, and some have a workaround.

## Adding an entry

Add feedback after a planning or replanning session in which something in the skill,
a reference file or the OpenProject tools got in the way, was missing, or worked
notably well. One entry per finding, newest session at the bottom, IDs continue the
sequence (`F12`, `F13`, ...). Keep each entry short and concrete:

```markdown
### F<n>: <one-line finding>

- **Source:** <date>, <project>, <what you were doing>
- **Target:** SKILL.md <section> | reference/<file> | openproject MCP (<tool>) | planning practice
- **Observed:** what happened, with the concrete case
- **Impact:** what it cost (rework, a failed call, a wrong assumption, ...)
- **Suggestion:** the change you would make, and where
- **Status:** open
```

Status is `open`, `applied (<where>, <date>)` or `rejected (<why>)`. When you apply an
entry to the skill, update its status rather than deleting it, so the reasoning stays.

Don't put private project data in an entry (credentials, real IPs or MACs, personal
data). Describe the shape of the problem instead.

---

## 2026-10-03/06: netsim (UniFi firewall simulator, solo project, two PCs)

Context: an existing OpenProject plan (Goal / Context / Scope / Done when / Notes tasks,
bold labels rather than headings) was replanned when the owner said the tool should be
an interactive web app rather than a CLI with an HTML report.

### F1: Framing never asks how the deliverable will be used

- **Source:** 2026-10-03, netsim, deciding on a dependency for the data models
- **Target:** SKILL.md, Framing questions
- **Observed:** The plan treated the HTML output as a secondary report and the CLI as
  the product. The owner wanted an interactive visual app. It came out by accident, when
  a dependency was assessed "for a CLI tool you run on your own machines".
- **Impact:** v0.3 and v0.4 epics restructured (1 epic renamed, 4 tasks rescoped,
  6 tasks and 1 version added). It was caught before UI code existed, so the cost was
  replanning only.
- **Suggestion:** Add a framing row: "How will the owner or users interact with the
  result day to day (terminal, report, interactive app, API)?" It decides the epics.
- **Status:** applied (SKILL.md, Framing questions, 2026-10-06)

### F2: Framing doesn't cover access and environment constraints

- **Source:** 2026-10-03, netsim, choosing the next task
- **Target:** SKILL.md, Framing questions; reference/dependencies.md
- **Observed:** Only one of the owner's two PCs could reach the router. This was known,
  but tasks weren't labelled by where they can be done. After the one task that was
  possible on the current PC was finished, every remaining engine task turned out to be
  blocked behind work on the other PC.
- **Impact:** The critical path was only discovered mid-milestone, and a hand-over doc
  had to be written in a hurry.
- **Suggestion:** Add a framing row "Which machines, accounts or people can access what?",
  and in dependencies.md treat access as a resource. Mark tasks with a category (e.g.
  "router access") and schedule the constrained, ground-truth-gathering tasks first.
- **Status:** applied (SKILL.md Framing questions; reference/dependencies.md "Access is a dependency too", 2026-10-06)

### F3: Data handling and privacy missing from "plan the unglamorous work"

- **Source:** 2026-10-03, netsim, three separate sessions
- **Target:** SKILL.md, rule 7
- **Observed:** The project handles private network exports (MACs, public IPs). The
  convention for keeping raw files out of git was patched three times as new file names
  appeared (an edited copy, the export agent's default file name, router dumps).
- **Impact:** Three near-misses where private data would have been committable.
- **Suggestion:** Add data handling to rule 7's list: where sensitive inputs live, how
  raw and sanitized files are named, what enforces it (e.g. a `.gitignore` infix
  pattern). Plan it as a setup task on day one.
- **Status:** applied (SKILL.md rule 7, 2026-10-06)

### F4: Scope and Done when contradicted each other in one task

- **Source:** 2026-10-03, netsim, implementing the rule matcher
- **Target:** reference/decomposition.md
- **Observed:** Scope said "returns a bool". Done when required clients without an IP to
  be treated as "any address in their network", which needs a third outcome (partial).
- **Impact:** The implementing session had to deviate from the Scope and justify it.
- **Suggestion:** Add a review step when writing tasks: check each Done-when item can be
  met within the Scope as written. Specify outcomes precisely and interfaces loosely
  ("returns the outcome with reasons", not "returns a bool").
- **Status:** applied (reference/decomposition.md, "Read the two against each other", 2026-10-06)

### F5: Tasks that encode external behaviour need the spec as a dependency

- **Source:** 2026-10-03, netsim, rule matcher vs. the semantics spec
- **Target:** reference/dependencies.md
- **Observed:** The matcher depended only on the data models, but it encodes how the
  UniFi firewall behaves, which the (unwritten) semantics spec owns. Nine assumptions
  had to be marked unverified and handed back to the spec task.
- **Impact:** Acceptable this time because the assumptions were listed with IDs.
  Otherwise they would have been silent guesses.
- **Suggestion:** In dependencies.md: a task that encodes outside behaviour either
  depends on the spec, or its Done when includes "assumptions listed with IDs and posted
  on the spec task".
- **Status:** applied (reference/dependencies.md "Work that encodes someone else's behaviour", 2026-10-06)

### F6: No single place for decisions; they were copied into four places

- **Source:** 2026-10-03, netsim, replanning
- **Target:** SKILL.md, "Give the plan somewhere to live"
- **Observed:** The project had no "Project plan" work package. The repo has a CLAUDE.md
  that sessions read. Each decision was written to CLAUDE.md, the project description,
  the epic and the task notes.
- **Impact:** Four copies to keep in sync. The status section in CLAUDE.md was already
  stale at the start of the session.
- **Suggestion:** When the repo already has an agent context file (CLAUDE.md or
  similar), make an explicit choice: decisions live in one place and the other links to
  it. Status lives in the tracker only; docs link to it rather than restating it.
- **Status:** applied (SKILL.md "Give the plan somewhere to live", 2026-10-06)

### F7: The recommended `## Done when` headings weren't reconciled with existing bold labels

- **Source:** 2026-10-03, netsim, ticking acceptance criteria
- **Target:** SKILL.md, "Give the plan somewhere to live"; openproject MCP (update_work_package)
- **Observed:** The skill recommends `## Done when`. The project used `**Done when**`,
  which `description_section_heading` can't find, so every checkbox tick re-sent the
  whole description.
- **Impact:** Large rewrites for one-character changes, with a risk of silently changing
  formatting (it happened once: a description's escaped markdown was normalised).
- **Suggestion:** Skill: when a project already has a description style, check it works
  with the section-update tool and say so if it doesn't, before adding tasks in that
  style. MCP: see F9.
- **Status:** applied (SKILL.md "Give the plan somewhere to live"; `upsert_markdown_section` now treats a standalone `**Bold label**` line as a section and keeps its form, 2026-10-06)

### F8: Replanning has no "find stale references" step

- **Source:** 2026-10-06, netsim, preparing a hand-over to the other PC
- **Target:** SKILL.md, Replanning
- **Observed:** A task still told the user to run `python validate.py`, a command that
  had been replaced by a package entry point two tasks earlier.
- **Impact:** It would have failed on first use on the other machine.
- **Suggestion:** Add to Replanning: when a task renames a path, command, file or
  concept, search open work packages and docs for the old name. Make "references
  updated" a standard Done-when item for such tasks.
- **Status:** applied (SKILL.md Replanning, "Something got renamed", 2026-10-06)

### F9: MCP: one read-only field fails the whole update

- **Source:** 2026-10-03, netsim, ticking boxes and setting progress
- **Target:** openproject MCP (update_work_package)
- **Observed:** `update_work_package` with a new description plus `percentage_done`
  returned 422 "% Complete ... is not writable" (progress is status-based on this
  instance), and the description change was lost too. `create_work_package` documents
  this; `update_work_package` doesn't.
- **Impact:** One failed call and a retry.
- **Suggestion:** Check which fields are writable before saving and drop read-only ones
  with a warning (or fail listing them). Show the progress mode in
  `get_work_package_options`. Workaround: don't set `percentage_done`; change the status.
- **Status:** applied (`read_only_conflicts` refuses the call before sending and names the tool parameter plus the way out, so nothing in the payload is lost, 2026-10-06)

### F10: MCP: missing batch operations for planning

- **Source:** 2026-10-03, netsim, reviewing future tasks and building a replan
- **Target:** openproject MCP
- **Observed:** Reading 7 task descriptions took 7 `get_work_package` calls, and 6
  dependency links took 6 `create_work_package_relation` calls after the tree was built.
  Ticking one checkbox meant rewriting the whole description.
- **Impact:** Many round trips. Full-description rewrites risk clobbering text.
- **Suggestion:** A batch get (or `list_work_packages` with descriptions); relations in
  `create_work_package_tree` by sibling subject; a "set checklist item" operation that
  matches the item text; section updates that also match bold-label sections.
- **Status:** applied in part (2026-10-06): `list_work_packages(include_descriptions=True)` replaces N reads, and `create_work_package_tree(relations=[...])` links by subject in the same call. A batch-get tool and a set-checklist-item tool were rejected — 38 tools already, and tool sprawl costs selection accuracy; the checklist case is now served by bold-label section updates instead.

### F11: MCP: notes are posted with `author: null`; notifications default on

- **Source:** 2026-10-03, netsim, end-of-session notes
- **Target:** openproject MCP (add_work_package_note, update tools)
- **Observed:** Note responses show `author: null`. All edits notified watchers by
  default during a replan of about 20 changes.
- **Impact:** On a shared project, readers can't tell who wrote a note, and a replan
  floods inboxes.
- **Suggestion:** Check that the API token's user is attributed (and report it in
  `get_operational_diagnostics`). Skill: for bulk replans, pass `notify=false` and post
  one summary note instead.
- **Status:** applied (`add_work_package_note` re-reads the activity when OpenProject's POST reply omits `_links.user`, which is why author was null; the notify guidance was already in the skill, 2026-10-06)

### F12: Session notes stated temporary facts

- **Source:** 2026-10-03, netsim, end-of-session notes
- **Target:** SKILL.md, "Give the plan somewhere to live"
- **Observed:** Notes said "commit X, not pushed yet". It was pushed minutes later, and
  notes can't be edited, so the log now permanently says otherwise.
- **Impact:** Minor, but misleading for a later reader.
- **Suggestion:** Keep notes to facts that stay true (done, decided, left). Temporary
  state goes in the description's `## Status` section, which the skill already
  recommends.
- **Status:** applied (SKILL.md "Give the plan somewhere to live", 2026-10-06)

### F13: What worked: confirm the plan before building

- **Source:** 2026-10-03, netsim, restructuring v0.3
- **Target:** SKILL.md, step 4
- **Observed:** Showing the restructure as a table first let the owner correct two
  things before anything was created: groups were editable in v0.3 rather than later,
  and network editing was pulled forward into v0.3.1. The one part built without a
  shown breakdown (the v0.3.1 tasks, from "break that down") went through unreviewed.
- **Impact:** No rework on anything that was confirmed.
- **Suggestion:** Keep step 4 as is. Treat "break that down" as a request for a
  proposal, not as confirmation.
- **Status:** applied (SKILL.md step 4 — "break that down" is a request for a proposal, not a confirmation, 2026-10-06)

---

## 2026-10-08: netsim (review of the web-app phase after the engine was built)

Context: the v0.3 web-app epic (6 tasks, written 2026-10-03) was reviewed at the owner's
request once the v0.2 engine and CLI were done. The review added 2 tasks to the phase,
2 elsewhere, and changed the scope of 5 tasks.

### F14: No replanning trigger when an earlier phase delivers

- **Source:** 2026-10-08, netsim, reviewing the v0.3 plan before starting it
- **Target:** SKILL.md, Replanning
- **Observed:** The v0.3 tasks were written before the engine existed. Building the engine
  produced facts the plan couldn't know: two new verdicts and a cell aggregate, a new rule
  origin, real data sizes (a 46 × 60 table, cells holding hundreds of flows), a 2-second
  recompute, and the fact that every result rested on unverified claims. Most of the gaps
  the review found came from these. The review happened only because the owner asked.
- **Impact:** Without the review, the skeleton and later tasks would have been built to an
  outdated spec. Five task scopes changed and two tasks were added before any code existed.
- **Suggestion:** Add a Replanning bullet: "An earlier phase delivered: before starting the
  next one, re-read its tasks against what was built (names and concepts, data sizes,
  timings, open assumptions)." Optionally make it a first checklist item of the later
  phase, so it can't be skipped.
- **Status:** applied (SKILL.md Replanning, "An earlier phase delivered", 2026-10-10)

### F15: Framing asks how the result is used, not what questions users bring to it

- **Source:** 2026-10-08, netsim, same review
- **Target:** SKILL.md, Framing questions (the F1 row)
- **Observed:** The F1 row got the form right (an interactive app). The views were then
  derived from the data the engine produces (topology, matrix, traces) rather than from the
  owner's questions: "what should I fix?", "can X reach Y on a port that isn't declared?",
  "how far can I trust this?". So the plan missed an overview of findings, a free-form query
  and a way to show assumptions. By then the owner's real use was already visible in how
  they had worked through the CLI output.
- **Impact:** Three gaps found late (2 scope changes, 1 new task).
- **Suggestion:** Extend the F1 row: "...and which questions they will bring to it. Features
  follow from the questions, not from the data that happens to be available."
- **Status:** applied (SKILL.md Framing questions, extended the F1 row, 2026-10-10)

### F16: Rule 7 doesn't mention the security of the deliverable itself

- **Source:** 2026-10-08, netsim, same review
- **Target:** SKILL.md, rule 7
- **Observed:** The plan had a localhost-only web server that will write files. It covered
  binding to localhost, but nothing against requests from other sites in the same browser
  (cross-site requests, DNS rebinding). Rule 7 lists data handling (F3) but not who can
  reach what is built, or what it can change.
- **Impact:** Caught at review time, before any code. Later, it would have been a retrofit
  across every write endpoint.
- **Suggestion:** Add to rule 7's list: "the security of what you ship: who can reach it,
  and what it can read or change".
- **Status:** applied (SKILL.md rule 7, one clause in the list, 2026-10-10)

### F17: The skill doesn't trigger for "review the plan"

- **Source:** 2026-10-08, netsim, same review
- **Target:** SKILL.md frontmatter (description triggers)
- **Observed:** The owner asked to "review the plan for <epic> and its tasks". The agent
  didn't load the skill, because the description names planning, scoping and restructuring
  but not reviewing. As a result, the skill's guidance for bulk replans (`notify=false`
  plus one summary note) wasn't followed: about 15 changes went out with notifications on.
  The open-feedback check before planning was skipped too.
- **Impact:** Notification noise. More importantly, a review is exactly when the skill's
  checks are worth having.
- **Suggestion:** Add triggers such as "review the plan", "is anything missing from the
  plan", "check these tasks before we start" to the description.
- **Status:** applied (SKILL.md description triggers; the bulk `notify=False` guidance also moved into SKILL.md Replanning, "Record why", since it was only in build-sequence.md, 2026-10-10)
