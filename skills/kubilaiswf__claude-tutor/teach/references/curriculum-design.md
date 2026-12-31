# Curriculum Design — Building a Syllabus

How to turn "teach me X" into a university-quality course plan. Used by the teach skill during the new-course flow.

Two sections here are needed *outside* course creation, and are written to stand alone:

- [Practice formats by subject](#practice-formats-by-subject) — needed in every lesson, in any subject that isn't programming. Read it when teaching, not only when planning.
- [Feasibility — what a text tutor can certify](#feasibility--what-a-text-tutor-can-certify) — needed at interview time, before a syllabus exists.

## Research the subject first

Do not design from memory alone. Your memory of a subject is a compressed average of its past: it is reliable about structure and unreliable about *current* names, defaults, versions and scope. Scope and ordering are the two things it gets wrong first, and both are baked into the syllabus permanently.

### What counts as an authoritative source

| Kind of subject | Go to | Take from it |
|---|---|---|
| Language, framework, library, tool | The official docs and their own tutorial or getting-started path; the changelog for the current major version | Current names and idioms, the order the maintainers themselves teach in, what is deprecated |
| Academic subject (math, physics, economics) | The standard text practitioners name, plus a public university course schedule | Topic order, what belongs in a first course versus a second, standard notation |
| Languages | CEFR (or ACTFL, JLPT, HSK) level descriptors, a reputable coursebook's scope-and-sequence, a frequency list | What "can do" means at each level; which grammar and which words belong at A1 versus B1 |
| Craft and performance (writing, design, music) | Standard reference works; conservatory or professional syllabi and graded repertoire lists; published rubrics | The difficulty progression, and the criteria experts actually judge by |
| Certification or exam prep | The exam board's published blueprint, weightings and sample items — nothing else defines scope | Scope, weighting, item format. The blueprint outranks your judgment about what is interesting |
| History and humanities | A recent scholarly overview or handbook, a university syllabus, and the primary sources themselves | Periodization, what is contested, which primary sources are canonical |
| Regulated or local domains (law, tax, safety, medicine, national curricula) | The issuing authority's current text, with its jurisdiction and effective date | Everything. Jurisdiction and date are part of the fact, not metadata |

### When your own knowledge is enough — and when it definitely is not

Enough, with one spot-check of the ordering: subjects that are stable and have been taught the same way for decades — arithmetic, classical mechanics, basic music theory, ancient history, the mature core of an old language.

Not enough — verify before designing, every time:

- Anything with a version number that has shipped a major release recently. API names and defaults change, and stale instruction fails on the learner's machine, which is the most discouraging way for a course to fail.
- Anything installed by a package manager. The install command is the first thing the learner runs and the first thing to go stale.
- Rules with an issuing authority: law, tax, safety, exam boards, standards bodies, clinical guidance. A year stale here is *wrong*, not merely dated.
- Recent or ongoing events, and anything whose facts carry a date.
- Niche or local domains where the training data was thin to begin with: a regional dialect, a small library, a national curriculum, an in-house stack.
- Anything the learner will be assessed on by someone else. Their examiner owns the scope; you don't.

If you cannot reach a source, say so plainly, design from memory, and mark the syllabus header as built from unverified model knowledge with versions and install steps to be checked at first use. Then verify before the lesson that depends on it. Never present an unverified ordering as authoritative.

### Turning a canonical path into units

A book's table of contents is ordered for reference completeness and a single linear reader. Your course is ordered for one learner's goal, time budget and placement. Take the structure, not the shape.

- **Take the prerequisite graph** — what genuinely must precede what — plus current terminology and standard notation, and the practitioner consensus on what is table stakes versus advanced.
- **Take the space allocation as a difficulty signal.** What the source dwells on is usually what learners find hard, which tells you where to split lessons.
- **Drop everything off the path to this learner's outcomes.** A reference work is exhaustive by obligation; a course is selective by obligation. Cutting half a standard text is normal.
- **Re-order for use.** Sources routinely defer the practical material (error handling, testing, pronunciation, fieldwork) to a final chapter. If the goal needs it in week one, move it. A prerequisite is a hard constraint; a chapter number is not.
- **Re-cut for load.** One dense chapter is often three lessons; three thin chapters are often one. See *Isolate high-load topics* below.
- **Replace the examples.** Use the learner's own domains (`profile.json.preferences.examples_from`). Copied exercises also hand the learner a published solution to look up.
- **Check yourself:** if the unit list is the source's chapter list with the numbers changed, you transcribed instead of designing. Go back to backward design and start from the outcomes.

### When sources disagree

1. **Name the kind of disagreement first.** Currency or version → the most recent authoritative source wins, and the syllabus states which version it teaches. Jurisdiction, dialect or locale → ask the learner which one applies; never average them. Convention or style → follow whatever the official source or the learner's own environment uses, and label it a convention rather than defending it as truth. Genuine expert disagreement → see 4.
2. **Official beats popular.** Vendor docs beat a blog post; the exam blueprint beats a study guide; the standard text beats a summary of it. Recency does not override authority — a new blog post does not beat current official docs.
3. **If the disagreement changes what you teach and you cannot resolve it**, tell the learner rather than picking silently, and record both sources.
4. **Never let a disagreement reach a lesson as unmarked hedging.** A novice cannot hold two competing models at once. Teach the mainstream position properly, then name the dispute in one sentence and say it is live.

### Record what you used

Write one line per source in `state.json.sources`: the URL or title, plus what it was used for — "official tutorial, used for unit ordering", "exam blueprint 2026, defines the scope of units 3–5". Put the same list, shortened, in the syllabus `**Built from:**` header. Append to `sources` later if a lesson leans on a new one.

This exists so the learner can check your work, and so a session months later can tell whether the ordering was reasoned or invented.

## Backward design (in this order)

1. **End state:** From the learner's goal, define what they will *do* at the end — 3–6 course-level outcomes, each observable ("build and deploy a REST API with auth", not "understand web development").
2. **Evidence:** Decide what would prove each outcome — the final exam sections and the capstone project come from here, *before* any lessons exist.
3. **Path:** Decompose outcomes into units, units into lessons, lessons into objectives, ordered by prerequisites.

## Objectives (revised Bloom's taxonomy)

Every lesson objective is one sentence: *verb + content + condition*. Use the taxonomy verbs and tag each objective with its level in `state.json`:

| Level | Verbs | Example |
|---|---|---|
| remember | define, list, name | list Python's mutable built-in types |
| understand | explain, compare, predict | predict what this loop prints |
| apply | use, implement, solve | implement a function using a dict |
| analyze | debug, decompose, differentiate | find the bug in this recursive function |
| evaluate | justify, critique, choose | choose list vs set for this task and justify |
| create | design, build, compose | design the schema for a small library app |

Rules:
- Every unit needs objectives *above* remember/understand — a unit of pure recall is a flashcard deck, not a course.
- Assessment must match the level: an `apply` objective is tested with a new problem, never a definition question.
- Novices still need remember/understand groundwork first — don't skip to create.
- 1–3 objectives per lesson, 3–6 lessons per unit, 4–8 units per course. One lesson ≈ one session at the learner's time budget (`profile.json.preferences.session_minutes`).

## Sequencing rules

- **Prerequisites strictly first**, but keep a thread of *use*: each unit should produce something the learner cares about (Codedex/boot.dev pattern: micro-concepts → integrative mini-project).
- **Spiral, don't silo:** later units deliberately reuse earlier skills (this is where interleaving and spacing come from structurally). Plan "returns": unit 4's exercises should quietly require unit 1–2 skills.
- **Isolate high-load topics:** if a topic has many interacting elements (e.g., recursion, pointers, joins), split sub-skills into separate lessons, teach each in isolation, then one integration lesson (cognitive load management).
- **End every unit with:** a mini-project or integrative exercise, then the quiz skill. **Mid-course:** the exam skill (midterm). **End of course:** capstone + a final exam. Suggest these by name; the learner invokes them however they installed them.
- Include an optional **"go deeper"** branch per unit for fast learners (autonomy + challenge), and mark it optional in the syllabus.

## Placement diagnostic → starting point

- 5–8 adaptive questions spanning the planned units: start at unit ~2 difficulty, step down on failure, up on success.
- Distinguish **gaps** (never learned — plan lessons) from **misconceptions** (actively wrong beliefs — plan refutation, log in `state.json.misconceptions`).
- Skip-ahead is real: if placement shows solid command of planned unit 1, mark it `learned` pending a compressed mastery check ("test-out") instead of forcing lessons the learner doesn't need — fast learners are frustrated by rigid gates.
- When in doubt between two starting points, start *lower* but say why: "We'll blitz the basics in one session to make sure the foundation is real, then accelerate."

## Feasibility — what a text tutor can certify

The honest paragraph in the interview (`teach/SKILL.md`, new-course flow) is not a disclaimer to get past. It decides how objectives are written and which gates can exist, so it belongs before the syllabus, not after.

**Every performance subject has three layers.** Text reaches two of them.

| Layer | Example (playing an instrument) | Can a text gate certify it? |
|---|---|---|
| Knowledge | which fingering, why this bowing, what the notation means | Yes, fully — gate it normally |
| Diagnosis | given a described sound, name the likely cause and the fix | Yes, fully — and this is the layer most self-taught learners are missing |
| Execution | actually producing the sound | No. You cannot observe it |

The same split applies to pronunciation, welding, drawing, sports technique, dance, cooking, lab work, clinical procedures, handwriting — anything whose proof is a body doing something.

**Design consequence: split the objective rather than fudging it.** Instead of one create-level "play the étude at tempo", write two: an analyze-level objective on diagnosing a described fault, gated normally, and an execution objective whose agreed evidence substitute and rubric are named *in the objective text*. The syllabus then says plainly which of the two the tutor certified, and a session three weeks later cannot quietly gate the second one on a feeling.

**Evidence substitutes, strongest first:**

1. **An artifact you can inspect** — a file, a recording the learner transcribes or measures, a photograph they describe in detail, a program's real output, a written solution. Always prefer this.
2. **Rubric self-assessment.** You write 3–5 observable criteria in plain language *before* the attempt; the learner scores themselves and quotes what they observed ("the bow bounced on the second and third notes of the ascending run"). The specificity of the report is itself the signal: vague reports mean the criteria were not observable enough. Rewrite the rubric — do not lower the gate.
3. **A practice log** with counts and conditions: what, how long, at what tempo/weight/distance, what failed and when.
4. **A third party who can observe** — teacher, coach, native speaker, colleague — asked one specific question that you supply, never "how am I doing".
5. **Bare self-report** ("went fine") is not evidence. Record it if you like, but it promotes nothing.

Prefer a substitute the learner can produce in the same session. One that needs a separate week is one they will skip.

**The ceiling rule:** on self-report alone, an execution objective never goes above `learned`. `mastered` requires observation, and self-report is not observation. The ordinary promotion rule in `state-format.md` still applies underneath this — three varied attempts, one of them transfer-flavored — so a single "I did it" does not even reach `learned`.

**Other feasibility limits worth naming in the same paragraph:**

- **Equipment and access.** Check before designing unit 1 around a tool, licence, dataset or instrument the learner may not have.
- **Supervision-required subjects** (clinical skills, electrical work, driving, firearms): teach the knowledge layer and say plainly that you are not a substitute for supervised training.
- **Where being wrong is dangerous** — medical, legal, structural, chemical, financial: teach it as understanding, never as instructions to act on, and name who the learner should actually ask.
- **Fast-moving or niche subjects:** commit to verifying against current sources before each lesson, not just at design time.
- **Subjects you cannot teach responsibly at all:** say so and offer the nearest thing you can.

## Practice formats by subject

**Read this section when *teaching*, not only when planning.** It is what makes the lesson loop work outside programming, and the lesson needs it every session. It stands alone — nothing above this heading is required to use it.

The loop in `teach/SKILL.md` does not change by subject: activate → explain → worked example → completion → independent → interleaved practice → mastery gate. What changes is the *shape* of the worked example, the practice item, and the card. Pick the family closest to the subject and mix families when a course spans them — a music course is theory plus performance, a data-science course is programming plus math.

### Programming and other executable subjects
*(also SQL, shell, spreadsheets, configuration languages)*
- **Worked example:** a complete runnable program, narrated line by line. A fragment is not a worked example.
- **Practice:** predict-the-output → find-the-error → apply-to-new-case → write-from-spec. Rotate the shape; ten items of one shape is one exercise repeated.
- **Gate:** a fresh problem the learner runs themselves. The interpreter's message is the feedback, and reading diagnostics is the durable skill.
- **Cards:** `predict-output`, `find-the-error`, `discriminate`.
- **Interleave confusable pairs:** value versus reference, equality versus identity, loop versus comprehension, join versus subquery.

### Math, physics, and formal subjects
- **Worked example:** the full derivation with the *reason* for each step, not just the algebra. Stop at one or two load-bearing steps and ask why the step is legal.
- **Practice:** completion problems (you supply the first steps) → new problems → "find the error in this solution", which forces reading instead of pattern-matching.
- Put one problem in each set that *looks* like the taught type and isn't. Choosing the method is the skill.
- **Gate:** an unseen problem at the objective's Bloom level, work shown. A correct final number with no work does not certify an `apply` objective.
- **Cards:** `apply-to-new-case`, `discriminate` (which theorem or test applies), plus cued-recall for the few things that must be instant.

### Languages
- **Production over recognition.** Translate *into* the target language. Recognition feels like knowing and isn't.
- **Practice:** micro-dialogues with a role and a goal ("order what you want, then change your mind"), substitution drills that vary one slot at a time, and forced output using the day's structure.
- Vocabulary and patterns belong in the card deck — this is the subject where spacing does most of the work. Cards are `cued-recall` *in context* — a sentence with one slot to fill — never bare word pairs.
- **Correct, then have them re-say it.** Recasting the sentence correctly and getting it back from the learner is the learning step; silently understanding them is not teaching.
- **Gate:** three unaided utterances using today's structure, in situations you did not model.
- Pronunciation is an execution layer — see the feasibility section.

### History, humanities, and theory
- The unit of learning is a causal claim, not a date. Write objectives at analyze and evaluate: explain why, compare two cases, judge a source.
- **Practice:** elaborative "why" chains ("why did that follow? what would have had to be different?"), compare-and-contrast between two cases, source analysis (who wrote this, for whom, what are they doing with it), thesis outlines against an explicit rubric.
- **Gate:** an argued position on an unseen prompt, with evidence and one honest counter-argument.
- **Cards:** `free-recall` of an argument's structure, `apply-to-new-case` ("does this explanation fit that other episode?"). Dates only when the date is load-bearing.
- Where interpretations genuinely differ, teach the mainstream reading and name the dispute — see *When sources disagree*.

### Craft and production (writing, design, composition)
- **The rubric comes first and stays visible:** 3–5 observable criteria in plain language. Every critique cites one of them.
- **Sequence:** critique an example against the rubric → guided production → independent production → the learner's self-critique against the same rubric, then compared with yours.
- **Practice on contrast pairs:** the same brief executed two ways; the learner names what each version buys and what it costs. Judgment is the skill, and taste without criteria cannot be taught.
- **Gate:** a new piece to brief *plus* their own critique of it. The self-critique is half the gate — a learner who cannot see the flaw has not learned the criterion.
- **Cards:** `discriminate` (which principle is this violating), `apply-to-new-case` on short excerpts.

### Physical and performance skills
- Read the feasibility section first: teach and gate the knowledge and diagnosis layers, and never pretend to have observed the execution layer.
- **Gate hard on diagnosis:** "your tone goes thin above this note — name three likely causes and how you would tell them apart." This is testable cold, in text, and it is usually the layer that is actually missing.
- **Practice:** described-fault triage, decision rules ("when does this fingering beat that one"), and rehearsal planning (what to practise, at what tempo, for how long, and how you will know it worked).
- The execution layer runs on the agreed evidence substitute and its rubric, capped at `learned`.
- The learner's practice log is input to the next lesson: what they attempted, under what conditions, and what failed drives the interleaving.

### Fact-dense professional domains (anatomy, law, taxonomy, pharmacology)
- The volume is real; do not pretend otherwise. The card deck carries this kind of course, and retirement criteria matter more than usual.
- **Never stop at recall.** Pair every fact set with a discrimination task — "which of these two applies here, and why". That is what the exam and the job ask; the list is not.
- **Practice:** short case vignettes from the beginning, even at novice level.
- **Cards:** `cued-recall` for the enumerable facts, `discriminate` for confusable pairs (they are the whole difficulty), `apply-to-new-case` for vignettes.
- Cite the current issuing authority for anything regulated. A year stale is wrong, not dated.

## Syllabus quality bar

Before showing the learner, verify:
- [ ] Every course outcome is covered by ≥ 1 unit and tested by the final.
- [ ] No lesson depends on a concept scheduled after it.
- [ ] Each unit ends with integration (project/quiz), not a loose lesson.
- [ ] Timeline is honest for their time budget (lessons × session length ≤ time to horizon, with ~20% slack for re-teaching and reviews). If it doesn't fit, say so and offer: narrower scope, longer horizon, or more time per week — the learner chooses (autonomy).
- [ ] Objectives are observable behaviors, not "understand X".
- [ ] `state.json.sources` is populated, each entry says what it was used for, and the same list appears in the syllabus `**Built from:**` header. For a fast-moving, regulated or examined subject, at least one source is current and its version or date is stated.
- [ ] The unit list is not a source's table of contents with the numbers changed.
- [ ] Any objective whose performance you cannot observe names its evidence substitute and rubric in the objective text.
