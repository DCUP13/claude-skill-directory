# Step 1: Determine the potential upside of measuring incrementality
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Products don't all benefit equally from incrementality. Check before investing.
- Two steps: (1) **evaluate your strategy and channel mix** qualitatively; (2) **estimate the upside** from the gap between **last-click and first-click** conversions, weighted by each channel's share of spend.
- Owned-channel lifecycle strategies (Duolingo) gain more from **marginal performance** than from incrementality. Paid-heavy lifecycle (ServiceTitan) gains from incrementality.
- Biggest upside: a **diverse channel portfolio** (online and offline, clicks and views) plus a **high-touch journey**.
- The click-based estimate **underestimates** view-based channels (TikTok, Snap, YouTube).

## Key concepts & definitions
| Term | Definition |
|---|---|
| Diverse channel portfolio | A mix of online (social, email) and offline (podcast, print, TV) channels with different measurability and impact metrics (clicks vs views) |
| High-touch journey | Many touchpoints across channels before acquisition or engagement (worksheet threshold: more than 5) |
| Delta % (absolute) | `ABS(last-click conversions ÷ first-click conversions − 1)` for a channel |
| % potential spend improvement | `Delta % × channel % of spend`. The share of total spend that could be reallocated for that channel. |
| Active vs passive engagement | Does the average user click (active) or only view (passive)? Passive means click-based estimates understate incrementality. |

## Framework / process

### 1a. Qualitative check (worksheet "Qualitative Indicators", Yes/No)
| Indicator | Question | Pro-measurement answer |
|---|---|---|
| Diverse channel portfolio | Does your strategy combine online and offline channels? | Yes |
| High-touch journey | Does the customer journey use more than 5 touchpoints before acquisition or engagement? | Yes |
| Strategy and usage of paid channels | Are you focused primarily or exclusively on owned lifecycle channels? | No (if Yes, consider marginal-performance instead) |

Lifecycle note: the upside depends on the touchpoint mix. Owned channels (email, push) have high setup cost and low variable cost, so learnings reallocate effort rather than save money.

### 1b. Quantitative estimate (click-based channels)
1. Get **last-touch** and **first-touch** conversions per channel from your own path data: product analytics (first-touch `$initial_*` properties vs last-touch), the CRM, the data warehouse, or an MTA tool. Ad platforms can also report their own first-click views. The course used GA's Model Comparison Tool, but GA4 removed first-click attribution in 2023. To capture first touch yourself, see the attribution skill (Pillar B, first-party tracking).
2. Per channel: `Delta % = ABS(Last ÷ First − 1)`.
3. Per channel: `% Potential Spend Improvement = Delta % × % of growth marketing spend`.
4. Rank channels by % potential spend improvement. Test the largest first. A high delta on a tiny-spend channel is low priority.
5. Check that the dollars you could optimize outweigh the cost (money, resources, time) of measuring.
6. For each channel, ask: *is engagement active or passive?* For passive (view-based) channels, treat the estimate as a floor.

Why last vs first: they represent opposite philosophies. Last click favors click-through-and-convert channels; first click overcounts discovery and view channels. **The gap is the total investment that could be reallocated away from either extreme.**

## Worked example(s)
**ServiceTitan** (plumbing/HVAC software) uses paid channels for acquisition *and* lifecycle (display ads promoting new products to existing customers). High upside: efficiency gains mean real cost savings.

**Duolingo** relies on owned email and push for lifecycle. Lower upside from incrementality. Use marginal performance to find when more messages turn into diminishing or negative returns.

**Splitwise** has few touchpoints on digital, click-based channels that are easy to measure. Little upside.
**Everlane** has offline and view-based channels and a long consideration cycle with many touchpoints. Large upside.

**Hypothetical portfolio (course):** display had a first-vs-last delta above 15% but a low share of spend, so it isn't the first test. Paid social and paid search together represented **10% of potential spend improvement**, so test them first.

**Course worksheet example (illustrative data)**
| Channel | Last interaction | First interaction | Delta % (abs) | % Spend | % Potential spend improvement | Measure? |
|---|---|---|---|---|---|---|
| Search/SEM non-brand | 41,000 | 30,421 | 34.8% | 14% | 4.9% | Yes |
| Facebook | 83,400 | 75,304 | 10.8% | 21% | 2.3% | No |
| Instagram | 65,213 | 54,558 | 19.5% | 17% | 3.3% | Yes |
| YouTube | 43,104 | 41,830 | 3.0% | 21% | 0.6% | No |
| TV | 150,328 | 180,932 | 16.9% | 27% | 4.6% | Yes |

## Common pitfalls
- Launching a program without checking that potential savings exceed measurement cost.
- Prioritizing by delta alone and ignoring share of spend.
- Trusting the click-based estimate for view-based channels. It undervalues them.
- Building an incrementality program for an owned-channel-only lifecycle strategy, where marginal performance is the better tool.

## Apply it: checklist / questions to ask
- Online and offline mix? More than 5 touchpoints? Mostly owned lifecycle channels? (Ask the user. Answer Yes/No.)
- Can the user export last-click and first-click conversions by channel, and % of spend per channel? If not, ask for them. Don't estimate.
- Which channels are passive/view-based?
- Fill the "Potential Upside" section of `templates/incrementality-program.md` and mark which channels to measure.
