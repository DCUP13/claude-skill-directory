---
name: subq-orchestrator
description: "This skill should be used to delegate ultra-long-context tasks (up to 4M tokens) to SubQ Savant 1.5 (`subquadratic/subq-savant-1.5` via OpenRouter), run Savant 1.5 inside Codex CLI (`codex` and `codex-batch` with live `--max-usd`/`--total-usd` budget caps, `--resume`, two-stage `--schema`, and `--worktree`), run calibrated probabilistic decisions (up to 384K tokens, 1–256 questions) with SubQ Snap 1.3 (`subquadratic/subq-snap-1.3`), or execute stateful Open Souls turns (`soul` mode—Artifex Maximus or custom blueprints). Enforces egress guards, cost gates, OpenRouter `data_collection: deny` (API modes), prefix caching, and citation verification. Triggers on 'SubQ Savant', 'Savant 1.5', 'Savant in Codex', 'codex-batch', 'SubQ Snap', 'Artifex Maximus soul', 'subq-orchestrator', 'delegate to Savant', '4M context', 'run Snap decision'."
argument-hint: "<run|estimate|codex|codex-batch|snap|soul> ... [--context <paths>] [--max-usd N]"
---

# SubQ Orchestrator (Savant 1.5 4M + Codex Agent/Batch + Snap 1.3 + Open Souls)

Five execution modes over Subquadratic's sparse-attention stack, routed through the **SubQ API** (`https://api.subq.ai/v1`, `SUBQ_API_KEY`) by default (`provider_priority` in `config.json`), with `--via openrouter` available when per-request `data_collection: deny` or OpenRouter's pricing is wanted:

1. **`run` / `estimate` (SubQ Savant 1.5 packed API, `subq-savant-1.5` on `subq` / `subquadratic/subq-savant-1.5` on `openrouter`, 4,194,304 tokens)**: One-shot packed delegation across 10 task personas (`reader`, `synthesizer`, `reviewer`, `adjudicator`, `architect`, `builder`, `extractor`, `seer`, `chat`, `raw`) with no local tools. Flat 4M list pricing (`$0.10/M` uncached, `$0.01/M` cached, `$0.50/M` output; run `status` or `models --refresh` to refresh the 24h OpenRouter live-pricing cache).
2. **`codex` (Codex CLI agent mode, `codex exec` + Savant 1.5)**: Runs any Savant persona inside local **Codex CLI** (`wire_api = "responses"`, `--ignore-user-config`, cached 4M catalog, isolated `CODEX_HOME` with empty `skills/` and symlinked `sessions/`) with sandboxed shell execution, file edits (`builder` or `--worktree`), persisted sessions by default (`--resume <thread_id>`), live session-log spend enforcement (`--max-usd`), automatic 75% soft wrap-up resume (`--max-commands`, `--no-auto-wrapup`), 180s inactivity detection (`--idle-timeout`), 30s stderr heartbeats, bounded tool output (`--max-tool-tokens 2500`), zero-command detection (`--min-commands`), and safe two-stage `--schema` formatting.
3. **`codex-batch` (Parallel Codex fan-out)**: Fans out a directory or glob of packets across `--parallel N` Codex workers with a shared live budget (`--total-usd`), optional `--per-item-usd` cap, live stderr progress, idempotent `--resume` via `batch-state.json`, and automatic per-packet item coverage checks.
4. **`snap` (SubQ Snap 1.3, `subq-snap-latest` via `/v1/systemone` on `subq` or `subquadratic/subq-snap-1.3` via `/api/v1/decisions` on `openrouter`, 393,216 tokens)**: Fast calibrated probabilities, categorical choices, and rubric scores across 1–256 simultaneous questions (`$0.04/M` list input, **`$0.00` output**).
5. **`soul` / `soul-status` / `soul-reset` (Open Souls Cognitive Architecture)**: Stateful `WorkingMemory` + `MentalProcess` state machine + alphabetical `Subprocesses` where **Snap 1.3** powers `mentalQuery`/`decision`/`mentalScore`/`mentalBatch` and **Savant 1.5** powers `internalMonologue`/`externalDialog`/`brainstorm`. Defaults to **Artifex Maximus** and accepts custom Python `--blueprint` files.

