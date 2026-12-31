# task.md and files.md

Rules for projects that ask for these files in `AGENTS.md` or `CLAUDE.md`. Skip this page otherwise.

## task.md

Open work only. Finished work is in git and the PRD.

- Sections: `## To Do`, `## In Progress`, `## Completed`.
- Move an item to Completed only if its verification step ran. If a check has not run, leave it In Progress and name the check.
- Completed entries: `- [x] YYYY-MM-DD HH:mm UTC <what>. <PRD path if any>. Verified: <command or outcome>.`
- Keep the ten newest completed entries. Move older ones, word for word, to `prds/archive/task-YYYY.md`.
- Read To Do and In Progress. Do not read the completed history.

## files.md

One line per file that matters, grouped by folder. What it is for, not how it works.

```
## convex/
- `schema.ts` tables and indexes
- `stats.ts` heartbeat mutation with 10s dedup window, page view inserts
```

- Search for the files in the diff with `grep`. Add the new ones and fix the lines the diff made wrong. Do not read the whole file.
- Skip `node_modules`, `_generated`, lockfiles, build output, and assets unless they are hand written.
- Keep each line under 150 characters.
