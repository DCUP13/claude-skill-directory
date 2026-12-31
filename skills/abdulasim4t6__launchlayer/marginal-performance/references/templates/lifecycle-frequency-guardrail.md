# Lifecycle Communication Frequency Guardrail: <Product name> · <Segment> · <Owned channel(s)>
> Based on the "Marginal Performance" tab (lifecycle section) and the "Marginal Performance DuoLingo" example of the Reforge Module 3 Metrics and Measurement Template. One sheet per segment. Ask the user for segment definitions, current frequencies and metric data. Don't assume them.

## 1. Communication frequency threshold hypothesis
| Factor | Notes for this segment |
|---|---|
| Natural usage frequency (how often this segment faces the problem; from the use case map) | |
| Core brand principles (persona → tolerance for frequent contact) | |
| Channel (norms: push > SMS > email; in-product) | |
| Communication type (security/transactional: no cap · product · marketing educational > marketing promotional) | |
| Competitive benchmarks (validation only) | |
| **Hypothesis** (e.g. "≤ N <channel> messages per <period> for <segment>") | |

## 2. Measurement approach
| Step | Plan |
|---|---|
| Historical patterns reviewed (frequency vs impact/counter metrics) | |
| Lift test for added messages / higher frequency (sample size and length via incrementality template) | |
| Monitoring cadence for the dashboard | |
| Longitudinal holdout? (only if success is long-horizon and you have scale; note the LTV cost) | |
| Holdout duration (longer than acquisition tests, to catch fatigue) | |

## 3. Dashboard: one per channel
Impact metric must ladder to a North Star. Counter metrics come from the constellation (unsubscribe rate, notification opt-out rate, churn, downgrades, lower response rate, open rate).

**<Channel> dashboard**
| Frequency (per period) | Impact metric: <e.g. cumulative WAUs> | Δ vs previous level | Counter metric: <e.g. cumulative unsubscribes> | Δ vs previous level | Inflection? |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| **Threshold selected** | | | | | |

Inflection reading: impact gains shrinking sharply = diminishing returns. Counter metric jumping disproportionately (e.g. +5% then +25%) = negative impact. Set the threshold at the last level before either.

## 4. Operationalize
**Channel ceiling:** ___ per ___ for segment ___.

| Campaign | Optimal frequency (from data) | Impact at optimal frequency | Priority for slots |
|---|---|---|---|
| | | | |

Slot plan for the period (fill up to the ceiling by impact): ___

---

## Reference: Duolingo (course worksheet, illustrative)
| Factor | Notes |
|---|---|
| Natural usage frequency | Users feel the "not knowing a language" problem relatively infrequently (monthly+), but solving it needs daily or weekly exposure |
| Core brand principles | Teacher-student relationship; some leeway for more frequent reminders to reach the product's objective |
| Channel | Push can be sent more often than email |
| Communication type | Lesson reminders are critical to habit loops. Prioritize them, balanced with other notifications. |
| Competitive benchmarks | Speakly and Mondly communicate on a daily/weekly cadence |

| Frequency | Email cum. WAUs | Email cum. unsubscribes | Push cum. WAUs | Push cum. opt-outs |
|---|---|---|---|---|
| 1 | 4,320 | 203 | 8,329 | 109 |
| 2 | 6,051 | 325 | 8,421 | 352 |
| 3 | 7,231 | 472 | 8,037 | 684 |
| 4 | 6,492 | 983 | 6,902 | 856 |
| **Threshold** | **3 per week** | | **1 per day** | |

Tock reference (marketing email, high-frequency segment): hypothesis ≤1 per week; validated 3 per week for 1–2 bookings/week users; campaign optima holiday 1, winery launch 2, feature messaging 3.
