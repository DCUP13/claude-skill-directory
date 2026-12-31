# Acquisition Marginal Returns: <Product name>
> Based on the "Marginal Performance" tab (acquisition section) and the "Marginal Performance Monday.com" example of the Reforge Module 3 Metrics and Measurement Template. All inputs come from the user's data or forecast tools. Ask for anything missing.

## 1. Assumptions (from the user)
| Item | Value | Source |
|---|---|---|
| Investment thesis archetype (monolithic & mature / growth seeker / learning & emerging) | | |
| Financial return rate (share of revenue kept after product, commissions, other costs; not product returns) | | |
| AOV or first-term ACV | | |
| Revenue basis (incrementality-adjusted? multiplier source) | | |
| Period (week / month) | | |

## 2. Selected marginal performance metric
| Selected metric (Total Revenue, Net Return $, or Net Return %) | Rationale (archetype, cash-flow / predictability / speed needs, trade-offs accepted) |
|---|---|
| | |

Decision rules: **Net return %** → highest %. **Total revenue** → highest conversion value with net return ≥ 0. **Net return $** → highest net return $ (default when there's financial flexibility).

## 3. Measurement method per lever
| Marketing lever (channel, tactic, touchpoint) | Measurement method (platform forecast tool / high-level regression / geographic lift test / live test) | Rationale: main benefit sought | How trade-offs are mitigated |
|---|---|---|---|
| | | | |

Regression diagnostics (if used): grain ___; spend range ___; shape found (clean / outliers / cliff / columns / blending / cloud) → fix applied ___.

## 4. Scenario table: single channel, bid or spend scenarios (Bloomscape style)
Formulas: `Total revenue = AOV × conversions` · `Net return $ = return rate × total revenue − media cost` · `Net return % = net return $ ÷ total revenue` · `Media cost = clicks × CPC`

| Bid change | Impressions | Clicks | Media cost | Conversions | Total revenue | Net return $ | Net return % |
|---|---|---|---|---|---|---|---|
| −50% | | | | | | | |
| −10% | | | | | | | |
| 0% (current) | | | | | | | |
| +10% | | | | | | | |
| +50% | | | | | | | |
| +100% | | | | | | | |
| +200% | | | | | | | |
| +300% | | | | | | | |
| **Chosen scenario** (per selected metric) | | | | | | | |

If the chosen scenario sits at the edge of the range, plan a further test in that direction.

## 5. Portfolio table: −10% / baseline / +10% cost-per (Monday.com style)
Worksheet formulas, with return rate `r` (Monday.com used 1/3):
- `Gross return = Revenue − Spend`
- `Net return = Revenue × r − Spend`
- `−10% avg cost per = Avg cost per × 0.9` · `+10% = Avg cost per × 1.1` (spend and revenue per scenario come from forecast or test data)
- `Change in net return = Scenario net return ÷ Baseline net return − 1`
- Totals: `SUM` for spend, revenue and returns; `AVERAGE` for avg cost per; portfolio change = `SUM(scenario NR) ÷ SUM(baseline NR) − 1`

| Channel | Avg cost per | Spend | Revenue | Gross return | Net return | −10%: spend | −10%: revenue | −10%: net return (Δ%) | +10%: spend | +10%: revenue | +10%: net return (Δ%) | Adjustment (Decrease / Keep / Increase) | New spend | New revenue | New net return |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | | | | |
| **Average / Sum** | avg | Σ | Σ | Σ | Σ | Σ | Σ | Σ (Δ%) | Σ | Σ | Σ (Δ%) | | Σ | Σ | Σ (Δ% vs baseline) |

Adjustment rule: per channel, pick the scenario with the best value of the selected metric (here, net return), and carry its spend, revenue and net return into the "New" columns.

---

## Reference: Monday.com (course worksheet, r = 33%)
| Channel | Avg cost per | Spend | Revenue | Net return | −10% NR | +10% NR | Adjustment |
|---|---|---|---|---|---|---|---|
| SEM non-brand | 0.75 | 4,872 | 19,196 | 1,527 | 1,556 | 1,010 | Decrease |
| SEM brand | 0.15 | 2,385 | 10,184 | 1,010 | 1,228 | 839 | Decrease |
| Facebook | 8.05 | 4,215 | 17,528 | 1,628 | 1,280 | 1,897 | Increase |
| YouTube | 15.00 | 2,707 | 10,720 | 866 | 787 | 732 | Keep |
| LinkedIn | 32.00 | 1,844 | 6,132 | 200 | 356 | 105 | Decrease |
| Programmatic display | 0.87 | 2,171 | 8,793 | 760 | 603 | 821 | Increase |
| Direct mail | 8.00 | 1,000 | 3,219 | 73 | 330 | 42 | Decrease |
| **Total** | | 19,194 | 75,772 | 6,063 | 6,140 (+1.3%) | 5,447 (−10.2%) | New: spend 17,442, revenue 73,488, NR ≈7,054 (+16%) |

Bloomscape reference (non-brand search, r = 30%, AOV $200): net return % → −50% bid (~24%); total revenue → +200–300% bid; net return $ → +10% bid ($3,770), which is 72% more net return $ than the % choice and $4,100 more than revenue maximization.
