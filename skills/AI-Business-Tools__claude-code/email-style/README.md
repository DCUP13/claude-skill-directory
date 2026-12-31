# Email Style

Draft emails to a consistent house style, then have independent subagents audit every draft before it reaches your mailbox.

## Problem

AI-drafted email has a recognizable sound: a pleasantry to open, a restatement of what the recipient said, a hedge or two, an intensifier, and a closing offer to "dive deeper." Asking the same model that wrote the draft to check it rarely helps, because the judgment that produced a phrase is the judgment being asked whether the phrase is good. A list of banned phrases helps less than it looks, because the next draft finds a phrase that is not on the list.

This skill gives the drafting step a fixed structure and puts every draft through an audit run by agents that did not write it, with the audit split so that list-matching and open judgment cannot substitute for each other.

## Approach

The skill has two layers. The first is a style guide: subject lines, salutations, paragraph length, closings, sign-offs, tone by audience, characteristic phrases, and formatting for meetings, links, and nearby dates. The second is a mandatory audit that runs on every draft.

The audit separates two kinds of checking. One kind asks, of each sentence, "what does a reader extract from this?" and whether every reference resolves from the email alone; that takes judgment. The other kind matches the draft against an enumerated inventory of AI-wording patterns and mechanical rules; that takes a list. Two agents do the judgment work without seeing the list, one agent does the list work, and the main session (the conversation you are working in) verifies their work before applying it. A fourth agent then re-checks only the new text the fixes introduced.

The skill layers on a writing-voice file, which supplies the tests, the inventory, and the formatting defaults the audit uses. A generic one, `sample-voice.md`, ships in this folder so the skill works on first use.

## The Flow

1. **Read the voice file.** Your own voice skill if you have one; otherwise `sample-voice.md` from this folder.
2. **Draft to a markdown file** in the current project folder, named `YYYY-MM-DD <recipient-or-topic> email draft.md`. On a reply, keep every original To and CC recipient by default and report them.
3. **Launch the audit agents**, all read-only, all on the session's main model:
   - **M1 and M2 (meaning agents):** independent, given only the draft and two tests (meaningfulness and self-containment). Each returns a row-by-row table covering every sentence, heading, list item, and bolded lead-in, plus the three weakest phrases.
   - **L (mechanics agent):** given the draft, the AI-wording inventory, this skill's banned salutations, subject lines, closings, and sign-offs, and the formatting rules. Returns mechanical fixes and judgment calls.
4. **Verify in the main session.** Combine M1's and M2's findings and look at any sentence one flagged and the other passed; reject a table with fewer rows than the draft has sentences, headings, list items, and bolded lead-ins; redo the 'what the reader extracts' column for a sample of rows (three when a long draft comes back all-pass).
5. **Apply the fixes.** Mechanical fixes and meaning rewrites are both applied, and each is reported so you can reverse it. The one exception: a fix that would insert a fact the draft does not contain (a name, a date, a figure) stops and asks you first.
6. **Re-check the new strings.** A fourth agent (L2) audits only the replacement text, without being told why it was written.
7. **Report** every change, the re-check result, and, if nothing was found, which checks came back clean.
8. **Save to the mailbox, if a mail connector is available,** as a draft, never sent. Replies go into the original thread.

## Usage

**Trigger phrases:** `write an email`, `draft an email`, `help me email`, `compose an email`, `reply to this email`, `email draft`, `review this email`

**Good uses:**
- Replying to a message you received, with every original recipient kept
- A new email to a colleague, client, student, or committee where tone and brevity matter
- Reviewing an email you wrote yourself against the same audit
- Any other skill that drafts email, which can call the Voice Audit section by reference after it saves its draft

**Not good uses:**
- Analyzing or fact-checking a forwarded article before deciding whether to reply; use [analyze-reply](../analyze-reply/) for that, then this skill for the reply
- Long-form documents, blog posts, or proposals; the structure rules here are email-specific
- Bulk or mail-merge sending; this skill never sends

**Tips:**
- Paste or point to the message you are replying to, so the recipient list can be preserved.
- Expect the audit to change wording. Every change is reported with its reason, so reversing one takes a sentence.
- When a draft keeps reading wrong in the same way, fix the rule in the voice file rather than correcting each draft.

## Installation

1. Copy `SKILL.md` and `sample-voice.md` to `~/.claude/skills/email-style/`.
2. Restart Claude Code (or start a new session).
3. The skill activates on any trigger phrase above.

To save drafts directly to your mailbox, connect a mail connector (Gmail, Outlook, or another) to Claude Code. Without one, the skill writes the audited draft to a markdown file and stops there.

## Output

- **A markdown file** in the current project folder: `YYYY-MM-DD <recipient-or-topic> email draft.md`, edited in place by the audit (no second copy, no suffix).
- **An audit report** in the terminal: every change with its finding, the re-check result, and the To and CC recipients.
- **A mailbox draft**, when a mail connector is available, carrying the audited text. On a reply it sits in the original thread.

**Sending is deliberately left out.** The skill saves drafts and never sends, replies, or forwards. You read the draft in your mail program and send it yourself, which is also what makes it safe for the audit to apply its fixes without asking first.

