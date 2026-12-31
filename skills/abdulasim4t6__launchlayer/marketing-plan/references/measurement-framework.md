# Measurement Framework — KPIs, North Stars, Cadence

Every plan needs a measurement section that tells the team how to know if the plan is working. This doc is the source for Section 13's measurement subsection.

**Related docs:**
- `growth-patterns.md` — the 3-3-2-2-2 VC growth path (3× in years 1–2, 2× in years 3–7 from $1M ARR) and which phase of SaaS growth the company is in ($0–10K / $10K–100K / $100K–1M+)
- `budget-planning.md` — CAC calculation (blended for overall budget effectiveness, marginal for scaling decisions) and the forecasting reality check (forecasts under $100M ARR are educated guesses, not precise predictions)

## North Star metrics (1–3)

Set **1–3 North Stars, usually one per growth-model lever** (acquisition, retention, monetization), each with its own input metrics and counter metrics. Full method: [metrics-constellation](../../metrics-constellation/references/02-defining-north-star-metrics.md).

Each North Star is a **qualified unit of value per frequency**:
- **Unit of value** — an outcome in the growth model. Test it: "When this rises, what in the growth model improves directly?" If nothing does, it's a local metric, not a North Star.
- **Quality** — the lens that stops the unit being gamed (e.g. "active" means did the core action, revenue split into recurring vs non-recurring, total vs breadth vs depth).
- **Frequency** — set from the product's own cycles: the consideration cycle (acquisition), the natural usage frequency (retention) or the billing cycle (monetization). Daily is fine when usage is daily. Too short a window is noisy; too long a window slows feedback.

**Revenue is a valid North Star** for the monetization lever when it carries a quality lens (e.g. New ARR, recurring revenue). ARR can hide churn, so pair it with counter metrics such as logo churn or NRR.

Don't use ratios (LTV/CAC, payback, liquidity × take-rate) as North Stars. They mix an outcome with a cost or efficiency term, so they can't be split into input slices that sum to the North Star. They belong as counter metrics (below).

If the business facts needed to pick the unit, quality or frequency are missing (usage cadence, billing cycle, consideration cycle), ask the user. Don't guess.

## North Star patterns by business model

| Business model | Acquisition North Star | Retention North Star | Monetization North Star |
|---|---|---|---|
| B2B SaaS | New qualified accounts / month | Weekly active teams doing the core action | New ARR (recurring) / month |
| D2C consumer app (subscription) | New activated users / week | Weekly active users doing the core action | Recurring subscription revenue / month |
| Hybrid hardware + software (e.g. Quietude) | New hardware buyers / month | Weekly active app users (paired devices) | Recurring software revenue + hardware revenue / month |
| Marketplace | New transacting buyers and sellers / month | Monthly repeat transactors | Net revenue / month |
| Developer tool / open source | New activated developers / week | Weekly active developers (core action) | New ARR / month |
| Content / media | New subscribers / week | Daily or weekly active readers / listeners | Ad + subscription revenue / month |
| Commerce (DTC, non-subscription) | New first-time buyers / month | Repeat buyers within the natural purchase cycle | Revenue / month (new vs repeat) |

These are starting points. Worked examples (ClassPass, Gusto, Credit Karma, Slack) live in [metrics-constellation](../../metrics-constellation/references/02-defining-north-star-metrics.md).

### Value and counter metrics by business model

