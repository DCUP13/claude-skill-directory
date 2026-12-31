---
name: workflow
description: "Runs multi step work the way a careful senior engineer would: triage before code, a PRD in prds/, open work in one task list, the changelog synced after, and lessons recorded when a mistake repeats. Hands PRD writing to create-prd and the changelog to update-project-docs. Use when a task spans several files or steps, changes architecture, needs a plan the user can review, or when the user says plan this, track this, or what did we learn."
---

# Workflow

One loop for any task bigger than a typo. Triage, plan in a PRD, track open work in one list, update the changelog when done, and write down what went wrong so it does not repeat.

Skip this for one file fixes: a typo, a copy change, a single obvious bug. Just fix those.

## The loop

1. **Triage.** Read the request and the code before touching anything.
2. **PRD.** Load `create-prd` and write `prds/<slug>.md`. Share it when the plan has a real choice in it.
3. **Track.** Put open work in the project's one task list. See Task tracking.
4. **Build.** Small steps. Verify each one.
5. **Sync the changelog.** Load `update-project-docs` to add the lines users would notice and print a specific commit message.
6. **Learn.** If the user corrected the same thing twice, add a line to `prds/lessons.md`.

Related skills, load them when the step comes up:

| Step | Skill |
| --- | --- |
| Writing the PRD | `create-prd` |
| Updating the changelog after a change | `update-project-docs` |
| Any git command that could discard work | `git-safety` |
| Scope starts to drift | `avoid-feature-creep` |
| Blocked on the user, or the next step needs them | `what-i-need-from-you` |
| Before a deploy or a public repo | `sec-check` |

## Triage

Before writing code, answer these in a few lines:

- What is missing, broken, or incomplete?
- What are two or three likely causes or approaches?
- Which one is most likely, and why?
- What is still unclear enough to ask about?

If the last answer is not empty, ask. One question, not five. Then wait.

For bugs, name the root cause before proposing the fix. A fix without a root cause is a guess.

## When a PRD is needed

Write one when any of these hold:

- three or more files will change
- the schema changes
- an architectural choice is being made (auth, hosting, data model)
- a bug took real investigation to diagnose
- the work will be referenced later as a guide

Skip it for a single file fix that is obvious from logs or types, a typo, a CSS tweak, or a copy change.

## Task tracking

Open work lives in one list. Use the first of these the project has:

1. The tracker the user already works in, such as Threadbear Tasks, Linear, or GitHub issues. Follow its own rules for when to add a task.
2. `task.md`, only if `AGENTS.md` or `CLAUDE.md` asks for one.
3. The checklist in the PRD.

- Keep one item in progress at a time when possible.
- An item is done after verification, not after the edit.
- Proof goes in the PRD's completion log, or in the commit body when there is no PRD: `YYYY-MM-DD HH:mm UTC`, what changed, and the verification command or outcome.

Good entry:

```
- 2026-09-15 18:40 UTC Fixed duplicate heartbeat writes in convex/stats.ts. Verified: npx convex dev clean, no OCC retries in dashboard for 10 min.
```

Bad entry:

```
- fixed heartbeat
```

## Where things live

| What | Where |
| --- | --- |
| Commands, rules, gotchas | `AGENTS.md`, under 200 lines. Add a folder map only where the layout is not obvious |
| Plans, decisions, proof | `prds/` |
| Changes users would notice | `changelog.md`, one line each |
| Everything else that changed | git commits with specific subjects |

Do not start a `files.md` or a log of finished tasks. Search the code and `git log` instead. Read `changelog.md` from the top and stop at the entries you need. `update-project-docs` has the rules, and runs on `/update`, `@update`, or "update project docs".

Claims about what shipped come from the diff, not from the plan.

## Execution style

- Keep the change set tight. The request sets the scope. Extra ideas go in the summary, not the diff.
- Use one subagent per research question when the task is big enough to benefit. Do not run parallel edits on the same file.
- Stop and re plan if the work stops making sense. Update the PRD, then continue.
- Before calling it done, ask: would a staff engineer approve this diff as is?

## Learning loop

`prds/lessons.md` is a flat list. One line per lesson, newest at the bottom:

```
- 2026-09-15 Do not add returns validators that duplicate the schema doc shape; share a validator constant instead.
```

Add a lesson when:

- the user corrects the same pattern a second time
- a verification step catches something the plan missed
- a tool or API behaved differently from the docs

Read `prds/lessons.md` at the start of any session in that repo.

## Never

- Deploy, publish, commit, or push. The user does those.
- Mark a task done without running the verification step in the PRD.
- Invent a date. Run `git log` or use the current UTC time.
- Write a PRD for a one line change.
