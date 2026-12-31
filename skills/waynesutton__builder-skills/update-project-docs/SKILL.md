---
name: update-project-docs
description: "Keeps changelog.md short and true to what the code says shipped, moves old entries to an archive, then prints a specific commit message as plain text. Reads git history and the working tree, never memory, and refuses to log features it cannot see in source. Updates task.md or files.md only in projects whose rules ask for them. Use when a feature or fix lands, when the user says /update, @update, update project docs, or sync changelog, or when changelog.md and the code disagree."
---

# Update project docs

Activate with `/update`, `@update`, `update project docs`, or `sync project docs`.

`changelog.md` is the file this keeps true. Everything else already has a home:

| Question | Where the answer lives |
| --- | --- |
| What changed for users | `changelog.md` |
| What changed in the code, and when | git commits |
| Why, and how it was checked | the PRD in `prds/`, or the commit body |
| What is still open | the project's task list |
| Commands, rules, gotchas | `AGENTS.md` |

Truth comes from the repo, not from the conversation. If the diff does not show it, it did not ship.

## task.md and files.md

Do not create, read, or update these by default. Agents mostly open them to update them, and they go stale.

A project opts in by asking for them in its `AGENTS.md` or `CLAUDE.md`. Only then, follow [references/task-and-files.md](references/task-and-files.md). If the files exist and nothing asks for them, leave them where they are and do not trust them as a guide to the code.

## Run the sync

1. Find the root. `git rev-parse --show-toplevel`, or the workspace root without git.
2. Collect evidence. `git log --date=short -n 20`, `git status --short`, `git diff --stat`, and for the current change `git diff HEAD --stat` or the staged diff. See [references/evidence-rules.md](references/evidence-rules.md) for what counts.
3. Read the top of the changelog only: `head -n 40 changelog.md`. To check whether a change is already logged, search for it with `grep`. Never read the whole file.
4. Add the missing entries. Rules below.
5. Check the size. Archive if it is over the limit.
6. Check idempotency. If nothing new landed since the last entry, change nothing and say so.
7. Scan the lines you added for secrets and personal data. See the redaction section.
8. Print the commit message. Rules below.
9. Report in a few lines. Show the new changelog entry or say it was already current.

## changelog.md

Keep a Changelog format. `## [Unreleased]` at the top, then `## [x.y.z] - YYYY-MM-DD` blocks, each with `### Added`, `### Changed`, `### Fixed`, `### Removed` as needed.

- One line per change a user would notice, under 200 characters. Group related commits. The how goes in the PRD or the commit body, with a link if it helps.
- Write for the user of the project, not the author. "Uploads over 5 MB now show a progress bar" beats "refactored upload hook".
- Skip refactors, tests, dependency bumps, formatting, and generated files unless they change behavior.
- Dates come from `git log --date=short`. The release date is the date of the commit that bumped the version, or today's UTC date if it has not been committed yet. Never a placeholder, never a future month.
- If a version bump exists in `package.json` with no matching heading, add the heading.

## Archive old entries

Keep `changelog.md` under 150 lines. When it goes over:

1. Keep `[Unreleased]` and the newest releases that fit.
2. Move the rest, word for word, to the top of `prds/archive/changelog-YYYY.md`.
3. End `changelog.md` with a link to the archive.

Move entries, never delete them. Check that the line count of both files adds up before saving.

## Convex projects

When the repo has a `convex/` folder, the changelog can name Convex features, but only ones the source proves. [references/convex-detection.md](references/convex-detection.md) lists what file shows what.

Short version:

- A component counts only if `convex/convex.config.ts` registers it. A dependency in `package.json` is not proof.
- Crons count only if `convex/crons.ts` exists and registers a job.
- HTTP actions count only if `convex/http.ts` has a route.
- Auth counts only if `convex/auth.config.ts` or an auth component is present.
- AI model names count only if code or config names them. Do not guess which model built the app.

Prefer `none` over an invented value.

## Redaction

`changelog.md` is often public. Treat it that way.

- Never open `.env`, `.env.local`, or any secret store to fill in a doc. Env var names are fine to mention. Values never.
- Never include API keys, tokens, email addresses, phone numbers, street addresses, private hostnames, or application data records.
- Scan every line you add or move. Replace any address shaped text with `[redacted]` and say so in one line.
- Log behavior, not identifiers. "Signed webhook verification for inbound mail" is fine. The inbox address is not.

## Boundaries

- Edit only `changelog.md`, its archive, PRDs the user points at, and any file the project opted in to. Nothing else unless asked.
- Never commit, push, deploy, publish, or tag. Print the suggested commit message instead.
- Never remove or rewrite an older entry on your own. Correct one only when the current diff contradicts it, and flag the correction. If you just cannot find the code for it, leave it and say so.
- Do not call production APIs or query live data to make the docs richer.

## Commit message

Git is the detailed record, so the message has to say what changed. After syncing, print it as plain text in a code block. No `git add`, no `git commit`, no heredoc, no shell at all.

```
<type>: <the specific change>

- optional bullet when the change touches more than two concerns
- checked: <command or outcome>
```

- Type is one of `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`.
- Present tense, subject under 50 characters, no period at the end.
- Name the thing that changed. `feat: keep End Call visible on phones` works. `feat: update ui` does not.

## Report format

```
Synced changelog.md: 2.1.0 (2026-09-15), 3 added, 1 fixed.
Archived 2.0.x and older to prds/archive/changelog-2026.md.

Suggested commit: feat: show upload progress over 5 MB
```
