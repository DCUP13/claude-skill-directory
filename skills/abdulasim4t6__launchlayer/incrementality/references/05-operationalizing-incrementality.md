# Step 4: Operationalize the incrementality program
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- One measurement isn't a program. Two challenges: make insights **actionable for front-line channel owners**, and **revisit them frequently**.
- Make insights actionable by turning % incremental into a **multiplier on channel targets** (e.g. CPA targets), not a number in an exec deck.
- Incrementality is not static. It shifts as levers move along the **S-curve**, as spend and frequency scale, and as the market changes.
- Ideal cadence is quarterly. At minimum, refresh **once a year** and run regular check-ins using **five considerations**.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Incremental multiplier | Incremental conversions ÷ channel-reported conversions. The share of reported results that's truly incremental. |
| Adjusted CPA target | A CPA target restated on the channel's own reporting basis using the multiplier, so channel owners can optimize in their daily reports |
| S-curve | Lever life cycle: testing → takeoff → maturity → discontinuity. Incrementality changes along it. |
| Refresh cadence | How often incrementality estimates are re-measured |

Mark Fisk: if the team works only from day-to-day reporting and only executives see incremental results, you've already failed.

## Framework / process

### A. Make insights actionable (adjust targets)
1. Decide up front how day-to-day marketers will use the insight.
2. Per channel: `multiplier = incremental conversions ÷ operationally reported conversions`.
3. Discuss the result with the channel managers. "You're 55% incremental" alone isn't actionable.
4. Adjust each channel's target by its multiplier. To keep the true cost per *incremental* conversion at target, the CPA target on the channel's reported basis becomes `true CPA target × multiplier` (lower multiplier means a lower reported-CPA target).
5. Explain *why* channels get different investment, to avoid confusion over allocation.

### B. Set the refresh cadence
Ideal: as often as possible. Example cycle: 2 weeks to collect a significant sample + 2 weeks to analyze and share + 1–2 months to implement ≈ **quarterly**.

With limited resources, hold regular **check-ins** that decide whether to refresh, using five considerations (worksheet "Refresh Cadence Checklist"):
| # | Factor | Question | Rule of thumb |
|---|---|---|---|
| 1 | Rule of thumb | Has it been more than 1 year since you last estimated this lever? | Refresh **at least yearly** |
| 2 | Changes since last estimate | Changed spend, media mix, target audience, or growth model loops? Market shifts (new competitor, new alternatives, policy such as iOS 14.5)? | Refresh if **% spend on the lever shifted >10%** or **number of journey touchpoints changed >25%** |
| 3 | Spend or performance | Is the lever >20% of growth marketing spend? Is its profitability questionable? | Levers **>20% of spend: test at least quarterly**. Retest marginally profitable levers within a few months. |
| 4 | Certainty or position | Is it a view-based lever? Is it a **middle** touchpoint in a multi-touch journey? | Less certain, so refresh **more than yearly** |
| 5 | Opportunity cost | What % of total conversions do you risk losing with another holdout now? | Small % (e.g. 0.1%) means run it. Large % (e.g. 10%) means use an alternative method or wait. |

## Worked example(s)
**CPA target adjustment (course example).** Operational reporting shows 1,000 conversions per channel. Non-brand SEM and programmatic display report last click; YouTube reports first click.
| Channel | Reported | Incremental (test) | Multiplier | Target adjustment |
|---|---|---|---|---|
| Non-brand SEM | 1,000 | 850 | 85% | CPA target × 0.85 |
| Programmatic display | 1,000 | 550 | 55% | CPA target × 0.55 |
| YouTube | 1,000 | 900 | 90% | CPA target × 0.90 |

**Scale changes incrementality.** A Facebook test at $50K/month and 4 impressions per user per month differs from $250K/month and 12 impressions per user. A test at $5K channel spend differs from one at $500K. A 5-touchpoint journey differs from one with 3 more touchpoints on new channels.

**Brand paid search.** If measured incremental value barely exceeds cost, retest a few months later to confirm it still justifies investment.

**Opportunity cost.** A Facebook holdout of 5,000 users risks at most 5,000 conversions. At 0.1% of monthly conversions for a 5M-customer business, it's worth it. For a young company with 500K customers a year where the test could cost 10%, use alternatives or wait.

## Common pitfalls
- Rolling results up only to FP&A or budgeting and never to channel operators.
- Sharing a raw % incremental with no target change.
- "Set it and forget it": reusing multipliers after spend, mix, audience, or market changed.
- Testing everything equally instead of prioritizing high-spend and questionable-profit levers.
- Running holdouts whose conversion cost the business can't absorb.

## Apply it: checklist / questions to ask
- Which target does each channel owner optimize to (CPA, ROAS)? On which reporting basis (last/first click)? (Ask.)
- Apply the multiplier per channel and restate targets.
- For each lever, answer the five refresh questions and record the date of the last estimate.
- Fill "Refresh Cadence Checklist" and "Operationalize: target adjustment" in `templates/incrementality-program.md`.
