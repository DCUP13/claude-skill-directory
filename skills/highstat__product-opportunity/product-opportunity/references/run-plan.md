# Run plan and budget

The skill picks its own path through these phases. It goes deep by working a funnel: cheap and wide first, expensive only for the few ideas that survive. Depth comes from good selection and from resuming across sessions, not from one huge context.

## Pick the starting point automatically

At the start of every run, before anything else:

1. `python3 <skill dir>/scripts/opps.py status`. It prints the skill and data directories, `run-state.md`, profile gaps, and due items in a few lines. Use those absolute paths for every read or write of personal state; the working directory is usually another project.
2. Decide:
   - Experiments past their end date → ask the user for the numbers first, log them with `opps.py exp-log`, then continue.
   - Watch items listed → check each trigger with one search; promote to `shortlist` if it fired.
   - `run-state.md` shows an unfinished run started within the last 14 days → resume from its next phase, unless the user asked for something new.
   - Profile incomplete or stale → interview (Phase 0).
   - The user named an idea to evaluate → skip to Phase 3 for that idea.
   - Otherwise → start a new run at Phase 1.
3. Tell the user in one line which path you chose.

## Phases

| Phase | Goal | Main tools | Output |
| --- | --- | --- | --- |
| 0 Interview | Hard facts about the founder | founder-interview.md | `founder-profile.md` in the data directory |
| 1 Wide scan | At least 30 raw signals from at least 3 money angles and 2 channel types | scripts, standard web search, parallel scan agents | rows with status `signal` in the database |
| 2 Shortlist | 5–8 candidates that pass hard filters | `opps.py list --status signal`, selection.md hard filters | status `shortlist` with scores |
| 3 Deep check | Proof of money, wedge, discoverability check, payout page, risk checks for the top 3 | scripts, targeted fetches, parallel deep agents | status `deep` with grades and links |
| 4 Killer pass | Try to kill the top 1–2 | fresh-context subagent | verdicts |
| 5 Deliver | The deliverable in SKILL.md, test registered | `econ.py`, `opps.py exp-add` | answer + status `recommended` |

Do not narrow before Phase 1 has 30 signals. If one angle produces nothing after a few tries, switch angle. If the founder named an idea, still log two or three alternatives found on the way for comparison.

## Parallel agents

Use subagents when your agent supports them and the user has not asked you to avoid them. Installing this skill counts as a request for parallel research during runs. If subagents are unavailable, do the same branches one after another with the same caps.

- **Phase 1:** start 2–3 scan agents at once (more only if the user asks for a deeper scan), each with one money angle and one channel, for example "abandoned demand × Chrome/Firefox extensions" or "orphaned users × WordPress". Use a cheaper, faster model for scan agents when your agent allows choosing one. Keep judgment (shortlist, deep check, delivery) on the main model.
- **Phase 3:** one deep agent per finalist, up to 3 at once; do a single finalist yourself instead of spawning an agent.
- **Phase 4:** the killer agent gets only the idea and its evidence, not the whole conversation.

Give every agent: the founder's hard filters in 5 lines, the angle and channel, the exact script commands, `opps.py exclusions` output, and these rules:

- Add each signal with `python3 scripts/opps.py add ...` as soon as it is found (the file is locked, so parallel writes are safe). Include the signal URL and a grade.
- Do not paste raw pages into the reply. Return at most 15 lines: what was searched, how many signals were added (with ids), the best 3 with one line each, and what blocked progress.
- Stop after about 15 searches or script calls, or after 3 in a row add nothing new.

## Budget rules

The goal is to keep a full run within a normal usage limit. This has not been measured yet; if a run hits the limit, tighten the caps below. Subagents draw on the same usage limit as the main session, and each one starts with an empty context, so use them for breadth, not by default.

1. **Scripts before browsing.** A script row costs tens of tokens; a fetched listing page can cost thousands. Use `scan.py`, `reviews.py --themes-only`, and `suggest.py` first. Open a page only for a fact a script cannot give, and only for finalists.
2. **Cache.** Scripts cache responses for 7 days in the data directory's `cache/` folder. Re-running a scan in a later session is free. Use `--fresh` only when the date matters.
3. **Write, don't hold.** Put signals in the database as you find them, then refer to ids. Read back only what a phase needs: `opps.py list --status shortlist`, not the whole file.
4. **Targeted reads.** When fetching a page, ask for the specific fields you need (price, last update, payout countries), not a summary of the whole page. Use the standard web search mode; use extended or deep modes only for a specific hard-to-find fact.
5. **Stop rules.** Per branch: 3 searches in a row without a new signal → switch the angle, channel, or vocabulary. Per run: in the main context, at most about 25 searches or script calls in Phase 1 (agents have their own caps) and about 10 per finalist in Phase 3.
6. **Dedupe.** Run `opps.py exclusions` once at the start and give it to agents. Never research an explored niche again unless its revisit rule allows it.
7. **Checkpoint after every phase.** Overwrite `run-state.md` in the data directory with: date, current phase, next phase, ids in play, open questions, and the next 3 actions. Keep it under 30 lines. If the session or the limit ends, the next run resumes from it instead of starting over.
8. **Stop at a phase boundary when the context or limit runs low.** Write the checkpoint, tell the user what is done and that saying "continue" (in any language) resumes, and stop. Never stop mid-phase without a checkpoint.
9. **Short delivery.** The deliverable is the strongest one to three ideas. Everything else stays in the database, available on request.

## run-state.md format

```markdown
# Run state
started: YYYY-MM-DD   updated: YYYY-MM-DD
brief: <one line: what the user asked>
phase done: <n>   next: <n>
in play: o21, o24, o30 (shortlist) ...
killed this run: o22 (reason), ...
open questions: ...
next actions:
1. ...
2. ...
3. ...
```

Delete the file or mark `phase done: 5` when the run is delivered.