```bash
S=~/.claude/skills/subq-orchestrator/scripts/savant_exec.py

# 1. Savant 1.5 packed 4M profiles (quote first with `estimate`, then `run`)
uv run $S estimate reader "Trace all callers and state mutations of auth tokens." --context .
uv run $S run reader      "Trace all callers and state mutations of auth tokens." --context . --reasoning medium
uv run $S run adjudicator "Rank rival readings across the dossier." --context dossier/ --schema schema.json --reasoning medium
uv run $S run seer        "Transcribe pages 1-3 with doubt markers." --attach scan.pdf

# 2. Codex CLI agent mode (persisted by default; live --max-usd cap; two-stage --schema; --resume)
uv run $S codex reviewer "Audit scripts/ for bugs and run the test suite." --estimate
uv run $S codex reviewer "Audit scripts/ for bugs and run the test suite." --max-usd 0.50 --reasoning medium
uv run $S codex reviewer "Finish write-up from earlier lookups." --resume <thread_id> --max-usd 0.50
uv run $S codex builder  "Implement CSV export and verify tests pass." --worktree --max-usd 1.00 --approved-usd 1.00

# 3. Parallel Codex fan-out over packets with shared budget and coverage verification
uv run $S codex-batch reviewer packets/ --brief-file BRIEF.md --schema schema.json --parallel 3 --total-usd 5.00 --approved-usd 5.00 --out-dir results/
uv run $S codex-batch reviewer packets/ --brief-file BRIEF.md --schema schema.json --parallel 3 --total-usd 5.00 --approved-usd 5.00 --out-dir results/ --resume

# 4. SubQ Snap 1.3 (1 to 256 typed questions, $0 output) & Open Souls
uv run $S snap "Does this diff modify auth, crypto, or billing?" --type noul --context diff.patch
uv run $S snap --questions-file triage_rubric.json --context . --json
uv run $S soul "Inspect the citation verifier for edge cases." --context scripts/ --trace

# 5. Diagnostics, spend ledger, and citation verification
uv run $S status && uv run $S spend && uv run $S failures --last 5
uv run $S verify <output.md>
```

## Choosing the Right Mode

- **Pre-fetch locally, then use `run` (packed API)** whenever deterministic lookups can be computed locally for `$0`. Packing a pre-built dossier into one `run` call costs ~$0.01–$0.03, supports native `--schema` and `--attach` PDFs, enforces per-request `data_collection: deny` on OpenRouter (the SubQ API has no such flag), and avoids quadratic tool-loop growth.
- **Use `codex` / `codex-batch`** only when Savant must inspect files interactively, run tests, edit code, or issue follow-up queries that depend on intermediate results. Keep batch packets small (5–6 items rather than 12) so conversations stay short and cheap per item.
- **Use `snap`** for pre-flight routing gates, binary safety checks (`noul`), multi-way classification (`choice`, up to 2,500 options), or 1–256-question rubric scoring over up to 384K tokens at `$0` output cost.
- **Use `soul`** for multi-turn stateful collaboration with **Artifex Maximus** or a custom `--blueprint`.
- **Skip `subq-orchestrator`** for small single-file edits completable directly, or when the user specifically requests GPT-6.3 Astra (`codex-orchestrator`) or Gemini 4 (`gemini-orchestrator`).

## Procedure & Gotchas

