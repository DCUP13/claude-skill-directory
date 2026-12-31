# Constellation pitfalls: vanity metrics, correlation, and counter metrics
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Two pitfalls: (1) **vanity metrics**, inputs that don't drive the North Star or that inflate without creating value; (2) **unintended consequences**, where optimizing one metric hurts others.
- Inputs must have a **causal** or **highly correlated** relationship with their North Star. Proving causation is usually too costly, so aim for strong correlation, checked by **correlation analysis** (quantitative) or **qualitative research**.
- Correlation analysis has four possible outcomes: confirmation, low correlation, no standout metric, or correlation without causation. Each has a specific response.
- Guard against local optimization with **counter metrics**, which capture the externalities of optimizing a metric (quality vs quantity, short- vs long-term, cost).

## Key concepts & definitions
| Term | Definition |
|---|---|
| Vanity metric | An input metric that doesn't move the North Star, or that gets over-inflated without creating new value. |
| Causal relationship | The input directly causes the North Star to move. |
| Correlative relationship | When the input moves, the North Star tends to move too. |
| No relationship | Moving the input doesn't move the North Star. |
| Correlation coefficient | Output of correlation analysis, from −1 to 1. Higher absolute value (e.g. 0.85 or −0.85) means a stronger relationship. |
| Confounding variable | A hidden third variable that drives both the presumed input and the North Star. A symptom of a faulty input metric. |
| Local optimization | Improving one input while harming other inputs. |
| Counter metric | A counterbalance to a North Star or input metric that captures the externalities of optimizing it. |

## Framework / process

### A. Validate the input → North Star relationship
**Causal (ideal, usually prohibitive).** Gusto wanting to prove an email campaign *caused* recurring revenue would need a large tested population, nothing else changing, and long data collection to cancel out seasonality and market trends. That's rarely worth it for every lever.

**Correlative (next best, lower burden).** Gusto could run a **holdout test** on a subset of users. It won't isolate every variable, but it shows whether the email has an impact. More data means more confidence that the input likely drives the North Star. Correlation is not causation.

**Method 1: Correlation analysis (quantitative)**
1. Pull a time series for the North Star over a period.
2. Pull time series for each hypothesized input over the same period.
3. Run correlation in any analytics tool (Excel, R, …) to get a coefficient table.
4. Read the coefficients (−1 to 1, strength = absolute value) and act on the outcome:

| Outcome | What it means | What to do |
|---|---|---|
| Confirmed correlation | Input relates to the North Star | Keep it; keep re-validating. |
| Low correlation for all inputs | None of them moves the North Star | You need new input metrics. Return to hypotheses. |
| No standout | All inputs correlate about equally, so you can't prioritize | Correlate against a **closely related North Star**, often the same metric over a **longer time period** (works well for retention). |
| Correlation without causation | A confounder drives both | (1) Ask why a user would sign up for, pay for, or return to the product. (2) Identify how the product serves that purpose. (3) Test correlation between *those* variables and the North Star. |

**Method 2: Qualitative research** (for when data is too thin or a control group can't be built)
1. Identify your **most valuable customers** (ICP match).
2. Survey or interview them about the touchpoints before the North Star event (trial start, paid conversion, seat expansion…).
3. Look for patterns in behavior and feedback, form a hypothesis, then test and adjust over time.

### B. Avoid unintended consequences with counter metrics
Monitor potential over-optimization at the **lowest layer of KPI**, so problems surface before they hit the growth model.

| Unintended consequence | Counter-metric pattern | Example |
|---|---|---|
| Trading quality for quantity | Pair a volume metric with a quality or negative-response metric | Email click rate → **unsubscribe rate** (catches clickbait subject lines) |
| Short-term gain over long-term | Pair a short-window metric with a long-window one | 7-day conversion lift → **30-day conversion rate**. If 30-day is flat, conversion was only pulled forward. |
| Rising cost of optimizing | Track cost efficiency over time | All spend in one channel → **CAC** shows when saturation makes it stop paying |

Two questions that generate counter metrics for any North Star or input:
1. *What downsides could occur if I fully optimized this metric today?* (e.g. raise promo emails per user from 1 to 10; make every touchpoint push a purchase.)
2. *If I fully optimized this metric, what would change in my North Stars or growth outcomes by next week, next month, in several months?*

## Worked example(s)
- **Duolingo (low correlation).** More push notifications to dormant users didn't correlate with engagement. Back to the drawing board: maybe message type matters, or email works better for the same message.
- **LinkedIn Sales Navigator (no standout).** All inputs correlated similarly with WAU. Re-running against **day-30 retention** separated the impactful inputs.
- **Strava (correlation without causation).** "Local Legend" badge holders convert to Premium more. But Premium sells personal performance analytics (heart rate, effort, training plans). The real driver is investment in tracking one's own health, which also makes people work out enough to become Local Legends. Better candidate inputs: visits to the **Progress tab** and the **View Analysis** page. The strategy changes accordingly: weekly data recap emails, deep links to those pages, Premium promotion to heavy visitors.
- **SurveyMonkey (Brittany Bingham).** Proving mobile-app use causes higher retention/LTV was very hard because you can't cleanly withhold app adoption. This is a case for qualitative research.
- **Grain (early stage, qualitative).** ICP = "researchers" (teams with many meetings who revisit notes). Interview matching paying customers about pre-trial/pre-paid touchpoints. Hypothetical finding: they saw feature ads but signed up only after a **testimonial** ad. Form a hypothesis and test it.
- **Mayfair (D2C apparel, counter metrics).** North Star: dollars per customer, driven by promos and exclusive drops. Track **14- and 28-day retention** from campaigns to see whether promo buyers return at full price. Track **CAC** to see when piling into one channel saturates.
- B2B anti-patterns that trade quality for volume: clickbait gated white papers, marketing sweepstakes.
- Urgency tactics ("last chance", "today only") spike revenue briefly and can train customers to wait for the next promotion.

## Common pitfalls
- Assuming a correlated input causes the North Star.
- Stopping short of the true driver, so a confounder looks like an input.
- Running no validation at all ("guess and check").
- Optimizing volume metrics with no quality counterweight.
- Reading short-window lifts as long-term growth.
- Ignoring cost creep (CAC) while scaling one lever.

## Apply it: checklist / questions to ask
- For each input: is there evidence of a causal or high-correlation link? From what data, over what period?
- Is there enough data for correlation analysis? If not, who are the best customers to interview?
- If all inputs correlate equally, what longer-window version of the North Star could you use?
- What is the user's real reason to sign up, pay, or return? Do the inputs reflect it?
- For each North Star and input, apply the two counter-metric questions. Record 1–3 counter metrics.
- Fill the Counter Metrics block of `templates/constellation-of-metrics.md` (e.g. CAC, CLV, NPS, unsubscribe rate, renewals, as in the Credit Karma and SurveyMonkey worksheet examples).
