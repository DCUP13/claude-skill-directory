---
name: spec
description: >-
  Writes or reviews a change or decision spec that a later session can build from start to finish,
  with explicit tradeoffs, ready gates and closeout criteria. Use for /spec, "spec this", "write a
  spec", review of a spec's open questions, or closing, archiving, and promoting a finished spec,
  including when its work is reported done and nobody said "close it". Runs a prior-art pass
  (shipped solutions, related projects, notes) before writing. Does not authorize implementation
  by itself.
---

# Spec

Three failures this skill prevents: a spec that sits forever with no record of whether its work shipped; a question left for the user that they cannot answer from the file, or that was never theirs to answer; and a build plan a worker cannot finish from the file, because the goal got lost, the parts were not laid out, or nothing says where the build may stop. Use those three as the rubric for cases the steps below do not cover.

Read the project's current state, instructions, existing spec, and relevant artifacts. Follow its naming and storage conventions. Otherwise use the existing outbound/ or specs/ folder, or create specs/. Write one topic per file. A skill you build always gets its own spec in the owning project's spec folder, written before or as it is built, never only a build brief inside a research note or the project state.

## Core rule

- A spec is an end-to-end plan: from what exists today through build, checks, publish and Closeout, with nothing left to decide mid-build.
- Every question it leaves for the user passes the decision test below and is written as a decision block.
- Writing the spec never authorizes building it. Order: plan, stop, then build. "Build" said while a spec is being written or edited means write the build plan. A build runs only on the user's go, given after they have seen the finished spec.
- The go covers the whole spec. A started build runs every step through Closeout and stops only at a halt the spec names.

## Write or review

### 1. Goal block first

`## Goal` opens with the user's ask in their literal words, quoted, with the date and where they said it. With no ask from them, write `Ask: none (model-initiated): <the event that prompted it>`. Below it, `Done means:` states the finished result as something a person can observe. Never paraphrase the quote; anything added to it is labelled `(model reading)`.

- Never cut or narrow an ask the user stated in words. A cut needs their own words cutting it, quoted, or a decision block they answered. A `(model reading)` adds; it never removes.
- A spec that replaces an older one lists every dated user quote in the old one with the step, non-goal or decision where each lands, so none drops out unseen.

### 2. Pick the depth

Unsure means decision spec.

**Change spec:** a mechanical change with no contested reasoning. Keep it concise; padding it is noise.

**Decision spec:** a conclusion reached through investigation. The reasoning is the deliverable, so include in full:
- the investigation chain in order, with the numbers each step produced and the tool that produced them;
- the method that validates each measurement;
- every rejected approach with the data that rejected it;
- the provenance of each design choice: measured, the user's call, or model default;
- a Trigger naming the dated real event and its numbered defects, and the user's literal words at every point they decided something;
- once executed, a "Divergences during execution" section at the top.

### 3. Prior-art pass, before any design

A spec designed from the model's head rebuilds what already exists or repeats a failure someone already published. Run this before writing the design; it is never skipped, and a dry sweep is recorded as "nothing found" with its queries.