1. **Quote first (`estimate`, `codex ... --estimate`, `codex-batch ... --estimate`).** `codex --estimate` models quadratic (triangular) context growth across API calls (`--est-calls`, `--est-growth-tokens`) instead of flat turn cost. Inspect `left out:` lines and ceilings before launching.
2. **Always cap `codex` spend live with `--max-usd` (and `codex-batch` with `--total-usd`).** `--approved-usd` is the pre-flight gate (`.claude/rules/paid-api-spend.md` enforces `$0.00` until approved; otherwise `$0.50` gate and `$10.00` daily ceiling—caps above the gate still require `--approved-usd <N>`). `--max-usd` polls Codex's persisted session JSONL every 3s, stops the child process group at the cap, and records stopped/signaled/timed-out spend to `ledger.jsonl` so daily limits stay accurate.
3. **Never pass raw `--output-schema` during tool-using Codex runs.** Passing `--output-schema` directly to `codex exec` causes Savant to skip tool calls and emit empty or fabricated JSON. By default, `codex --schema` runs Stage 1 with tools and no schema, then Stage 2 via packed chat API (`effort=low`, `profile=codex-format`, strict `json_schema`, egress-scanned) to emit strict JSON; tool-requiring profiles also fail automatically when `commands < --min-commands` (default `1`).
4. **Keep sessions persisted, cap command loops, and let soft wrap-up synthesize.** `codex` persists sessions by default (use `--ephemeral` only for tiny uncapped probes), prints `THREAD_ID=...` at startup, and emits 30s stderr heartbeats (`[90s] cmds=... calls=... cost=$...` for `codex`; `[90s] reasoning_chunks=... answer_chars=...` for `run`) unless `--quiet` is passed. Instructions cap exploration at `<=25` batched commands by default (`--max-commands N` enforces a runtime checkpoint), and persisted runs automatically trigger a one-shot soft wrap-up at 75% of `--timeout` or `--max-usd`—stopping exploration and auto-resuming once at `effort=low` to write the final report instead of discarding research on a hard timeout. `--idle-timeout 180` fails fast on post-sleep dead sockets instead of hanging.
5. **Bound tool outputs and keep skills isolated.** Every stdout line and every polling check on a slow command resends the entire growing conversation. `codex` passes `-c tool_output_token_limit=2500` by default (`--max-tool-tokens`), instructs Savant to batch lookups and use generous `yield_time_ms` waits, and isolates `CODEX_HOME` with an empty `skills/` directory (and symlinked `sessions/`) to prevent `~/.codex/skills` scan errors and ~50K-token prompt bloat per call.
6. **Match reasoning effort and `max_tokens` to the route.** On `subq` (131K output limit, billed only on actual output tokens), `--reasoning medium` maps to `low` with a stderr notice (SubQ accepts `low`/`high`/`max`; pass `--via openrouter` for native `medium` or `--reasoning high` explicitly), `codex` profiles default to `low` unless `--reasoning` is passed, default `max_tokens` stays generous (`>=64,000` for `low`, `>=96,000` for `high`, `131,072` for `max`) to reduce the risk of reasoning clipping the answer, and `--reasoning-tokens` is rejected on `subq` because shrinking `max_tokens` causes `finish_reason=length` with 0 answer chars. On OpenRouter, combined reasoning + visible answer is capped at 32,768 tokens (`none` is rejected), so prefer `--reasoning low` or `medium` (`codex` defaults high/max profiles to `medium`). Direct SubQ also closes SSE streams at about 30 minutes.
7. **Preserve privacy, scope, and prefix cache.** Narrow `--cd` in `codex` mode (it relies on account privacy at `openrouter.ai/settings/privacy`). Use `--pack-order size-desc` on `run` when small working files change beside large static corpora.
8. **Antigravity sandbox note.** From Antigravity (`agy`), `read_file` reads `~/.claude/skills/subq-orchestrator/*` sandboxed, while `run_command` needs `BypassSandbox: true` to read `~/.config/env/secrets.env`, read/write `~/.codex/sessions` and `~/.claude/data/subq-orchestrator/`, and reach `openrouter.ai` or `api.subq.ai`.
9. **Verify trailers and citations.** Check `<!-- savant-exec: ... -->` / `<!-- codex-exec: ... -->` (`turns`, `commands`, `cost`, `citations`) and discount any claim resting on a `not_found` quote.

