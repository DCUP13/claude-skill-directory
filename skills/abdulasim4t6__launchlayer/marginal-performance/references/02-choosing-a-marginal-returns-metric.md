# Acquisition: choosing the marginal returns metric
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Paid-channel marginal returns can be judged on three metrics: **total revenue**, **net return ($)**, or **net return %**.
- The right one follows your **investment thesis archetype** (from prioritize-invest): monolithic & mature → **net return %**; growth seekers → **total revenue**; with financial flexibility → **net return $**.
- The metric choice changes the decision. In the Bloomscape example each metric picks a different bid level.
- Net return % leaves money on the table; total revenue can fund unprofitable spend; **net return $ is the default** when you can choose. Push back on financial constraints that don't fit the business.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Return rate (financial) | Share of revenue kept after cost of product and other expenses (e.g. 30%). *Not* the product-return or exchange rate. |
| Total revenue | AOV × conversions |
| Net return ($) | Return rate × revenue − media cost (profit after media, product and other costs) |
| Net return % | Net return ÷ total revenue |
| Investment thesis archetypes | **Monolithic & mature**: profitability and predictability, marketing sometimes a cost center. **Growth seekers**: revenue growth at all costs. **Learning & emerging**: revenue growth with an eye on profitability. |

## Framework / process
1. **Restate the archetype** and goals (from the investment thesis). Ask if unknown.
2. **Select the metric:**

| Choose | When | Typical archetype | Decision rule across scenarios |
|---|---|---|---|
| Net return % | Managing cash flow; showing expense discipline; predictability when revenue per conversion varies wildly | Monolithic & mature | Pick the scenario with the **highest net return %** |
| Total revenue | Racing to be first to market; big bets on future monetization; need viral coefficients going | Growth seekers | Pick the **highest conversion value with net return ≥ 0** |
| Net return $ | You have financial flexibility | Default / learning & emerging with flexibility | Pick the **highest net return $** |

3. **Build the scenario table** for each channel from forecast tools (bid changes from −50% to +300%): expected clicks, media cost (clicks × CPC), impressions, conversions.
4. **Layer in your assumptions** (AOV, return rate) and compute per scenario:
   - `Total revenue = AOV × conversions`
   - `Net return $ = return rate × total revenue − media cost`
   - `Net return % = net return $ ÷ total revenue`
5. **Apply the decision rule** for the chosen metric. If the optimum is at the edge of the range (e.g. −50%), test further in that direction.
6. **Document** the metric and the rationale tied to the investment thesis and trade-offs. Push back if finance's constraint is wrong for the business.

## Worked example(s)
**Bloomscape (online plant store), non-brand search.** Assumptions: return rate 30%, AOV $200. Bid scenarios from Google's forecasting tools, from −50% to +300%.
| Optimize for | Pick | Course result |
|---|---|---|
| Net return % | −50% bid | ~24% net return. Might test lower still. |
| Total revenue (net return ≥ 0) | +200% to +300% bid | Course cites $37.6K and $39.8K for these scenarios |
| Net return $ | +10% bid | $3,770 net return |

Comparison: net return $ produced **72% more net return dollars** than the net return % choice, and **$4,100 more net return** than revenue maximization.

**SurveyMonkey** optimized on **net return %** because revenue per converted user varied widely by product or subscription and by firmographics such as market.

Mark Fisk: great growth marketers evaluate these trade-offs and push back on financial constraints when a different approach would serve the company better.

## Common pitfalls
- Not forming a view on the metric. Each choice leads to a very different investment level.
- Confusing financial return rate with product returns.
- Optimizing net return % by default and leaving profit on the table.
- Maximizing revenue with no net return ≥ 0 floor.
- Accepting finance constraints without testing whether they fit the business.

## Apply it: checklist / questions to ask
- Which archetype is the business: monolithic & mature, growth seeker, or learning & emerging? (Ask or pull from prioritize-invest.)
- What are AOV (or first-term ACV) and the financial return rate? (Ask. Don't assume.)
- Is revenue per conversion highly variable (which argues for net return %)?
- Are there cash-flow or market-timing pressures?
- Record the metric and rationale in "Acquisition: Selected marginal performance metric" in `templates/acquisition-marginal-returns.md`.
