# Paid Opportunity Analysis: <company>

Based on the "Paid Opportunity Analysis", "Optimization Comparisons" and "Incrementality Reference Assumptions" tabs of the Reforge Strategy and Optimization template. All inputs come from the user's data. If a value is missing, ask; use the reference ranges or the 2× heuristic only when the user agrees, and label it as an assumption in the output.

## Step 1: Set threshold
| Value metric | Target | Source of target (investment thesis / finance) | Thesis focus (profitability → marginal incremental; growth → incremental) |
|---|---|---|---|
| | | | |

## Step 2: Gather the data
Use cumulative values per lever. Split levers as finely as data stays significant and behavior similar.

| Lever | CAC | LTV | LTV:CAC | % incremental (source) | CAC −10% | LTV −10% | CAC +10% | LTV +10% | Marginal source (measured / 2× heuristic) |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |
| **Total** | Σ | Σ | ΣLTV/ΣCAC | Σincr.LTV/ΣLTV | Σ | Σ | Σ | Σ | |

## Step 3: Analyze incremental marginal opportunity
Formulas:
- Incremental LTV = LTV × % incremental
- Incremental LTV:CAC = Incremental LTV ÷ CAC
- Incremental LTV −10% = LTV(−10%) × % incremental
- Marginal incremental LTV:CAC = (Incremental LTV − Incremental LTV −10%) ÷ (CAC − CAC −10%)
- (Optional, for the increase side) Marginal incremental +10% = (Incr. LTV +10% − Incr. LTV) ÷ (CAC +10% − CAC)

| Lever | CAC | Incremental LTV | Incremental LTV:CAC | CAC −10% | Incremental LTV −10% | Marginal incremental LTV:CAC |
|---|---|---|---|---|---|---|
| | | | | | | |
| **Total** | | | | | | |

Sanity checks (must pass before Step 4; if not, revisit marginal measurement):
- [ ] Marginal incremental < incremental (average) for each lever.
- [ ] Marginal incremental for +10% < marginal incremental for −10%.

## Step 4: Adjust spend and iterate
Rule: deciding metric (marginal incremental, or incremental for growth theses) < target → Decrease; > target → Increase; ≈ target → Flat. New values use the −10% or +10% columns.

| Lever | Deciding metric | Decision | New CAC | New LTV | New incremental LTV | New incremental LTV:CAC | Edge case? (non-linear / competitive / planned optimization) |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| **Total** | | | | | | | |

## Optimization comparison (optional, shows the value of the method)
Value generated = (incremental) LTV − CAC.
| Scenario | Baseline value | Post-optimization value | Improvement | vs. scenario 1 (incremental-adjusted) |
|---|---|---|---|---|
| 1. Reallocate on averages (LTV − CAC; adjust improvement × portfolio % incremental) | | | | n/a |
| 2. Reallocate on incremental LTV:CAC | | | | |
| 3. Reallocate on marginal incremental | | | | |

## Recommendations
- Spend moves this cycle (in small increments) and expected portfolio value metric:
- Levers to re-analyze at a finer grain / strategy to revisit (targeting, value props, keywords):
- Budget implications (cascade by marginal performance if budget-constrained; case for more budget; unpaid/owned or new-channel exploration if cutting broadly):
- Assumptions used (reference ranges, 2× heuristic) and how to replace them with measurement (`incrementality`, `marginal-performance`):
- Next review date:

---

## Reference: Incrementality reference assumptions (course workbook)
Starting-point hypotheses only; pick a % within the range and test. Actual values depend on business model, audience, etc.
| Touchpoint | % incremental (click-through) | % incremental (view-through) | Rationale |
|---|---|---|---|
| Display & paid social acquisition (Facebook, Instagram, TikTok, Twitter, Snap) | 70–100% | 5–30% | Click-based acquisition touchpoints measure incrementality reliably |
| Display & paid social remarketing | 10–30% | 0–10% | Users who engaged/purchased already have latent intent |
| Organic social | 50–90% | n/a | Followers are likely loyalists already |
| SEO | 10–90% | n/a | Emerging brands higher; established brands get more brand queries |
| Search/SEM brand | 2–20% | n/a | Searchers were already exposed via other touchpoints |
| Search/SEM non-brand & Google product ads | 70–90% | n/a | Like the upper end of non-brand SEO |
| OTT (Hulu, Roku, ...) | Rare; varies (custom URLs, QR codes) | 2–20% | Less precise targeting |
| Email | 10–90% | n/a | Depends on messaging frequency |
| Audio ads / podcasts | 50–70% | 5–30% | Based on Chartable attribution studies |

Marginal heuristic if unmeasured: marginal ≈ 2× average performance (avg CAC $70 → ~$140 for the last 10% of spend).

## Reference: Net-a-Porter worked example (threshold LTV:CAC 3.0)
| Lever | CAC | LTV | %incr | CAC −10% | LTV −10% | CAC +10% | LTV +10% | Incr LTV | Incr LTV:CAC | Incr LTV −10% | Marg. incr. | Decision | New incr LTV:CAC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SEM Brand | 6000 | 180000 | 0.11 | 5400 | 176400 | 6600 | 181800 | 19800 | 3.30 | 19404 | 0.66 | Decrease | 3.59 |
| SEM Non-Brand (Cashmere) | 2000 | 8300 | 0.74 | 1800 | 8051 | 2200 | 8715 | 6142 | 3.07 | 5957.74 | 0.92 | Decrease | 3.31 |
| SEM Non-Brand (All Others) | 15000 | 35000 | 0.60 | 13500 | 32550 | 16500 | 37100 | 21000 | 1.40 | 19530 | 0.98 | Decrease | 1.45 |
| Paid Social (Facebook) | 5000 | 30000 | 0.85 | 4500 | 27600 | 5500 | 31500 | 25500 | 5.10 | 23460 | 4.08 | Increase | 4.87 |
| Paid Social (YouTube) | 5000 | 21000 | 0.90 | 4500 | 19110 | 5500 | 22722 | 18900 | 3.78 | 17199 | 3.40 | Increase | 3.72 |
| Programmatic Display | 3000 | 20000 | 0.40 | 2700 | 19400 | 3300 | 20800 | 8000 | 2.67 | 7760 | 0.80 | Decrease | 2.87 |
| Total | 36000 | 294300 | 0.34 | 32400 | 283111 | 39600 | 302637 | 99342 | 2.76 | 93310.74 | 1.68 | | 2.90 |

Scenarios: (1) averages: 258,300 → 261,487 (+3,187; ≈ +1,076 incremental); (2) incremental: 63,342 → 64,815 (+1,473, +37% vs. 1); (3) full analysis: 63,342 → 65,477 (+2,135, +98% vs. 1).
