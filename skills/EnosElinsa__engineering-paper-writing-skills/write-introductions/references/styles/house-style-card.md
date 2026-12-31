# Team house style: quick card

The short version of [the full team house style](team-house-style.md). Read this card by default, and read the full file only for the sections that the table at the end names. Where a generic example sentence in a skill differs from the card, follow the card.

## Voice

- Author actions take `this study` or the passive. Reserve `this study` for the contribution items, the problem-framing or scenario sentence and the algorithm sentence of the Introduction, the roadmap, and the opening of the Conclusion. Use `we` only in future-work sentences of the Conclusion, and never `our`. A response letter keeps the first person.
- In running prose the method is `the proposed algorithm` (`the proposed mechanism` for a component). Use its acronym where it is compared with baselines by name.
- Only an algorithm or a modeled actor (controller, platform, vehicle, server, solver, selector, classifier, or modeled agent) decides, ensures, guarantees, validates, or explains. A section, table, or figure presents, reports, or shows.

## Banned in author prose

`because`, `so`, `so that`, `so as to`, `, but` between clauses, semicolons, a colon joining two clauses, `, and` joining two independent claims, `e.g.` in running prose, `Hence`, `we` or `our` outside future work, dangling modifiers, `no existing study considers ...`, and the promotional words `superior`, `critical`, `fundamental`, `crucial`, `essential`, `promising`, `comprehensive`, `remarkable`, `novel`, and `state-of-the-art` (`significant` only with a named test). When `because` or `so` goes, keep the cause as a `since` or `due to` clause or as the subject of its own sentence.

## Rhythm

<!-- calibrate:begin card -->
- Body: mean sentence length 23.2–24.8 words, median 21–23, 90th percentile 37–39, 11%–15% of sentences over 35 words, 9%–11% under 12 words.
- Section means (indicative): Abstract 24.8–30.5, Introduction 20.1–23.6, Related Work 21.3–26.3, Model and Problem Formulation 22.7–27.1, Proposed algorithm 20.5–27.0, Experimental studies 22.6–24.6, Conclusion 24.2–28.0 words.
- Abstract 210–250 words in 7–10 sentences; Conclusion 165–346 words in 6–14 sentences.
<!-- calibrate:end card -->
- A Chinese manuscript uses the weak-prior band of the Chinese manuscript adapter.
- The 90th percentile and the two shares apply to a whole paper. Check one section alone against its section mean only. After a section-mean flag, split or merge until the mean is inside the band and stop there. Without a flag, this rule is no reason to skip a reread.
- Below the band means over-split: merge before cutting. Never write three sentences under 12 words in a row, merge two adjacent short sentences that state two sides of one comparison or share a subject, and do not split definition or list sentences to move a share. Keep short result and definition sentences. The four reference experiment sections hold 6.5%–9.1% of sentences under 12 words. Aim at that range. The script's note threshold is its lower end, not the target.

## Merge, then split

Keep in one sentence: the direct consequence of the same action (`, thereby altering ...` or a participle with the same subject), the two sides of one comparison (`while`, `whereas`), a short cause (`Due to ...`, `Since ...`, `As ...`), a purpose (`To ...`), a definition (`, where ...`, `namely`), members or examples (`including`, `such as`), and a `which` clause with one possible antecedent.

Split only a second independent claim: two claims joined by `, and`, a participle that adds a fact with another subject, a `which` with two possible antecedents, or a sentence over about 40 words that carries two claims.

## Connectives

Over a whole paper, open at most one sentence in 100 with `Since` and one with `Accordingly`, and none with `Hence`. On one section alone, allow one of each per full 100 sentences of the section, so a section under 100 sentences opens none with `Since` or `Accordingly`. Check `However` and `To address` over the whole paper only. Rotate `Therefore`, `Consequently`, `As a result`, and `Thus`. Use `However` only for a real contrast and `For example` where a general claim needs a case. Never open two consecutive sentences with the same connective, and recount after any splitting pass.

## Structure defaults

Prose voice, banned constructions, and rhythm apply across all papers; section shapes follow the archetype declared in `paper-archetypes.md` (`System-Scenario`, `Task-Formulation`, or `Algorithm-Mechanism`):

- Section titles: `Introduction`, `Related Work`, optional modeling section (`System Model and Problem Formulation`, `<Task> Modeling`, or omitted for pure benchmark papers), one or two method sections (`Proposed Algorithm` or concept + framework), `Experimental Studies` (or target-family title), `Conclusion`. An experiment subsection title names the operation and object in about eight words (`Overall Performance Comparison`, `Investigation of the <mechanism>`).
- Openers: use each Introduction opener of the full file at most once per paper, and only in a paragraph that already has its function.
- Contribution list: two or three items opening with `This study ...`, ordered along actual novelty layers (`scenario/model -> formulation -> algorithm`, `formulation -> algorithm`, or `insight/analysis -> mechanism`). Never add a standalone experiment item; only the last item carries one scoped result sentence.
- Roadmap: one sentence per section, at most about 77 words, and no summary of section content.
- Abstract: one paragraph covering the setting or problem class, limiting assumption, archetype object (scenario+formulation, task formulation, or algorithmic insight), solver, and a scoped quantitative result (percentage range, win/tie/loss and ranking, or speedup-quality metrics).
- Conclusion: restate the problem and approach, summarize each experiment group in order with its scope, and close with a limitation-driven future-work chain (model-extension or assumption-relaxation).
- Captions: a sentence-case noun phrase in the manuscript's own terms naming compared objects, instances, and run rule. Figure and table captions end with a period; algorithm captions do not. Keep result-table noun phrases near 20 words, moving metric names, run counts, and significance rules to a `Note.` line below the table unless the class has no table notes.
- Displays: a clause naming the quantity and ending with a colon introduces each display (`... is calculated as follows:`).

## Checks and delivery

Run the fingerprint script before delivery, with the scale statement as `--scale` and the term ledger as `--terms`. Read each flagged sentence before changing it, and list every remaining flag with its reason in the delivery note, never in the manuscript.

## When to read the full house style

| Task | Sections of the full file |
|---|---|
| Drafting a section from scratch | 8 (titles) and 9 (paragraph openers for that section) |
| Merging or splitting after a fingerprint flag | 3 (band), 4 (combining and splitting), 5 (connectives) |
| Title, abstract, index terms, contribution list, roadmap, Conclusion | 10, 11, 12 |
| Captions, tables, and equation lead-ins | 13 |
| Running the fingerprint script | 14 |
| Checking where a number or rule comes from | 15 |
