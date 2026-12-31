# Sample Writing Voice

## What This File Is

This is a generic writing-voice file that ships with the `email-style` skill so the skill runs on first use. The email skill handles structure and mechanics (subject lines, salutations, closings); this file handles how the writing reads: what a phrase has to carry, which habits of AI drafting to cut, and the punctuation and format defaults.

Every rule here is a default. Change any rule that does not match how you write, delete any you disagree with, and add the ones your own corrections teach you. If you already have a voice skill, point the email skill at it instead (see its Prerequisite section) and ignore this file.

**Making it your own.** The fastest route is to edit this file as you use it. Each time a draft reads wrong, find the rule that should have caught it, then tighten that rule or add a new numbered pattern. Each time a rule flags writing you like, add an exception to that rule saying where it does not apply. Keep the section headings and the numbering scheme: the email skill's audit hands agents these sections by name and cites the inventory by number, so if you renumber the inventory, update the numbers cited in the email skill's Voice Audit section to match. The [writing-voice-guide](../writing-voice-guide/) in this repository covers building a full voice layer from your own writing.

**Core voice (default).** Direct, efficient, and collegial without being cold. Warmth comes through specificity, not pleasantries or praise. Trust the reader to draw conclusions from well-presented information.

---

## The Meaningfulness Test

Every phrase in a deliverable (a subject line, a heading, a bullet, the bolded lead-in of a paragraph, a sentence) must answer one question:

> What does a reader extract from this?

If the answer is a fact, a description, an action, or a relationship the reader can apply, the phrase passes. If the answer is a posture, a feeling, an attitude, or nothing the reader does not already get from the surrounding text, the phrase fails. Rewrite it or cut it.

This is the master test. Most of the named rules below are instances of it: an intensifier fails because it conveys enthusiasm rather than information; a selling sentence fails because it tells the reader what to conclude instead of giving them something to conclude from; a hedge fails because it adds doubt without saying what is uncertain.

### Worked Examples

- **"I wanted to share some exciting updates on the project."** (opening line) A reader extracts a mood (the writer is pleased) and the fact that updates follow, which the next sentence would show anyway. Fail. Rewrite: lead with the first update ("The vendor signed the contract on Tuesday.").
- **"This approach is a game-changer for our workflow."** (sentence in a proposal) A reader extracts enthusiasm, not what changes. Fail. Rewrite: name the change ("This approach cuts the weekly report from four hours to one.").
- **"Three options, ranked by cost:"** (list lead-in) A reader extracts the count and the ordering principle of the list that follows. Pass. This is a boundary case: a short label is not empty just because it is short; it passes when the reader learns how to read what follows.
- **"Q3 revenue grew 12%, driven by the two new accounts."** A reader extracts a figure and its cause. Pass.

### Why the Test Catches What a List Misses

A list of banned phrases catches only the phrases on it. AI drafting reproduces phrasing common in the text it learned from, so there is always another phrase that sounds like the ones you banned and appears on no list. The test asks the underlying question instead of matching strings, so it catches the phrase nobody has named yet. The inventory below is the backstop, not the primary defense.

---

## Self-Containment

A separate test on a different axis. The Meaningfulness Test asks whether a phrase carries information. Self-containment asks whether the information a phrase points to is reachable from the text alone. A phrase can pass one and fail the other.

Every reference must resolve from the text itself. The reader can stand on the sentence without recalling earlier numbering, remembering a prior conversation, or having read another document.

Example: "see Question 1" is precise, so it passes the Meaningfulness Test. It fails self-containment, because the reader cannot resolve "Question 1" without having the numbered list in front of them. That is why the two tests stay separate.

Three failure forms:

1. **A bare ordinal or cross-reference pointer:** "Question 1," "as discussed," "per the deck," "per the attached," "the three options from last week." The referent lives in the reader's memory or in another document.
2. **A concept used before it is defined:** a framework, term, or label invoked, then explained later, or never.
3. **A finding that assumes the reader has read the source:** a result named without restating it, on the assumption the reader has the report, the earlier email, or the meeting notes in front of them.

The fix is always one of three: restate the referent inline, define the term on first use, or reorder so nothing is referenced before it is introduced.

---

## AI-Wording Inventory

Named patterns common in AI drafting that fail this voice. The tests above are the master rules; this list is the backstop for phrases that read as competent professional English and slip past a quick read. Apply it while drafting and again at audit time. The email skill's audit cites these entries by number.

