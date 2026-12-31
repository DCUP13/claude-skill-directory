---
name: log
description: Records reusable facts, corrections, decisions, and rule violations in the document or ledger that owns them. Use for /log, "log this", "capture this", "write that down", "don't lose this", or "log that lapse". Complements checkpoint, which owns project resume state; does not run on every answer.
---

# Log reusable findings

A fact proved, a claim corrected or a small decision made mid-conversation is not resume state, so nothing else forces it to disk and it dies with the scrollback. This skill is that forcing step.

When the bundled `log_backstop` hook prompts a run after /prove, /prevent, /fanout, /outside or /dumb, treat it as a consideration pass: if nothing durable came out, report "nothing to log" and stop. Never manufacture a finding.

A lapse (a rule or skill step this session broke, a /dumb run, or "log that lapse") skips the numbered steps and goes straight to "Lapse ledgers" below; it is always logged, never judged "nothing to log".

1. Extract the finding from the named passage or previous answer. Capture established facts and sources; do not re-research. If nothing is durable, report "nothing to log".
2. Classify and route:
   - Reference fact or mechanism: the owning living document.
   - Decision: its decision record or existing decisions convention.
   - Event or resume state: checkpoint or the project's changelog procedure. If the event holds a durable kernel that would be lost once the changelog is archived, record that kernel in a reference document too.
   - Skipped required skill step or broken general instruction: "Lapse ledgers" below.
3. Find the owner. The owning project may differ from the active one. A live finding goes in the ongoing working document; a finding that resolves a spec goes where that spec now lives (open or closed). Read the target's structure before placing the entry.
4. Write it. Correct erroneous text in place, or add a dated entry in the target's house style; with no house style, use `YYYY-MM-DD -- <claim> -- <evidence or source> -- <author>`. Author is a user decision only for an explicit user choice, otherwise model finding or recommendation. Update the document's last-updated or version stamp. Give any invented code or shorthand a plain-words gloss in the same sentence.
   - A rule written from a user's correction quotes the user's exact words in the changelog entry or lapse row; the rule line carries a pointer `(-> vN)` or `(-> <path>)` and drops any clause that restricts more than the user's words do.
5. For a cross-project finding, record it at its owner and leave a one-line pointer in the active project. If no owner document exists, stop, propose an appropriate home, and obtain any permission required by the project's conventions. This is the one point where the skill asks before writing.
6. Report one line per finding: what was written and its clickable path, plus any pointer left or new home proposed. Do not recap the finding.

Use the project's designated durable store. Do not create a parallel memory system or convert one-off feedback into a standing rule. Never write resume state or a changelog entry; hand resume state to checkpoint.

## Lapse ledgers: append the problem, nothing else

A lapse is logged with one script call and nothing more. Do not read the ledger, its Markdown twin, or the project state; do not judge the lapse, propose a fix, look for earlier rows, or group it into a family. Those calls belong to a later review (below); logging stays cheap so it always happens.

Route a lapse by the HOME of the ignored rule, not the active session's project: a skipped skill step goes to the skill-lapse ledger of the project that owns that skill (one ledger per project, with a Skill column); a broken general conduct rule goes to the rule-lapse ledger of the project that owns the shared instructions. Name your ledger paths in the workspace `CLAUDE.md` so picking one needs no lookup.

Use JSON Lines records with a Markdown twin for scope and Fix candidates. For a new ledger, copy [ledger-template.md](ledger-template.md) and create an empty JSONL beside it.

Resolve `<skill-dir>` to the directory containing this loaded SKILL.md, including plugin installations. The bundled `log_lapse.ps1` requires PowerShell. Append through it only; never read, edit or rebuild existing JSONL rows by hand.

General rule invocation, as one PowerShell command:

```powershell
& "<skill-dir>/log_lapse.ps1" -LogFile "<ledger>.jsonl" -Rule "<broken rule>" -Session "<context>" -Consequence "<what went wrong, plainly>" -HowCaught "<how found>"
```

Replace `-Rule` with `-Skill "<skill>" -Step "<skipped step>"` for a skill lapse. Say in `-HowCaught` whether the model caught it or the user did. Describe the problem only, in the user's words where they gave them.

In Claude Code the script reads model and effort from the session transcript; do not pass your own model identity. Other runtimes pass `-Model` and `-Effort` as caller-reported values. For a lapse in another session (a recovered session, a subagent, another runtime), use `-ForeignSession -Model "<actual model>"` and available effort evidence so this session is not misattributed.

Record the lapse even if the mistake is already fixed. Then stop: report the one line the script printed.

If PowerShell or the ledger is unavailable, report the blocker and preserve a proposed record in an accessible owning document where authorized. Do not claim a ledger append succeeded.

## Reviewing a ledger (only when the user asks, in its own session)

1. Read the ledger and group the rows by the rule family they broke. The same mistake usually appears in different words, so group by meaning, not wording.
2. For each family with two or more rows, update its Fix candidates entry in the Markdown twin, listing every `n`.
3. Write or widen one open-item line per family in the owning project's state file, naming the rule and a one-line design.
4. A repeat earns a stronger version of the general rule or one hook for the family, never a rule shaped to a single case. Build it only when the user approves it.

Someone who wants repeats caught at filing time can opt in per call: `-CheckRepeat` stops with exit 3 and appends nothing when an earlier row's wording is close, and `-RepeatOf <n>` files the row as a repeat. Neither is part of a normal /log run.