## Key CLI Options

- **Shared (`run`, `estimate`, `codex`, `codex-batch`, `snap`, `soul`)**: `--approved-usd N`, `--allow PATH ...`, `--redact`, `--via subq|openrouter|baseten|anyrouter` (default `subq`; `codex`, `codex-batch`, `snap`, `soul` require `openrouter` or `subq`), `--timeout SEC`, `--idle-timeout SEC` (default `180` on `run`/`codex`/`codex-batch`; `0` disables).
- **Savant packed (`run`, `estimate`)**: `--context PATH ...`, `--pack-order path|size-desc`, `--model`, `--reasoning minimal|low|medium|high|xhigh|max` (`medium` maps to `low` on `subq`), `--answer-tokens N`, `--reasoning-tokens N` (OpenRouter only; rejected on `subq`), `--attach FILE ...` (images + PDFs), `--schema FILE`, `--session FILE`, `--out FILE`, `--quiet`.
- **Codex agent (`codex`)**: `--cd DIR`, `--sandbox read-only|workspace-write|danger-full-access`, `--worktree`, `--max-usd N`, `--resume SESSION_ID`, `--ephemeral`, `--schema FILE` (two-stage by default; `--raw-codex-schema` opts out), `--max-tool-tokens N` (default `2500`), `--max-commands N` (soft wrap-up command trigger; instructions default `<=25`), `--no-auto-wrapup`, `--min-commands N`, `--est-calls N`, `--est-growth-tokens N`, `--search` (`--via subq`), `--context PATH ...` (focus hints), `--attach IMAGE ...`, `--estimate`, `--out FILE`, `--quiet`.
- **Codex fan-out (`codex-batch`)**: `<profile> <packets...>` (dir, glob, or files), `--brief TEXT` / `--brief-file FILE`, `--parallel N` (default `3`), `--total-usd N`, `--per-item-usd N`, `--out-dir DIR`, `--resume`, `--schema FILE`, `--coverage-key KEY` (default `names`), `--output-items-key KEY`, `--output-item-id-key KEY`, `--no-coverage-check`, `--max-tool-tokens N`, `--max-commands N`, `--no-auto-wrapup`, `--min-commands N`, `--estimate`, `--quiet`.
- **Snap (`snap`)**: `--type noul|yesno|choice|score`, `--name KEY`, `--choices a,b,c`, `--rubric "L0|L1|L2"`, `--criteria JSON`, `--questions-file FILE` (1–256 questions), `--state TEXT`, `--context PATH ...`, `--estimate`, `--json`.
- **Open Souls (`soul`)**: `--soul-id ID`, `--soul-session FILE`, `--blueprint FILE.py`, `--soul-file MD`, `--process NAME`, `--scene`, `--speaker NAME`, `--trace`, `--no-subprocesses`, `--estimate`, `--json`, `--quiet`.

## References

- `references/codex-mode.md`—Codex CLI agent & `codex-batch` architecture, live `--max-usd` session-log metering, `--resume`, triangular cost model, two-stage `--schema`, output caps, and OpenRouter vs SubQ caveats.
- `references/savant-and-snap-api.md`—live endpoint schemas, OpenRouter vs SubQ API differences, 32K output cap, and empirical probe measurements.
- `references/open-souls-mode.md`—`WorkingMemory`, `create_cognitive_step`, Snap/Savant cognitive steps, Artifex Maximus state machine, and custom `--blueprint` authoring.
- `references/briefing-4m.md`—packing whole repositories/corpora for 4M sparse attention, pre-fetched dossier pipelines, small-packet sizing, and two-stage Snap + Savant workflows.
