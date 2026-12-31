# Acquisition: measuring marginal performance
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Reuse the **accuracy vs effort** framework from incrementality. The same method may sit in a different spot for marginal performance.
- Four approaches: **platform forecast tools** (easy, often accurate; the go-to when available), **high-level regression** (about as accurate as geo tests with less effort), **geographic lift tests** (very accurate, high effort), **live testing** (accurate but risky).
- Regression: plot spend (x) vs result (y), fit a trend, and read whether you're in increasing, diminishing or negative returns. Watch for five confounding shapes: **outliers, cliffs, columns, blending, clouds**.
- Prefer holdout-based tests over live testing whenever possible.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Platform forecast tools | Built-in spend/bid forecasters: Facebook Estimated Daily Results, Google bid simulators, campaign drafts and experiments |
| High-level regression | Trend line through historical input (spend, impressions, clicks, normalized for seasonality) vs output (conversions, revenue) at the finest grain available |
| Geographic (matched market) lift test | Change spend in test markets vs control markets matched on ICP traits and penetration |
| Live testing | Change investment for the whole audience with no holdout; revert if the result doesn't justify it |

## Framework / process

### Method comparison
| Method | Accuracy | Effort | Benefits | Drawbacks |
|---|---|---|---|---|
| **Platform forecast tools** | Can be very accurate (varies by platform and history) | Very low | Easy, generally reliable. Produces a scenario table quickly. **Use first when available.** | Depends on the platform offering it. Many channels don't. |
| **High-level regression** | Often as accurate as geo tests | Lower than geo | Low opportunity cost (uses existing data). Faster than holdouts. Specific to your product and strategy. | History is a poor guide for early-S-curve or non-linear channels. Needs a strong hypothesis about future change. Seasonality and competition shifts. Needs lots of data. **Needs spend variability** (flat $500/day gives no trend). |
| **Geographic lift test** | Very accurate | High | More current than history after channel, competition or customer shifts. Works for TV, radio, OOH. | Long timeline, so not frequent. Opportunity cost of shifting spend. Hard to read for low-measurability channels. Directional only when decreasing spend. Needs significant scale. |
| **Live testing** | Accurate (real-time, full base) | Low setup | Up to date. No test setup; just change and monitor. | You experiment on **everyone**. Losses if you cut a channel that was working, or waste if you scale into diminishing returns. |

Choosing: platform tool if it exists → else regression (if history has spend variability) → else geo lift test (for less measurable channels or cloud/column data) → live testing only on paid channels where the step change won't be prohibitively costly, or when time-crunched.

### Running a high-level regression
1. X-axis: historical spend per period (choose the **finest grain** possible: daily → weekly → monthly), normalized for seasonality. Impressions or clicks also work.
2. Y-axis: result attributed to that period's spend (conversions or revenue, incrementality-adjusted where possible).
3. Scatter plot → linear regression or line of best fit (Excel is fine). Complex modeling belongs to data science.
4. Read the shape of net return vs bid (or bid equivalent): **increasing**, **diminishing**, or **negative** returns.
5. Diagnose confounding shapes:

| Shape | Looks like | Takeaway / fix |
|---|---|---|
| Outliers | A cluster above an otherwise clean trend | Remove them for separate analysis; rerun |
| Cliff | Low-volume test bids, dead space, then a trend at much higher bids | The channel's **spend floor** is higher. Rerun from the cliff edge. |
| Columns | All points in a narrow bid range | Not enough spend range. Use another method or manually vary spend. |
| Blending | Two or more distinct trends mixed | Data too aggregated (common with search). Split by channel or strategy level and rerun at finer grain. |
| Cloud | Widely scattered points | Not enough data at this grain. Aggregate up (daily → weekly) and rerun. |

### Running a geographic lift test for marginal returns
1. Choose market pairs matched on ICP traits and current customer penetration (see incrementality lesson 03).
2. Change spend in test markets (up, or down if the hypothesis concerns current spend) and hold control markets constant.
3. Compare performance in the aftermath and adjust investment across geographies.

## Worked example(s)
- **Stripe billboards (OOH):** three pairs of DMAs with similar customer penetration. Increase billboard spend in two, hold the third constant, compare, then set OOH investment across geos. To test current-spend efficiency, decrease instead.
- **Shopify live test risk:** cutting LinkedIn ads and finding it was working loses customers and revenue. Raising Facebook spend into diminishing or negative returns wastes budget that could have gone elsewhere.
- **Monday.com** (lesson 01) used −10% / +10% cost-per scenarios, the kind of table platform forecast tools produce.

## Common pitfalls
- Building a custom analysis when a platform forecaster exists.
- Running regression on flat-spend history (columns) or over-aggregated data (blending).
- Trusting historical trends for early-S-curve or newly changed channels.
- Live testing big swings on your entire audience.
- Treating decrease-spend geo tests as more than directional.

## Apply it: checklist / questions to ask
- Per channel: does the platform offer a forecaster? (Ask which platforms.)
- Is there historical spend variability at daily/weekly grain? How much history? (Ask for the data.)
- Can the channel be geo-targeted, and is there scale for matched markets?
- How much risk can the business absorb for live tests?
- Per lever, record the method and rationale (main benefit sought; how trade-offs are mitigated) in `templates/acquisition-marginal-returns.md`.
