# Marginal vs average performance (and two use cases)
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Allocating budget and touchpoints is a **"how much?"** question: what happens if we invest more, less, or the same in each lever?
- **Averages** (total impact ÷ total input) are easy but misleading. They assume every extra dollar or email performs like the last one, and they hide the **S-curve** of effectiveness.
- If a lever is profitable **on average**, some of its dollars are very likely being spent **unprofitably**. Relying on averages makes you reactive.
- **Marginal performance** is the effectiveness of a lever at different levels of investment or usage. It captures the S-curve and lets you act proactively.
- Two use cases: **acquisition** (Monday.com: adjust spend per channel) and **lifecycle** (Duolingo: frequency **brand guardrails** for owned channels).

## Key concepts & definitions
| Term | Definition |
|---|---|
| Average performance | Total impact ÷ total input (e.g. monthly open rate, revenue per customer, average ROAS) |
| Marginal performance | Effectiveness of a marketing lever at different levels of investment or usage |
| Increasing returns | More input gives increasingly more output |
| Diminishing returns | More input gives output that tapers off |
| Negative returns | More input gives less output |
| Brand guardrail | A threshold on how many touchpoints a user may receive from an owned channel in a period |

## Framework / process

### Why marginal returns diminish (three reasons)
| Reason | Mechanism | Example |
|---|---|---|
| Message frequency | Each extra touchpoint changes perception or behavior less | Capsule (digital pharmacy) Instagram ad: the 1st view gets "Learn more"; by the 5th they scroll past. Notion re-engagement emails get skimmed once users already spend enough time in the tool. |
| Audience expansion | Moving beyond the core audience means less use-case fit and higher cost to convert | Early customers fit best; a mass audience needs more investment |
| Marketplace dynamics | Paid inventory is auctioned: buying more costs more, competitors bid for the same audience, auction costs rise as channels mature | Each extra dollar buys fewer ads |

### Average ROAS trap (course illustration)
Target ROAS 2:1 on average, but the marginal dollars return $4 → $2.50 → $1.50 → less. The average looks fine while the latest dollars lose money.

### The section's roadmap
1. Two use cases (this lesson).
2. Acquisition: define the marginal returns metric → `02-choosing-a-marginal-returns-metric.md`
3. Acquisition: choose a measurement method → `03-measuring-acquisition-marginal-performance.md`
4. Lifecycle: frequency guardrails → `04-lifecycle-frequency-guardrails.md`

## Worked example(s)

### Acquisition: Monday.com (course worksheet)
Assumption: target **return rate of 33%** (after ads, sales commissions, COGS and product build cost, they keep at least 33% of new revenue).
Columns: **Avg cost per** (price per impression/customer), **Spend** (= avg cost per × volume bought), **Revenue** (incrementality-adjusted, based on first-term ACV), **Gross return** = Revenue − Spend, **Net return** = Revenue × 1/3 − Spend.

| Channel | Avg cost per | Spend | Revenue | Gross return | Net return (baseline) | Net return at −10% cost per | Net return at +10% cost per | Decision |
|---|---|---|---|---|---|---|---|---|
| SEM non-brand | 0.75 | 4,872 | 19,196 | 14,324 | 1,527 | 1,556 (+2%) | 1,010 (−34%) | Decrease |
| SEM brand | 0.15 | 2,385 | 10,184 | 7,799 | 1,010 | 1,228 (+22%) | 839 (−17%) | Decrease |
| Facebook | 8.05 | 4,215 | 17,528 | 13,313 | 1,628 | 1,280 (−21%) | 1,897 (+17%) | Increase |
| YouTube | 15.00 | 2,707 | 10,720 | 8,013 | 866 | 787 (−9%) | 732 (−15%) | Keep |
| LinkedIn | 32.00 | 1,844 | 6,132 | 4,288 | 200 | 356 (+78%) | 105 (−47%) | Decrease |
| Programmatic display | 0.87 | 2,171 | 8,793 | 6,622 | 760 | 603 (−21%) | 821 (+8%) | Increase |
| Direct mail | 8.00 | 1,000 | 3,219 | 2,219 | 73 | 330 (+353%) | 42 (−42%) | Decrease |
| **Total** | | 19,194 | 75,772 | | **6,063** | 6,140 (+1.3%) | 5,447 (−10.2%) | |

Choosing the best scenario per channel gives new spend of **17,442** (below the original 19,194) and net return of **~7,054, about 16% higher**. Averages alone would have said "we're doing great, stop here".

### Lifecycle: Duolingo
Two pitfalls: (1) assuming **more touchpoints = more revenue** (true-ish for paid, false for owned); (2) adding touchpoints freely because owned channels have low variable cost and little scrutiny.
- Overuse has **permanent** consequences. An unsubscribe closes the channel forever (Brittany Bingham: lifecycle frequency has a "finality" acquisition doesn't).
- Mark Fisk: lifecycle channels have no monetary variable cost, so a paid-media-style analysis will almost always say "send more". Look for the **inflection point** between positive and negative outcomes.
- Mindset shift: from "more touchpoints = more revenue" to "**the best number of touchpoints gets the most upside for the least harm**".

Duolingo guardrail process:
1. **Pick a segment**: most active learners who still benefit from nudges.
2. **Qualitative hypothesis**: natural frequency daily/weekly; daily practice boosts retention; a well-liked brand persona raises tolerance. Hypothesis: **≤2 push per day, ≤3 emails per week**.
3. **Quantitative validation**: a holdout (2 vs 3 emails per week) or a dashboard of metrics by frequency.
4. **Metrics**: impact = **WAU** (North Star). Counter metrics = **unsubscribe rate** (email), **opt-out rate** (push).
5. **Read**: WAU tapers and unsubscribes spike after 3 emails per week, so keep ≤3. Push shows little WAU gain beyond 1 per day, so more than 1 per day adds nothing.
6. **Extend**: segment by language, course difficulty, power vs casual, travelers vs students vs other adults. Estimate per campaign (if a campaign works best at 2 per week inside a 3 per week channel cap, fill the third slot with another campaign).

Worksheet Duolingo dashboard (cumulative, illustrative):
| Frequency / week | Email cum. WAUs | Email cum. unsubscribes | Push (per day) cum. WAUs | Push cum. opt-outs |
|---|---|---|---|---|
| 1 | 4,320 | 203 | 8,329 | 109 |
| 2 | 6,051 | 325 | 8,421 | 352 |
| 3 | 7,231 | 472 | 8,037 | 684 |
| 4 | 6,492 | 983 | 6,902 | 856 |
Thresholds selected: email **3**, push **1**.

Other "how much" examples: Smile Direct Club (budget across acquisition touchpoints), Miro (how many emails before they feel like spam).

## Common pitfalls
- Using averages (open rate, revenue per customer, average ROAS) to set investment levels.
- Waiting for the average to decline before adjusting. By then the lever is well past its prime.
- Treating owned channels like paid: "more sends = more results".
- Ignoring the permanence of unsubscribes and opt-outs.

## Apply it: checklist / questions to ask
- Which decisions currently rest on averages? (Ask for the metrics used.)
- Per paid channel: spend, avg cost per, incrementality-adjusted revenue, and the business's return rate? (Ask.)
- Per owned channel: current frequency per segment, and impact plus counter metrics tracked?
- Route acquisition work to lessons 02–03 and lifecycle work to lesson 04.
