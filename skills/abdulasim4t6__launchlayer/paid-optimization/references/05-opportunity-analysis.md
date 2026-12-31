# Paid opportunity analysis: incrementality + marginal returns
> Based on the Reforge Growth Marketing program, Module 4: Strategy and Optimization.
## TL;DR
- Opportunity analysis forecasts whether a lever will perform better, worse, or the same after a reallocation, using incremental and marginal performance instead of averages.
- Four steps: (1) set the threshold, (2) gather data (baseline, % incremental, marginal returns at ±10% spend), (3) analyze opportunity in two layers (incrementality, then marginal), (4) adjust spend and iterate.
- Profitability-focused thesis → decide on the **marginal incremental** value metric; growth-at-all-costs thesis → decide on the **incremental** (average) value metric.
- Decision rule: marginal incremental LTV:CAC on the last 10% of spend below target → decrease; above target → increase.
- In the Net-a-Porter example, average-based reallocation adds about $1K of truly incremental value; the full analysis adds about 98% more than that.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Baseline performance | Reported (platform/attributed) CAC, LTV, and value metric per lever. Cumulative values per lever. |
| % incremental multiplier | Share of a lever's reported results that are truly incremental (from tests/models, or reference ranges). |
| Incremental LTV | LTV × % incremental. Adjusts attributed value; doesn't imply lower-quality users. |
| Incremental LTV:CAC | Incremental LTV ÷ CAC. Where average performance would land after a bid change. |
| Marginal incremental LTV:CAC (−10%) | (Incremental LTV − Incremental LTV at −10% spend) ÷ (CAC − CAC at −10% spend). Profitability of the last 10% of customers. |
| Marginal returns heuristic | If you can't measure marginal performance, assume marginal cost ≈ 2× average (avg CAC $70 → last 10% of spend ≈ $140). |

## Framework / process
Fixed-budget mindset warning (Mark Fisk): don't ask for a budget and squeeze it; start from the objective and the investment needed to reach it.

### Step 1: Set the threshold
- Choose the value metric (LTV:CAC, payback period, ...) and its target, with finance, product, and executive leadership. Derive the target from the investment thesis (lesson 04).

### Step 2: Gather the data
1. **List levers** at the finest granularity that is still statistically significant and behaviorally similar (e.g. split SEM non-brand "Cashmere" from other non-brand; split paid social into Facebook and YouTube; further by objective, ad set, campaign if data allows).
2. **Baseline**: cumulative CAC, cumulative LTV, LTV:CAC per lever (or per customer/order by dividing by volume).
3. **% incremental** per lever: from incrementality tests/models (`incrementality`). Value of testing varies: Splitwise (few digital touchpoints) benefits less than Everlane (diverse levers). If you lack scale, use the incrementality reference table (see template).
4. **Marginal returns**: forecast CAC and LTV at −10% and +10% spend per lever, from your measurement method (`marginal-performance`), or use the 2× heuristic.

### Step 3: Analyze the opportunity (two layers)
**Layer 1: incrementality**
- Incremental LTV = LTV × % incremental; Incremental LTV:CAC = Incremental LTV ÷ CAC.
- Gives the lever's unique contribution relative to the rest of the portfolio.

**Layer 2: marginal returns**
- Incremental LTV at −10% = LTV(−10%) × % incremental.
- Marginal incremental LTV:CAC = ΔIncremental LTV ÷ ΔCAC between baseline and −10%.

**Which metric decides?**
| Thesis | Decide on |
|---|---|
| Profitability: every customer should be acquired profitably | Marginal incremental value metric for a ±10% bid change |
| Growth at all costs: OK to acquire some users unprofitably if the average is on target | Incremental value metric for a ±10% bid change |

**Sanity checks before acting**
1. The marginal incremental metric should almost always be less efficient than the incremental (average) metric. If not, revisit the marginal analysis or measurement approach.
2. Marginal incremental for a spend **increase** should almost always be less efficient than for a **decrease** (media gets more expensive as you buy more).

