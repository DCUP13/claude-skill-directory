# Incrementality Measurement Program: <Product name>
> Based on the "Incrementality" tab of the Reforge Module 3 Metrics and Measurement Template (upside calculator, method selection, lift-test sample size, refresh checklist), plus the target-adjustment step from the operationalize lesson. Every number comes from the user's data. If a value is missing, ask for it; don't estimate it.

## 1. Potential upside of measuring incrementality

### 1a. Qualitative indicators
| Indicator | Question | Yes/No |
|---|---|---|
| Diverse channel portfolio | Does your strategy leverage a combination of online and offline channels? | |
| High-touch journey | Does your customer journey leverage >5 different touchpoints with the customer prior to the point of acquisition or engagement? | |
| Strategy and usage of paid channels | Are you focused primarily or exclusively on owned lifecycle channels? | |

Reading: Yes / Yes / No means strong upside. If the third answer is Yes (owned-only lifecycle), prefer **marginal-performance** (frequency guardrails) over an incrementality program.

### 1b. Upside calculator (click-based channels)
Data source: last- and first-touch conversions per channel from your own path data (product analytics `$initial_*` vs last touch, CRM, warehouse, MTA tool, or ad-platform first-click views). GA4's UI no longer offers first-click attribution (removed in 2023).

Formulas (worksheet):
- `Delta % (absolute) = ABS(Last Interaction ÷ First Interaction − 1)`, in sheet form `=IFERROR(ABS((F/G)-1),"")`
- `% Potential Spend Improvement = Delta % × % Spend`, in sheet form `=H*I`

| Channel | Last interaction conv. | First interaction conv. | Delta % (abs) | % Spend | % Potential spend improvement | Active or passive engagement? | Measure incrementality? |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| **Total** | Σ | Σ | | 100% | Σ | | |

Prioritize by % potential spend improvement, not by delta. For passive (view-based) channels, the estimate is a floor.

## 2. Measurement method per lever
Choose the most accurate method you can resource (accuracy vs effort). Lift-test preference: platform audience holdout → creative/PSA lift → geographic (matched market). Pulse test only if a parallel split is impossible. Ad hoc (survey, vanity URL, promo code) for webinars, events, influencers, sponsorships, and early channels.

| Marketing lever (channel, tactic, touchpoint) | Measurement method | Rationale (benefit sought; how drawbacks are mitigated) |
|---|---|---|
| | | |

Geo-test pairing notes (if used): ICP traits matched on ___; customer penetration per market ___; number of pairs ___.
Survey baseline (if used): include decoy channel options; baseline false-response rate ___%.

## 3. Lift tests: sample size and test length
| Lift-test lever | P-value | Statistical power | Baseline (% incremental) | MDE | Sample size (per variation, from calculator) | Total sample needed (= sample × 2) | Volume of traffic (per day) | Test length (days) (= total ÷ volume) |
|---|---|---|---|---|---|---|---|---|
| | 0.05 | 0.80 | | 0.05 | | | | |
| | 0.05 | 0.80 | | 0.05 | | | | |

Worksheet formulas: `Total = J*2`, `Test length = IFERROR(K/L,"")`.

**Sample size formula** (the logic of Evan Miller's calculator, which the course recommends; it reproduces the course figures):
```
p   = baseline % incremental        d  = MDE (absolute, e.g. 0.05)
p2  = p − d
z_a = z(1 − α/2)  = 1.96 for α = 0.05
z_b = z(power)    = 0.8416 for power = 0.80
n per variation = ( z_a·√(2·p·(1−p)) + z_b·√(p·(1−p) + p2·(1−p2)) )² ÷ d²
```
Check values (α 0.05, power 0.80, MDE 0.05): baseline 0.70 → 1,335 · 0.80 → 1,030 · 0.85 → 831 · 0.60 → 1,514.

If test length > decision window: raise daily spend/volume, take a directional read, pick a smaller-sample test, or use qualitative methods. Don't launch a test you can't finish.

## 4. Operationalize: adjust channel targets
`Multiplier = incremental conversions ÷ channel-reported conversions`
`Adjusted target CPA (on channel's reporting basis) = true target CPA × multiplier`

| Channel | Reporting basis (last/first click) | Reported conv. | Incremental conv. (test) | Multiplier | Current CPA target | Adjusted CPA target |
|---|---|---|---|---|---|---|
| | | | | | | |

## 5. Refresh cadence checklist (per lever)
| Factor | Question | Answer |
|---|---|---|
| Rule of thumb | Has it been more than 1 year since you last estimated incrementality for this lever? | |
| Changes since last estimate | Have you changed any of: 1) spend, 2) media mix, 3) target audience, 4) growth model loops? (Refresh if lever % spend moved >10% or journey touchpoints changed >25%; also new competitor, alternatives or policy such as iOS 14.5) | |
| Spend or performance | Does this lever make up more than 20% of your growth marketing spend? (If yes, test at least quarterly.) Is its profitability questionable? | |
| Certainty or position | Is this lever views-based? Is it one of the middle touchpoints in a multi-touch conversion journey? | |
| Opportunity cost | What % of total conversions do you risk losing by running an additional holdout group at this time? | |
| **Decision** | Refresh now / at next check-in on <date> | |

---

## Reference example (course worksheet, all data illustrative)
| Channel | Last | First | Delta % | % Spend | % Potential improvement | Measure? |
|---|---|---|---|---|---|---|
| Search/SEM non-brand | 41,000 | 30,421 | 34.8% | 14% | 4.9% | Yes |
| Facebook | 83,400 | 75,304 | 10.8% | 21% | 2.3% | No |
| Instagram | 65,213 | 54,558 | 19.5% | 17% | 3.3% | Yes |
| YouTube | 43,104 | 41,830 | 3.0% | 21% | 0.6% | No |
| TV | 150,328 | 180,932 | 16.9% | 27% | 4.6% | Yes |

| Lever | Method | Rationale | P | Power | Baseline | MDE | n/variation | Total | Volume/day | Days |
|---|---|---|---|---|---|---|---|---|---|---|
| Search/SEM non-brand | Platform holdout (Google) | Easy and accurate | 0.05 | 0.8 | 0.70 | 0.05 | 1,335 | 2,670 | 3,000 | 0.89 |
| Instagram | Platform holdout (Facebook) | Easy and accurate | 0.05 | 0.8 | 0.85 | 0.05 | 831 | 1,662 | 5,000 | 0.33 |
| TV | Geographic lift test | Offline; enough scale across geos | 0.05 | 0.8 | 0.60 | 0.05 | 1,514 | 3,028 | 10,000 | 0.30 |

Target adjustment example (course lesson): non-brand SEM 850/1,000 → ×0.85; programmatic display 550/1,000 → ×0.55; YouTube 900/1,000 → ×0.90.