- **Reuse first.** If a sweep on this topic already exists (a dated prior-art note, the project state's research block, an interview or outside-view pass this session), cite it with its date and add only what it lacks.
- Name the problem without any approach, and the approach you already have in mind (the thing on trial).
- Search the web on three questions: (a) which maintained library, tool or published skill already does this; (b) what the largest platforms in the domain do (for agent tooling: Claude Code, Codex, Cursor and the big open-source frameworks); (c) how the best practitioners of this kind of work do it. An internal rule change still answers (b); the other two may read "not applicable: internal rule".
- A change spec takes one to three searches. A decision spec has no cap and keeps a long sweep in its own dated file, with the spec holding the verdict and a pointer.
- Open the page behind every fact you cite; a search snippet is never a source. A "nothing exists" verdict needs three or more distinct searches.
- Search the workspace: the state, decisions and specs of the two or three most plausible related projects, with a search that does not skip ignored files.
- Search the notes folders that hold reference material on the topic (one bounded lookup, one to three terms) and read the best hit, or write "no notes hits" / "notes unavailable".
- Write the result in the spec's `## Prior art` section, not chat. A verdict that kills or changes an approach the user already approved goes to them as the first decision, naming the line of the approved brief it contradicts.
- Skip it only when closing a spec or when the spec already has the section. Reviewing a spec that lacks one runs this pass first.

### 4. Build plan, when the spec will be built

Put it right after Status, not at the bottom, because readers anchor on the top and skip the middle. A worker who has never seen the conversation must be able to finish from it without asking anything.

- `Starts from:` lists every file, function and data file the build touches, each marked `exists` (path and line, opened this session, never from memory) or `new`.
- Steps are numbered, each with a `[ ]` box. Each names exact files and anchors, the existing pattern to mirror, configuration keys with defaults and how to disable or revert, the test to write, and the command that proves the step with its expected output. Prefer stable symbols or headings to unexplained line numbers.
- No line that decides nothing: no TBD, "as needed", "handle edge cases", "appropriate", "etc.", "if possible" or "later", and nothing that points at the conversation.
- An unknown gets a probe step plus the rule for each possible result, so the build never stops to ask.
- The steps cover the whole route: build, checks, publish (or the line `Publish: none`), any audit the user asked for, and the Closeout as the last numbered step.
- Work outside the ask goes under Non-goals with its reason; work inside it is never deferred to a trailing "phase 2".
- Acceptance checks are numbered. Each names the Goal clause it proves and has a negative case (an input that must be refused or must fail). Every Goal clause has at least one check, and one check uses the finished thing the way the user will.
- A visible result is checked as a rendered look against a named reference.

### 5. Architecture, laid out before the steps are written

- **Components:** each part, one line on what it is responsible for, `exists` or `new`.
- **Flow:** how the parts connect, in order: what calls or reads what, and what each hands on.
- **Data contracts:** every shape that crosses from one step or package to another, with field names, types and one example record, fixed before any worker starts. One name per thing across the whole spec.
- **File layout:** a tree of the files touched or created.
- A one-file change spec writes one line instead: `Architecture: one file, <path>; no new parts`.

### 6. How the build is run

Every build plan carries this section right after it, with the lines shown in the file shape below.

- **Size the build before splitting it.** A build one worker can finish from the spec is one package, research included. The step count is never a reason to split; an extra research or review package says why it exists.
- `Asked with the go:` lists everything the user can answer or approve before the build starts (installs, accounts, a public publish), so nothing is re-asked mid-build.
- `Halts:` lists every point where the build may stop before Closeout, each with its step number, the condition and the one thing the user is asked; or `Halts: none`.
- **Two or more packages:** give the records, box ticks, divergences and Closeout to a worker (the last package's, or a small one of its own), not the orchestrating session, whose context is large by then. The orchestrator keeps only the re-run of each package's done-check.
- **Three or more packages also add** a table with one row per package (step numbers, model and effort, and the acceptance checks or tests it must pass), which packages run in parallel, and how each is checked: re-run its done-check, never take the worker's report. The orchestrating session reads the spec and the reports and does no package work itself.

**Only four things count as a halt:**
- a step that needs something only the user can supply (a login, a device, a purchase, an account approval) and that could not be asked with the go;
- an outward or irreversible action the go did not name (a public publish, spending, deleting data, sending a message);
- a probe whose result makes two of the user's decisions impossible to keep together;
- the user saying stop.

**Not halts:**
- a finished step, phase or package; a worker's report; an audit coming back;
- a failed check: fix it. A step that stays blocked is tabled in one line, and every step that does not depend on it still runs;
- context size, where the runtime compacts on its own;
- an engineering choice: make it and record it under Divergences.

### 7. Attribution and cost

Attribute choices accurately: user decisions, measurements, and model recommendations are different. A line written as the user's direction carries their literal words; specifics the model added are labelled `(model reading)`; never harden a measured or model default into their sign-off. State risks, affected surfaces, and non-goals (one line of why per non-goal, so it is not re-argued). State cost as what the work touches (files, steps) plus its blast radius, never as a time estimate. Use an actual date and avoid invented shorthand. Too big for one file: split it into linked specs that together cover the whole ask, each naming the next.

## Decisions for the user

**The decision test comes first.** A question is the user's only when its options differ in something they alone own: money, accounts, devices, their data, taste, people, or scope they set. It fails, and the spec settles it itself, when:

- a check this session can run answers it: run it;
- they already answered it: search the changelog, decision records, specs and any decision board for the topic, not only this spec's own terms, and record their words and date;
- the options differ only in engineering: pick one and write it under Design with its evidence and `model decision -- <date>`;
- one option has no real loss: it is the answer, so say that;
- the build is the same under every option and only the user's handling of the result differs (whether or when they read it): drop it.

A question that passes becomes a decision block (template below), with `Theirs because:` naming the owned thing. The same test and shape apply when reviewing a spec's open questions: a bare pick for a bare question is the failure.

- Two or three real options. Do not invent alternatives to make a block look balanced.
- Each option's **Lose** line names what breaks, what the user gives up, or what they keep maintaining, in their terms, not the model's.
- A **Gain** that claims an option fixes a failure names the issue, test or failure record it was checked against, or marks that claim unverified.
- The **Recommendation** names the one piece of evidence behind the pick (file and line, command output, URL, or the user's own words with their date) or says "no evidence beyond judgment", plus the one condition that would flip it. A confident reason with no source reads as a finding when it is a guess.
- An option taken from an outside page keeps that page's own word ("recommended", "optional") and link and says the user did not ask for it.
- An unknown the sweep could not settle becomes a probe step, a decision block (if it passes the test) or an Assumptions item, never a silent guess.

**Assumptions** pass the same test: an engineering default is a model decision under Design, not an assumption. For what remains, in an `## Assumptions` section or a build brief's `Assumptions:` line:

- Each item carries its suggested default.
- In the same turn, the project's state file (or tracker) gets one open item tagged `[decide] [owner]` that names the spec and says how many guesses it asks the user to settle. One line covers all of a spec's items.
- An item the user answers moves out of Assumptions into the decision it settles, with their words and date.

## File shape

Adapt sections to the task; omit empty sections except Goal, Prior art and Closeout.

```
# <Topic>
Status: proposed
  (after the go: building -- go: user, <date>: "<their words>" (whole spec); steps 1-4 done, 5-9 left)
Created: <date>
Owner / attribution: <who made decisions or recommendations>

## Build plan (when the spec will be built)
Starts from: <path:line> exists; <path> new; ...
1. [ ] <step: file, anchor, pattern to mirror, test, proving command and expected output>
...
N. [ ] Closeout (below).
Publish: <step number, or "none">
Acceptance: 1. <check, expected result, negative case> (proves: <Goal clause>) ...

## How the build is run
Runs every step to the end, through Closeout.
Asked with the go: <items, or "nothing">
Halts: <step number: condition; what the user is asked> (or "none")
Every worker brief carries the Goal block character for character and this file's path.
Built by: <one session | one worker, whole spec | the package table>

## Audit history
<one row per audit of this spec or the work it drives: date, auditor, scope, report location,
outcome (findings fixed / rejected with why / left open)>

## Problem
## Goal
User, <date>, <where>: "<the ask, word for word>"   (or: Ask: none (model-initiated): <event>)
Done means: <the finished result, as something a person can observe>
## Non-goals (one line of why per item)
## Prior art (searched <YYYY-MM-DD>: "<query 1>"; "<query 2>"; workspace and notes paths searched)
(reuse case: searched <YYYY-MM-DD>: see <path to the earlier sweep file>)
1. <what exists> -- <link or file:line> -- adopt / adapt / reject: <one line, the good and the bad>
Verdict: adopt / adapt / build new -- <why; building new names what was found and why it does not fit>
## Evidence and rejected approaches
<for investigated decisions>
## Architecture
Components: <part> -- <what it is responsible for> -- exists / new
Flow: <what calls or reads what, in order>
Data contracts: <shape name>: <fields and types>; example: <one record>
File layout: <tree>
## Design
## Decisions for the user (or "none")
### D1. <the question in plain words, one line>
<one or two lines of context a stranger needs>
Theirs because: <what the options differ in that only the user owns>
**Option A -- <what it is>.**
- Gain: <what they get>
- Lose: <what breaks, what they give up, what they keep maintaining>
- Cost: <what it touches to build and to keep correct>
**Option B -- ...**
**Recommendation: <letter>.** Evidence: <one piece, or "no evidence beyond judgment">. Flip to <letter> if <condition>.
## Assumptions (each with a suggested default; one open item in the state file names this spec)
## Closeout
- [ ] Verify the work or decision against the acceptance checks.
- [ ] Release any live artifact through the project's authorized release path.
- [ ] Move this spec to decisions/ or archive/, update Status, and retire the open pointer.
Until the last box is checked, this spec is unfinished.
```

In the same turn, add or refresh a one-line pointer in the project's state or tracker naming the spec path, what it decides or builds, and what gates it (usually the user's go while proposed); a spec with no pointer is invisible to the next session. Run gate A, report the path and status briefly, and stop. A "yes" given before /spec was invoked does not start the build; one given after the user has seen the finished spec does, and is not asked for again.

## Ready gates

Tick each item against the file, not from memory; fix a failed item before going on.

**Gate A -- before the spec is called ready for the user's go** (a spec with no build plan skips A2, A3 and A5 to A7)
- [ ] A1. `## Goal` holds the user's quoted words with a date (or `Ask: none`) and `Done means:`.
- [ ] A2. Every Goal clause is named by an acceptance check with an expected result and a negative case.
- [ ] A3. `Starts from:` marks every touched path `exists` (opened this session) or `new`.
- [ ] A4. `## Architecture` has components, flow, data contracts and file layout, or the one-file line.
- [ ] A5. A search of the build plan for TBD, "as needed", "etc.", "if possible", "later", "unverified" and "open question" finds nothing without a probe step and its rule.
- [ ] A6. The last numbered step is the Closeout; publish is a step or `Publish: none`.
- [ ] A7. `How the build is run` has its lines, and each `Halts:` entry is an allowed kind with a step number.
- [ ] A8. Every decision block has `Theirs because:` and a search for an earlier answer; nothing that fails the test is left as a block or an Assumptions item.
- [ ] A9. Read alone, the file leaves a stranger nothing to ask.
- [ ] A10. Every non-goal, skip and negative check that removes something traces to the user's quoted words cutting it or a decision block they answered, never to a `(model reading)`.

**Gate B -- before a worker is started from the spec**
- [ ] B1. `Status:` records the user's go, in their words with the date, given after the finished spec; it covers the whole spec unless their words name less.
- [ ] B2. The brief holds the Goal block character for character (copied, not retyped) and the spec's path.
- [ ] B3. The brief names its step numbers, data contracts in and out, done-check and halts (or `Halts: none`).
- [ ] B4. Every "out of scope", "do not" or "stop after" in the brief traces to a spec line or to the user's quoted words.
- [ ] B5. Started and queued packages together cover every unticked step.
- [ ] B6. Each cut (non-goals, skips, negative checks) was compared with every dated user quote in the spec and the specs it replaces; a cut of their ask without their words goes back to them as a decision block.

**Gate C -- before any turn ends while a build with a recorded go has an unticked box** (a proposed spec with no go simply stops)
- [ ] C1. A listed halt is reached: the message names its step number and asks the one thing it needs.
- [ ] C2. Or work is still running and the message says which job; or the user said stop.
- [ ] C3. Neither: do not end the turn; do the next unticked step.
- [ ] C4. The message asks for no go that the recorded go already covers.
- [ ] C5. Each `[x]` carries its commit or check output, `Status:` matches the ticks, and a changed step is corrected in the spec with a Divergences line.

## Close or promote

Fire whenever a spec's work is reported done, even when nobody said "close it"; a done spec is never left open.

1. Verify completion against actual artifacts and acceptance checks, and that every build-plan box before the Closeout step is ticked; "done" is not taken on faith. Report unresolved work as open.
2. If a live change still needs release, use its authorized project release path. Do not infer permission for a new external action from "close the spec".
3. Move the completed spec to decisions/ or archive/ using a real file move, never write-new plus delete. Flip Status to `archived`, or `applied` then `archived` when promoted, and tick the Closeout step.
4. Retire the state/tracker pointer in the same turn. Confirm the outcome and new path.

If the runtime cannot move files, write the moved copy with the flipped Status, say plainly that the original is still in place, and leave its removal to a session that can do it. A copied destination with a surviving original is not a completed archive.

## Calibration

Under-use, the worse direction: a change ships with no spec after one was asked for; a finished spec stays in specs/ with its Closeout unchecked; a build stops where no halt is named; a spec with no Prior art section, or one citing only search snippets. Over-use: a change spec padded with investigation prose or a research-sized sweep; options invented to look balanced; a modest build split into many packages; a halt invented so the session can check in.