### Step 4: Adjust spend and iterate
1. Marginal incremental (last 10%) < target → decrease spend (improves performance). > target → increase spend (still meets target).
2. Forecast new CAC, LTV, incremental LTV, incremental LTV:CAC per lever and for the portfolio, using the −10% or +10% columns.
3. For levers being cut, also re-run the analysis at a finer grain and revisit strategy (targeting, value props, keywords).
4. Move in small increments (Mark: small steps toward objectives rather than one big sweep), observe, repeat.
5. Optional segmentation: by use case (different LTV:CAC targets per use case) or by market for marketplaces (RaiseMe: new/emerging markets had different targets).

### Edge cases where you deviate
| Case | Why |
|---|---|
| Non-linear channels (e.g. non-brand search) | Spend changes can move page position and erode performance beyond the forecast; have a hypothesis about the spend that maintains position. |
| Competitive opportunity cost | Cutting may cede ground to a competitor; may invest below target (Guru paying a premium for presence on G2). |
| Strong conviction in optimization | Planned targeting, creative, messaging improvements are expected to lift performance. |

### Using the output for budgeting
- If every lever could take more spend but budget is fixed: allocate to the highest-performing levers first and cascade down by marginal performance (instead of 10% steps); use the analysis to argue for more budget.
- If performance improves by cutting across levers: explore unpaid/owned levers, scaling new channels (`channel-scaling`), audience or messaging tests.

## Worked example(s)
**Net-a-Porter** (threshold LTV:CAC 3.0; segmented CAC by category; profitability thesis → marginal incremental)

| Lever | CAC | LTV | LTV:CAC | % incr. | Incr. LTV:CAC | Marginal incr. (−10%) | Decision |
|---|---|---|---|---|---|---|---|
| SEM Brand | 6,000 | 180,000 | 30.0 | 11% | 3.30 | 0.66 | Decrease |
| SEM Non-Brand (Cashmere) | 2,000 | 8,300 | 4.15 | 74% | 3.07 | 0.92 | Decrease |
| SEM Non-Brand (All Others) | 15,000 | 35,000 | 2.33 | 60% | 1.40 | 0.98 | Decrease |
| Paid Social (Facebook) | 5,000 | 30,000 | 6.0 | 85% | 5.10 | 4.08 | Increase |
| Paid Social (YouTube) | 5,000 | 21,000 | 4.2 | 90% | 3.78 | 3.40 | Increase |
| Programmatic Display | 3,000 | 20,000 | 6.67 | 40% | 2.67 | 0.80 | Decrease |
| **Portfolio** | 36,000 | 294,300 | 8.2 | 34% | 2.76 | 1.68 | New incr. LTV:CAC 2.90 |

Averages alone would have said "increase everything except SEM non-brand (all others)".

**Scenario comparison (Optimization Comparisons tab; value = (incremental) LTV − CAC)**
| Scenario | Baseline value | After | Improvement |
|---|---|---|---|
| 1. Reallocate on averages | $258,300 | $261,487 | $3,187 reported; ≈ $1,076 after adjusting by portfolio % incremental |
| 2. Reallocate on incrementality only | $63,342 | $64,815 | $1,473 → +37% vs. scenario 1 |
| 3. Full opportunity analysis (marginal incremental) | $63,342 | $65,477 | $2,135 → +98% vs. scenario 1 |

## Common pitfalls
- Reallocating on averages/high-level percentages; overstates each lever's value and hides redundancy (Brittany Bingham).
- Skipping incrementality (brand search looks like 30:1 but is ~3.3 incremental and 0.66 at the margin).
- Lever granularity too coarse (hides winners) or too fine (not significant).
- Marginal metrics more efficient than averages: a measurement error, not an opportunity.
- One big reallocation instead of small increments.
- Applying the rule blindly to non-linear or competitive channels.

## Apply it: checklist / questions to ask
- What value metric and target does finance agree on? Profitability or growth thesis?
- Which levers, at what granularity, with what volumes?
- Per lever: cumulative CAC and LTV, % incremental (measured or reference range), CAC/LTV at ±10% spend (measured or 2× heuristic)?
- Do the two sanity checks pass?
- Any non-linear, competitive, or about-to-be-optimized levers?
- Is budget fixed? If so, cascade allocation by marginal performance.