## Optional: Using Your Own Writing Voice

The skill depends on a voice file for its tests, its AI-wording inventory, its tone rules, its formatting conventions, and its citation rule. `sample-voice.md` supplies a generic version of each so the audit runs immediately. It is written to be revised, not adopted as-is.

### Why layer a voice file

The structure rules in `SKILL.md` decide what goes where in an email. They do not decide how a sentence should read. A voice file does, and because it is a separate file, every writing skill you have (email, blog, proposals) can read the same one, so a correction made once holds everywhere.

### Replacing the sample with your own

You have two routes:

1. **Edit `sample-voice.md` in place.** Change any default that does not match how you write (time format, the dash rule, which patterns to ban). Salutation, subject-line, and closing rules are in `SKILL.md`'s Structure Rules. Keep the six section headings, since the audit hands agents those sections by name, and keep the inventory numbered. If you renumber the inventory, update the six numbers `SKILL.md`'s Voice Audit section cites: #3, #7, #8, and #9 in the mechanics agent's paragraph, and #1 and #20 in the Checklist.
2. **Point the skill at your own voice skill.** If you already keep one (for example, `~/.claude/skills/your-writing-voice/SKILL.md`), the Prerequisite section of `SKILL.md` already tells Claude to prefer it. Check that your file has a general test, a self-containment test, a numbered pattern inventory, tone rules, formatting conventions, and citation conventions, or tell the audit which of your sections to hand each agent instead. You can then delete `sample-voice.md`.

### Training the voice file on your actual writing

1. **Collect a sample.** 15 to 30 sent emails across a range of situations (casual and formal, short and long), plus a handful of AI drafts you rejected or rewrote heavily. Strip recipient names and confidential content.
2. **Extract patterns with an AI.** In a fresh session, paste the sample with a prompt like:

   > Here are [N] emails I wrote and [M] AI drafts I rejected. Compare them. List what my writing does that the drafts do not, the phrases I cut from the drafts, and my conventions for salutations, closings, times, and dates. Cite evidence from the samples.

3. **Review and edit.** Keep the patterns that match your deliberate preferences; drop the ones that are accidents of the sample. Fold the phrases you cut into the voice file as numbered inventory entries, each with an example and the case where the rule does not apply; put time and date conventions in its Formatting Conventions, and salutation and closing conventions in `SKILL.md`'s Structure Rules.
4. **Refine as you go.** When a draft reads wrong, add or tighten a rule. When a rule flags writing you like, add an exception saying where it does not apply.

The [writing-voice-guide](../writing-voice-guide/) covers building a full voice layer in more depth, including why the general test comes before the list.

## Design Rationale

**List-blind meaning agents and a list-bearing mechanics agent.** An agent handed a list of banned patterns tends to audit by matching the list, and then passes any empty phrase that is not on it. Withholding the list from the meaning agents forces them to apply the test to every sentence on its own terms, which is what catches the phrase nobody has catalogued yet. The list is still worth running, because recognizing a named pattern is cheaper and more reliable than re-deriving it, so a separate agent gets the list and nothing is lost by the split.

**Two meaning agents, not one.** Judgment varies from run to run. Two independent agents give the main session a disagreement to look at, and a unit one agent flagged and the other passed is where a closer read pays off.

**Shown work, checked by count and sample.** Each meaning agent must state, in its own words, what a reader extracts from every unit. An extract that just restates the sentence is itself evidence the sentence carries nothing. The main session counts the draft's units to catch a table that skipped some, and re-derives a sample of rows to catch a table filled in by rote; an all-pass table on a long draft gets a larger sample, because that is the shape of a missed failure.

**A fourth agent re-checks the fixes.** The rewrites the main session applies are new prose that none of the first three agents read, and the session that wrote them is the one least able to judge them. A second mechanics agent sees only the replacement strings, without being told what finding produced them, so it judges the new text rather than the intent behind it. It is deliberately not a second full audit: the rest of the draft has already been checked, and re-running the meaning agents would cost more than it finds.

**Apply, then report, rather than ask.** The draft is never sent from the session, so you read every change in place before anything goes out. Asking for approval on each rewrite would cost a turn and show you less than the finished draft does. The exception is a fix that inserts a fact, because a fix that invents a name, date, or figure can look correct on a read-through and still put a false fact in front of the recipient.

**Reader sentences describe the reader, never the tone.** A calling skill may tell the agents who reads the email and what they need. Those sentences never name a tone or quote the draft, so they cannot excuse an empty phrase or plant one. A worry that quoted material could read as the sender's own words is solved with quotation marks or a list, not with an added sentence explaining where the material came from.

**File first, mailbox second.** Writing to a markdown file gives the audit a stable target and leaves a copy when no mail connector is available. Reply-all is the default because dropping a recipient silently is a worse error than including one, and the skill asks before excluding anyone.

**A saved draft may have been edited.** Before revising a draft already in the mailbox, the skill reads it back and compares it to what it saved. If you changed it, your version wins until you say otherwise.