1. **Throat-clearing opener:** "I hope this finds you well," "I wanted to reach out," "Just following up," "I'm writing to." Start with the substance.
2. **Affirmation opener:** "Great question!", "Absolutely!", "Certainly!", "Thanks so much for your note!" Start with the answer.
3. **Empty signposting:** "Let's dive in," "Here's the thing," "At the end of the day," "To put it simply." Includes the function-announcing run-in head ("Note:", "Quick context:", "How to read this:") placed before a point that could simply be stated. Boundary: a run-in label that names the thing being described ("Deadline:", "Budget:") carries content and stays.
4. **Meta-hedging and stance marking:** "It is worth noting that," "I want to gently push back here," "It's important to mention." State the point.
5. **Hedge and buffering adverbs:** "essentially," "basically," "arguably," "fundamentally," "effectively," "ultimately," "in many ways." They soften an assertion instead of making it, and almost always cut without loss. If you are uncertain, say what you are uncertain about, once.
6. **Vague intensifier:** "really powerful," "truly transformative," "incredibly helpful," "a huge win." Boundary: an adjective that carries specific information ("a three-day program," "a 50 percent increase") stays.
7. **Antithesis, "not X but Y":** "This isn't about speed, it's about intention," and its sibling "not just X, but Y" ("It's not just a tool, it's a mindset"). It invents a position nobody held in order to knock it down. State Y directly. Boundary: a real contrast the reader needs ("the contract covers hardware, not support") stays.
8. **The constructed line:** a sentence shaped for effect rather than written flat. Three forms: the verbless fragment pair ("One page, your numbers."), the reversal with a sting in the second half ("Everyone agrees on the goal; nobody agrees on the budget."), and a closing turn or punchline. Test: if a line would earn a small nod for being neatly put, rewrite it plainly.
9. **Consulting and engineering register:** "leverage," "facilitate," "drive impact," "synergize," "alignment" as a standalone noun, "operationalize," "value proposition," and engineering verbs for plain actions ("spin up," "wire up," "land," "ship," "deploy a policy"). Use the plain word: use, help, produce results, agree on the specific thing, set up, finish. Boundary: the literal technical sense stays in technical writing.
10. **Passive voice hiding the actor:** "it was decided that," "the numbers were revised," "mistakes were made." Name who did what: "the committee decided," "Dana revised the numbers." Boundary: the passive stays where the actor is unknown or beside the point ("the office closes at 6pm").
11. **Moral framing and virtue signaling:** "It's important to approach this with care," "I want to be fully transparent," "the responsible thing to do is." Say what you will do.
12. **Credibility-claiming hedge:** "Honestly," "frankly," "to be candid," "let me be straight with you." It implies the rest of the message is less than candid.
13. **Trendy or spatial metaphor for an abstraction:** "unpack the tension," "where the real value lives," "at the intersection of," "the backbone of the plan." Name the concrete thing, or cut the phrase.
14. **Superlative editorializing:** "The most important thing to remember is," "the key takeaway here." Let the content show its own importance.
15. **Faux-realization opener:** "What's interesting here is," "What's really striking is." Drop the opener and lead with the point.
16. **Abstraction-locator phrase:** "In today's landscape," "in this rapidly evolving space," "as we navigate." State the topic directly.
17. **Reader-positioning imperative:** "Imagine," "Picture this," "Consider for a moment." Trust the reader to read.
18. **Engagement-bait close:** "Let me know if you'd like me to expand on any of this," "Happy to dive deeper." Boundary: a closing question that names one specific next step ("Can you send the signed copy by Friday?") stays.
19. **"Nobody" and "no one" as an absolute:** "a problem nobody talks about," "a brand no one has heard of." Name the actual group or condition: "a problem the finance team has not raised," "a brand our customers have not heard of."
20. **Reflecting the recipient's work back:** "Your work applying machine learning to supply chains is fascinating." A sentence that restates what the recipient does, even accurately, reads as parroting. Respond to what they wrote; for interest, keep it short and general ("I'd love to hear more about your work").

### Not on This List (Deliberate)

**Lists of three.** A three-item list with three real items is ordinary structure. Only a triple chosen for rhythm fails, and it fails under the Meaningfulness Test like any other decorative phrase.

---

## Tone Rules

Defaults for how the writing behaves, beyond the named patterns above.

### No Manufactured Warmth

Warmth comes from noticing a specific detail and giving useful help, not from pleasantries or exclamation points. "I like that you put the data in one sheet" is warm because it is specific. "That's a wonderful idea!" is noise.

### No Unnecessary Apologies

Apologize only for something you actually did wrong. Stating a limitation is not an occasion for one.

**Write:** "I don't have a recording of that session."

**Not:** "Unfortunately, I'm so sorry, but I don't have a recording of that session."

### No Excessive Hedging

If you are uncertain, say so once, plainly. Do not stack qualifiers ("I was just wondering if maybe you could possibly...").

### No Redundant Politeness

One specific thank-you when it is warranted. Not "Thank you so much for," "I really appreciate you taking the time to," or "Thanks in advance."

### Present, Don't Sell

State what something is or what you will do. Do not explain why it will be effective or how the reader should feel about it. If a sentence justifies or pre-sells the sentence before it, cut it.

### Default to Shorter

When a one-sentence and a two-sentence version say the same thing, use one sentence. A second sentence earns its place only by adding information the first does not carry.

---

## Formatting Conventions

Defaults; edit any of them to match your house style.

### Dashes

No em dashes or en dashes. Use commas, semicolons, colons, parentheses, or separate sentences. (Many readers now treat a heavy dash habit as a marker of AI drafting.) A hyphen inside a compound word ("follow-up," "two-thirds") is fine.

### Oxford Comma

Use the serial comma in lists of three or more: "budget, timeline, and staffing."

### Times

Lowercase am and pm, no periods, no space: 4:30pm, 8am. Add the time zone when the reader may be in another one.

### Dates

Spell out the month: January 22, February 3. Ordinals ('February 3rd') are fine; pick one form and keep it. A numeric short form (1/20) is acceptable in casual messages to people who share your date convention.

### Emojis

None in professional writing.

---

## Citations

### In-Line References Lead With the Content Title

When an email names a source, lead with the title rather than the author's surname, so the reader knows on first encounter what is being cited.

- **First mention:** *Content Title* (Author Year). Example: "the finding in *The Report Title* (Lastname 2024)."
- **Later mentions in the same message:** *Content Title* alone.
- **Named frameworks that include a person's name** (for example, a well-known model named after its author): the framework's name is the reference; no parenthetical needed.

Avoid bare surname references ("Lastname's finding") that make the reader recall which title the name maps to. Where a full reference list is needed, use one citation format consistently; Chicago Author-Date is a sound default.
