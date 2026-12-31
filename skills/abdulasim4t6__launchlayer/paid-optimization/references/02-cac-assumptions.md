# Defining CAC: outcome, costs included, duration
> Based on the Reforge Growth Marketing program, Module 4: Strategy and Optimization.
## TL;DR
- CAC = the total cost to acquire a given customer (B2B: cost per closed-won). Its definition varies across companies and even teams.
- Three assumptions must be aligned with cross-functional partners, including finance: **outcome measured**, **costs included**, **duration**.
- Outcome: CAC (paying customer) vs. CPA (any action, leading indicator) vs. CPL (lead or qualified lead).
- Costs: four ways, each for a different decision: fully loaded, channel, marginal, segmented CAC. Use marginal CAC for allocating spend between channels.
- Duration: the time between spend and acquisition; include nurture costs (e.g. freemium to paid) or CAC is mis-estimated.

## Key concepts & definitions
| Term | Definition |
|---|---|
| CAC | Total cost to acquire a customer. |
| CPA (cost per action) | Cost to get an action (registration, activated user, trial, lead), regardless of whether they become customers. Leading indicator of CAC. |
| CPL (cost per lead) | Cost of a lead: a form fill, or a more qualified stage (MQL, SQL, free trial user). |
| Variable channel costs | Costs that scale with users acquired. |
| Fixed channel costs | Setup or one-time costs independent of volume (e.g. measurement tools). |
| Fixed organizational costs | Overhead, marketing salaries, marketing infrastructure. |
| Duration | Time between when marketing/sales money is spent and when the customer is acquired. |

## Framework / process

### Assumption 1: Outcome measured
| Metric | Outcome | Example |
|---|---|---|
| CAC | Paying customer | Dropbox: cost to acquire a paying Pro/Team customer |
| CPA | An action (registration, activation, trial, lead) | Dropbox: cost per free registration or activated free user (upgrade can take months to over a year; same for Evernote, Buffer) |
| CPL | A lead or qualified lead (MQL, SQL, trial) | HubSpot: CAC for Basic/Pro/Enterprise customers; CPL, cost per SQL, cost per trial as leading indicators |

### Assumption 2: Costs included (four approaches)
| Approach | Costs included | Best for | Not good for |
|---|---|---|---|
| Fully loaded CAC | Variable + fixed channel + fixed organizational costs ÷ total users acquired | High-level view of how effective the overall marketing budget is | Channel selection or paid optimization: stopping a channel doesn't remove fixed org costs (at least not immediately). At channel level, org costs must be allocated across channels. |
| Channel CAC | Variable + fixed channel costs (no fixed org costs) | Assessing existing performance of an individual channel | Allocating spend between channels: high fixed-cost channels look very different depending on volume. |
| Marginal CAC | Variable channel costs only, for the **next** user | Allocating spend between channels. High marginal CAC = expensive to get one more; low = cheap, and cutting one saves little. | Treats all users in a channel the same; hides segment differences. |
| Segmented CAC | Variable cost to acquire users in a specific segment within a channel | Assessing how well a channel targets a segment (e.g. high vs. low intent) | n/a: use when segments behave differently. |

Segmented CAC insight: low-intent users are more expensive to acquire (harder to sell something people don't know they need). A channel's average CAC can look fine while it's great on high-intent users and poor on low-intent ones.

### Assumption 3: Duration
- Include costs incurred between first spend and conversion (e.g. Dropbox free sign-up at some CPA, then paid and owned nurture touchpoints until upgrade).
- Common practice: set the duration from first contact through the setup or habit moment.
- Different duration assumptions change the metric dramatically; align them explicitly.

### Steps
1. Choose the outcome (customer / action / lead) and name the metric correctly (CAC vs. CPA vs. CPL).
2. Choose the costs-included approach that fits the decision being made.
3. Set the time duration window.
4. Document in the Value Metrics tab with notes, and align with finance and other stakeholders.

## Worked example(s)
**Net-a-Porter (Value Metrics example tab)**
| Assumption | Choice | Notes |
|---|---|---|
| Outcome measured | Customer | Not a single transaction; don't pay twice for the same customer; includes remarketing spend |
| Costs included | Fully loaded | Includes operational costs like returns, shipping |
| Time duration | 1 year | Includes time between transactions when remarketing to past purchasers |

(Note: the lesson 05 opportunity analysis for Net-a-Porter assumes **segmented** CAC by category; the workbook's value metrics tab says fully loaded. Keep both visible and confirm which applies to a given decision.)

## Common pitfalls
- Calling a CPA or CPL "CAC".
- Using fully loaded CAC to decide whether to start or stop a channel.
- Using channel CAC to reallocate between channels with very different fixed costs.
- Using marginal CAC without checking segment differences.
- Ignoring nurture costs over the duration window, over- or under-estimating CAC.
- Marketers who own one channel relying only on platform cost-per targets, which is fine for operators but not for leaders comparing levers.

## Apply it: checklist / questions to ask
- What outcome counts as "acquired" here (paid customer, trial, lead)?
- Which decision is this CAC for: budget effectiveness, channel review, reallocation, or segment targeting?
- Which fixed channel and fixed org costs exist, and are they included?
- How long from first touch to conversion? Which paid/owned nurture touches happen in between?
- What does finance use? Are definitions the same across teams?
- B2B: is "CAC" actually cost per closed-won?
