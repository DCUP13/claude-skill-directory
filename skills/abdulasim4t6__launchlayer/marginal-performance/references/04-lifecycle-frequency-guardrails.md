# Lifecycle: marginal performance and frequency guardrails for owned channels
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Paid lifecycle channels: use the acquisition approach (lessons 02–03). **Owned** channels (email, push, SMS, in-product) need **brand guardrails**, set at channel level, campaign level, or both.
- Four steps: (1) form a frequency **hypothesis** from five qualitative factors; (2) choose a **measurement approach** (lower effort than acquisition); (3) build a **dashboard** of impact and counter metrics; (4) **operationalize** by channel ceiling, campaign optimum and segment.
- Five hypothesis factors: **natural usage frequency** (by segment), **channel**, **communication type**, **core brand principles**, **competitive benchmarks**.
- Look for **inflection points**, where the impact metric's gains taper (diminishing returns) or the counter metric jumps (negative impact). No formula is needed.
- Lifecycle effects are slow, so keep holdouts longer. At scale, use **longitudinal holdout groups**.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Frequency guardrail / threshold | Maximum touchpoints per period on an owned channel, for a segment |
| Impact (marginal performance) metric | The positive outcome the frequency should drive. Ladders up to a North Star (WAU, lessons completed, time in product). |
| Counter metrics | Negative externalities: unsubscribe rate, notification opt-out rate, churn, downgrades, lower response rate, falling open rate |
| Activated / deactivated / no change | Possible user responses to one more message: engages / turns the channel off / neither |
| Longitudinal holdout group | A holdout kept unexposed to a touchpoint or group of touchpoints for months or years |
| Marketing educational vs promotional | Value-adding info (blog, newsletters) vs revenue asks (cross-sell, webinar). Educational gets the higher threshold. |

## Framework / process

### Step 1: Hypothesis from five factors
| Factor | What to consider |
|---|---|
| 1. Natural usage frequency | How often users face the problem (from the use case map). A news app is far more frequent than a vacation planner. **Align to segments**: Notion work-deliverable users want several comment alerts a day; trip planners would unsubscribe. Mark Fisk: fanatics may want 10 emails a week, casual users one or fewer. |
| 2. Channel | Normal ranges differ: **push > SMS > email**. |
| 3. Communication type | **Security/transactional** (receipts, unfamiliar login): highest or no limit. **Product** (new features, collaborations): important, but cap before it feels self-promotional. **Marketing educational** > **marketing promotional**, the strictest, since users spot revenue tactics fast. |
| 4. Core brand principles | Persona sets tolerance. Nextdoor (friendly neighbor) skews higher. Emissary (polished professional advisor) skews lower. |
| 5. Competitive benchmarks | What's normal in the category (e.g. Mint weekly SMS updates). Use as validation only; competitors may be wrong too. |

### Step 2: Measurement approach (lower effort than acquisition, less money directly at stake)
1. Find patterns in **historical data** to refine the hypothesis.
2. Run **lift tests** as you add messages or raise frequency (reuse the sample-size and test-length process from incrementality).
3. **Monitor** the dashboard over time and adjust.
4. At scale, add **longitudinal holdout groups**.
Alternate between monitoring (finds long-term trends and new hypotheses) and testing (validates them). Keep lifecycle holdouts **longer** than acquisition holdouts. Search ads show impact fast (a "best socks" search seeing a Bombas ad), but fatigue builds slowly.

Longitudinal holdouts: best when success takes a long time (Byju's: SMS effect on course completion or multi-year coursework, not just lesson completion). Costs: the sample must stay representative as the base evolves; long lead time; sacrificed LTV in the holdout (if the channel helps) or in the exposed base (if it hurts). Start with short lift tests; add longitudinal holdouts as you scale.

### Step 3: Dashboard
- Input: **frequency** per owned channel.
- Output: the extremes of behavior, **activated** vs **deactivated**. The hardest cost to measure is the lost attention to the next, possibly more important, email.
- Components: (1) the **impact metric**, laddering to a North Star; (2) **counter metrics** already tracked in the constellation.
- Read **inflection points**:
  - Unsubscribes +5% going from 1→2 emails but +25% going from 2→3: the third email has a negative impact.
  - WAU +20% going from 1→2 but only +5% going from 2→3: diminishing returns.
- Questions: *Impact metric: what outcome do I want for these users? Counter metrics: what are the negative consequences of too many touchpoints?*

### Step 4: Operationalize
| Level | Use |
|---|---|
| Channel | Users' appetite and tolerance. Sets the **ceiling** of touchpoints per period. |
| Campaign | Optimal frequency per campaign (Asana: task reminders 3–5 per week; project recap 1 per week) |
| Segment | Different users need different amounts of engagement. Usually segment rather than use all users. |
Fill the channel ceiling with campaigns, ranked by the impact each delivers at its optimal frequency.

## Worked example(s)
**Tock (transcribed "Tak"), reservations for upscale restaurants, bars, wineries.** Marketing email guardrail:
- Usage: food and wine enthusiasts book about weekly.
- Channel: email and push; email used less than push.
- Communication type: triggered confirmations, waitlist updates and reminders can arrive several times a week. Don't pile marketing on top.
- Brand: the "local food and drink influencer", friendly but not overly casual (between a daily friend and a once-every-few-months acquaintance).
- Benchmarks: Yelp, OpenTable, Resy.
- **Hypothesis: ≤1 marketing email per week.** Dashboard: impact = WAU (active = makes a reservation); counter = unsubscribe rate, open rate.
- Operationalized for a high-frequency segment (1–2 bookings per week): 3 emails per week maximizes active users. Campaign optima from history: holiday push 1, winery category launch 2, feature messaging 3. Rank by WAU at optimal frequency to fill the slots (e.g. 3 feature emails vs 1 category launch + 2 holiday).

**Lever (applicant tracking), actively-hiring segment, email guardrail:**
- Usage: daily during hiring.
- Channel: in-product notifications are highest frequency; email lower.
- Communication type: product messages (applicant activity, interviews, feedback reminders) beat marketing. Don't recycle in-product notifications into email.
- Brand: confident, empathetic, results-oriented partner, so lower frequency.
- Benchmarks: Greenhouse, Workable, BambooHR (near-daily to biweekly).
- **Hypothesis: ≤2 emails per week**, rising to 3 during hiring lulls.

**Fatigue examples:** Nextdoor safety stream (fine for a small group, too much once more streams and topics are added); Figma comment emails (valuable early, frustrating after months, and only visible later in open and unsubscribe rates).

## Common pitfalls
- One frequency for all users; ignoring segments.
- Treating all message types the same. Promotional needs the tightest cap.
- Short holdouts that miss slow-building fatigue.
- Recycling in-product notifications into email.
- Copying competitors' cadence without validation.
- Optimizing the impact metric with no counter metric.

## Apply it: checklist / questions to ask
- Which owned channels, which segments, and current frequency per channel and segment? (Ask.)
- For each segment: natural usage frequency, channel norms, message types sent (transactional, product, educational, promotional), brand persona, competitor cadence.
- Which impact metric ladders to the North Star? Which counter metrics are already tracked?
- Is there historical data across frequencies? Is there a sample for lift tests? Is a longitudinal holdout justified?
- Fill `templates/lifecycle-frequency-guardrail.md`.