Ratios and efficiency metrics stay in the plan as **counter metrics** that guard each North Star:
- **Blended LTV/CAC and payback** — cost counter metrics on the acquisition and monetization North Stars. The target comes from the investment thesis (see [paid-optimization](../../paid-optimization/references/04-ltv-cac-thresholds.md) and [ads payback-period](https://github.com/coreyhaines31/marketingskills/blob/main/skills/ads/references/payback-period.md)).
- **NRR** — a retention counter metric, or the depth quality lens on a revenue North Star (B2B SaaS).
- **Take-rate** — a monetization depth lens (marketplace).
- **Repeat purchase rate × AOV** — a depth lens on commerce revenue.
- **Unsubscribe rate, complaint rate** — fatigue counter metrics on lifecycle inputs.

## Input metrics

Every input metric sits **under a named North Star**, with its slice (action, use case, channel, product/feature or geography) and an owner. Keep 3–10 critical actions per action slice and match the slices to team structure. Method: [metrics-constellation](../../metrics-constellation/references/03-building-input-metrics.md).

### Validate before you optimize

An input only earns a place if it has a causal or high-correlation link to its North Star. Check it with correlation analysis on historical data, or with qualitative research when data is thin; otherwise label it as an unvalidated hypothesis. Local metrics such as open rate and CTR can rise while outcomes fall, so they never drive decisions on their own. Method and the four correlation outcomes: [metrics-constellation](../../metrics-constellation/references/04-constellation-pitfalls-vanity-and-counter-metrics.md). The paid-media instance of the same rule is in [ads b2b-paid-playbook](https://github.com/coreyhaines31/marketingskills/blob/main/skills/ads/references/b2b-paid-playbook.md) (leading vs. lagging signals).

### Candidate inputs by AARRR stage

Use the lists below as a brainstorming bank. Place each one you keep under a North Star, slice and owner, and validate it. AARRR stays as the plan's sequencing spine.

#### Acquisition
- Organic visits/month, total + per pillar (SEO health)
- App Store / Play Store visit-to-install rate (ASO health)
- Founder-led social channel growth → email subscriber conversion (LinkedIn / X / Substack funnels)
- Event-to-app conversion rate (event ROI)
- Ambassador-attributed visits (referral funnel)
- Marginal paid CAC by channel (when paid is firing)

#### Activation (signup → habit moment)
- Setup completion %, aha completion %, habit completion %, and time to each (see [lifecycle-strategy](../../lifecycle-strategy/references/02-key-moments-setup-aha-habit.md))
- Onboarding session-completion rate
- First key-action completion (the aha metric)

#### Retention
- Day 30 / Day 60 / Day 90 retention
- Monthly churn rate (gross + net)
- Core-action completion by lifecycle flow (open / click are inputs only; unsubscribe is the counter metric)
- Hardware → app activation rate (for hybrid businesses)
- Win-back / reactivation rate (reactivated = did the core action again)

#### Referral
- Ambassador-attributed new subs (via Dub or similar)
- Share-after-value moment rate (% of users sharing)
- Two-sided referral completion rate
- Guides program referrals (when live)
- NPS score (if surveyed; validate before using it as an input)

#### Revenue
- Trial → paid conversion rate; Day 1 / Day 7 / Day 35 → paid conversion rate
- App Store conversion (install → trial → paid)
- ARPU by cohort
- Annual plan adoption %
- Cohort LTV by source
- Plan mix shifts
- Eye-mask / hardware attach rate (for hybrid)
- Expansion revenue (B2B)

## Review cadence

The plan should specify three rhythms:

### Weekly (operational sync)
- **Who:** fCMO ↔ founder (CEO usually)
- **Duration:** 30 min
- **Format:** AARRR scoreboard (current vs. last week numbers across the leading indicators) + this week's ships + blockers
- **Output:** Action items, decisions made

### Monthly (metrics review)
- **Who:** fCMO + founder + extended team (CXO, product lead, designer if applicable)
- **Duration:** 60–90 min
- **Format:** Full metrics review + comparison against quarterly KPI targets + qualitative learnings + a check of the reprioritization triggers ([prioritize-invest](../../prioritize-invest/references/02-lever-prioritization-process.md): undulating performance curve, levers going stale faster than the budget cycle, team disagreeing on the top three). Reprioritize the idea bank quarterly unless one fires
- **Output:** Possible plan adjustments, hire decisions

### Quarterly (plan recalibration)
- **Who:** fCMO + founders + key advisors
- **Duration:** 2–3 hours
- **Format:** Full plan review against 90-day and 12-month outcomes, lever reprioritization (prioritize-invest), channel-level analysis, funding-stage transition check, recalibration of next 90 days
- **Output:** Updated plan (could be v2 / v3 document iteration)

## KPI target setting

For each quarter in Section 10, the plan must include 3–5 specific KPI targets. These should be:
- **Specific** — not "improve retention," but "Day 30 retention from 22% → 30%"
- **Measurable** — pull from a wired data source
- **Stretch but plausible** — based on funnel state + historical patterns
- **Decision-triggering** — if missed, what does that mean? (Adjust strategy, kill a channel, etc.)

### KPI target patterns by quarter

**Q1 (foundation quarter):**
- Mostly *bedrock* metrics — fixing leaks. "Headphones-gate conversion drop reverses." "Day 1 → paid +25–50%."
- Some *foundation* metrics — laying tracks. "4 SEO pillars staked." "App Store rewrite shipped."
- Avoid bold growth targets — the foundations aren't in yet

**Q2 (validation quarter):**
- Mostly *validation* metrics — does what we built work? "Paid CAC < $X blended." "Organic traffic 1,500–3,500/mo."
- Some *cohort* metrics — do new cohorts behave better? "Day 7 retention for Q2 cohort vs. Q1."

**Q3 (scaling quarter):**
- Mostly *scaling* metrics — how far does it go? "Paid scaling to $20–30K/mo with CAC steady." "First B2B install reference case live."
- Some *capability* metrics — what new things are live? "First Guides pilot launched."

**Q4 (compound quarter):**
- Mostly *compound* metrics — is the flywheel turning? "50%+ of new subs from non-paid channels." "Ambassador-driven 15–25% of new subs."
- Some *narrative* metrics — does the Series A story write itself? "Blended LTV:CAC at or above the target set by the investment thesis" (see [paid-optimization](../../paid-optimization/references/04-ltv-cac-thresholds.md); a 3:1 figure is only an example for a steady-profitability, medium-risk thesis).

## Anchoring against the VC growth path

For VC-backed clients past $1M ARR, anchor 12-month and multi-year targets against the **3-3-2-2-2 rule** (3× in years 1 and 2, then 2× in years 3 through 7). Hitting it is rare; most companies don't. Anchoring against it forces the plan to either match it and show how, or explicitly defend choosing a slower trajectory. Full table and context in `growth-patterns.md`.

For non-VC-backed companies (bootstrapped, founder-funded, profit-focused), the 3-3-2-2-2 doesn't apply. Use linear-pattern targets ("$X MRR added per month") or step-function targets ("$Y revenue jump after the enterprise tier launches") instead.

## Forecasting reality check

A plan derives a budget and an annual goal. It does not produce a 12-month month-by-month forecast that's reliably accurate to the dollar.

**Unless the company is publicly traded, all forecasts are educated guesses.** No startup under $100M ARR consistently hits month-by-month forecasts. Quarterly review is when the plan adjusts — not when variance is treated as failure.

What the plan commits to honestly:
- The annual goal is a defensible direction-of-travel
- The budget is the resource commitment that makes the goal plausible
- The 90-day roadmap (Section 9) is what's actionable now
- Month-to-month projection is illustrative, not promised

Founders who over-engineer the forecast end up explaining variance every month instead of executing. The plan should resist this — name the annual target, the quarterly KPIs, and the kill criteria. Don't promise the month.

Full context in `budget-planning.md`.

## Kill criteria

For every channel or initiative, the plan should specify when to stop. Often missing from plans, kill criteria force discipline.

Examples:
- **New channel in test:** call it when the [channel-scaling](../../channel-scaling/SKILL.md) sensitivity analysis shows a remaining gap after the learning period (read at point B, before the next budgeting period). Judge it against its separate test budget and targets; launching at −30% to −70% against return targets is normal.
- **Established channel:** no fixed kill rule at channel or campaign level. "If a channel's marginal incremental LTV:CAC (on the last ~10% of spend) stays below the thesis target after the next −10% step, keep cutting in 10% steps; re-analyze the strategy at a finer grain." CAC rises along the S-curve, so judge the last spend increment, not the average. Method: [paid-optimization](../../paid-optimization/references/05-opportunity-analysis.md) and [marginal-performance](../../marginal-performance/references/01-marginal-vs-average-performance.md). Ad-level kill rules (CPL multiples) in `ads` are operator heuristics for individual creatives.
- "If onboarding Variant 3 doesn't show statistically meaningful lift (or directional lift + congruent qualitative signal) after 4 weeks, move to Variant 1."
- "If lifecycle Flow 4 doesn't lift the core action (e.g. weekly active users doing it) against a holdout after 6 weeks, rework the trigger, reward and message. Unsubscribe rate is the counter metric." Open rate is an input, never the kill trigger.

## Guardrail metrics

Some metrics get a hard guardrail (cannot drop below threshold). Useful for protecting brand or unit economics during aggressive growth.

Examples:
- "Brand voice complaint rate > 1% of customer feedback triggers content review."
- "Marginal paid CAC on the last spend increment above the thesis target for two consecutive months pauses further paid scaling pending audit." (Ask finance or the user for the target; don't invent it.)
- "App Store rating drops below 4.5 triggers product review."

## Data sources mapping

The plan should name where each metric comes from. This makes it auditable.

| Metric | Source |
|---|---|
| Organic traffic | GA4 / Ahrefs |
| App Store conversion | App Store Connect |
| Funnel conversion (Day N → paid) | Internal analytics (Mixpanel / Amplitude) or App Store Connect cohort export |
| Retention | Customer.io segments + product analytics |
| MRR / ARR | Stripe (via MCP if wired) |
| Plan mix | Stripe |
| Lifecycle email metrics | Customer.io |
| Ambassador attribution | Dub.co |
| Hardware → app activation | Shopify + App Store + internal join |
| NPS | Survey tool (Customer.io / Typeform / SurveyMonkey) |

## When data isn't wired

If a metric can't currently be measured, flag it in Section 13's open decisions. Example:

> "Hardware → app activation rate not currently visible in the App Store dashboard. Requires Shopify ↔ App Store Connect join. Q1 work item."

A plan with un-measurable goals is a plan that can't be validated. Surface the instrumentation work explicitly.

## Reporting cadence + automation

Where possible, auto-generate the metrics review rather than building it manually each time. Stripe MCP + GA4 MCP + Customer.io MCP can pull most of what's needed.

For Tier 1 clients, a simple weekly metrics email to the team (Markdown table, generated via skills + MCPs) costs nothing and creates discipline.

For Tier 2+ clients, consider a real dashboard (Hex, Metabase, Looker, or internal tool).
