# Defining North Star metrics: unit of value, quality, frequency
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Every North Star metric has three components: **unit of value** (what we measure), **quality** (which kind of value counts; it modifies the unit of value), and **frequency** (the time frame).
- The unit of value must be a **true outcome in the growth model**: new users (acquisition), active users (retention), money earned (monetization). It must not be an unproven input such as app downloads or pricing-page visits.
- Missing or loose quality measures make the metric reward the wrong action (Ancestry's incentivized affiliate, ClassPass no-shows).
- Frequency must match the consideration cycle (acquisition), the natural usage frequency (retention), or the billing cycle (monetization).
- Turn aspirational goals (BHAGs) into North Stars with operational clarity.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Unit of value | What value is being measured. Acquisition: volume of new users. Retention: active users. Monetization: money earned. |
| Quality measure | A sub-component of the unit of value that modifies or defines it, so it counts only behavior that creates value in the growth model. |
| Qualified unit of value | Unit of value after the quality measure is applied (for example "new reviewers" instead of "new users"). |
| Frequency | The consistent, predetermined time period over which the behavior is observed. |
| BHAG | Big Hairy Audacious Goal. Good for motivation around a long-term initiative; poor direction for running a strategy. |
| L7 / L28 | Average number of days a user was active in the last 7 / 28 days. A rate-of-usage depth measure. |

## Framework / process

### Step 1: Pick the unit of value for the growth model lever
| Lever | Unit of value captures | Credit Karma | Slack |
|---|---|---|---|
| Acquisition | Volume of new users | # new members | # new account sign-ups |
| Retention | Active users | # members (monthly active) | # messages sent per user per day |
| Monetization | Money earned | Revenue | Recurring revenue |

Test: *when this metric improves, where does the growth model improve?* If the answer is "nowhere directly", it is an input, not a North Star.

### Step 2: Add the quality measure
**Acquisition: four ways to qualify**
| Qualifier | What it specifies | Course example |
|---|---|---|
| User type | Users who take different actions in the growth model, or a clear definition of who counts | Yelp: new users → **new reviewers** |
| Intent | Likelihood to convert to paying (long cycles, sales loops) | HubSpot: new leads → **new qualified leads** scored on company size, employees, industry; FanDuel: accounts that **deposited funds** |
| Behavior | Users who retain or engage differently | Spotify (freemium): **new activated users** with an established habit |
| Level of monetization | How users monetize differently | Fortnite (avg ~$54/yr, wide spread): new users who **purchase at high frequency** |

Slack options: user type (account invites teammates), intent (predicted to convert to paid), behavior (activated: sends messages / creates channels), monetization (paid plan only).
Credit Karma: a member counts only if a credit report can be pulled (SSN match).

**Retention: breadth and depth**
- **Breadth**: number of users who take the defined actions that count as retained. Root the actions in the core behavior of the product's habit loops.
- **Depth**: extent of activity, defined one of three ways:

| Depth type | Meaning | Example |
|---|---|---|
| Rate of usage | Days active per period | Pinterest: L7, L28 |
| Spread of usage | Number of features/products used | HubSpot (B2B): email marketing, ad monitoring, social reporting |
| Intensity | Amount of one action per period | Netflix: hours watched per week; Credit Karma: time spent reviewing the report |

Slack depth idea: number of unique connections messaged (one-to-one messaging gets less value than messaging many coworkers).

**Monetization: recurring vs non-recurring, plus lens**
- Recurring (B2B SaaS such as Zendesk or Slack → MRR) vs non-recurring (transactional such as Uber Eats → daily/weekly/monthly revenue).
- Three lenses: **total revenue**; **breadth** (number of paying customers in a period); **depth** (dollars per paying customer).
- DoorDash: breadth matters in a multi-sided marketplace. Without enough paying customers and orders, drivers churn. Depth opportunities: order size, delivery fees.

### Step 3: Set the frequency
| Lever | Align frequency to |
|---|---|
| Acquisition | Consideration cycle |
| Retention | Natural usage frequency (from the use case map in product-marketing, Module 0) |
| Monetization | Billing cycle |

Trade-offs:
- Too short (hourly/daily): fast feedback but noisy. It also encourages too many touchpoints, which feel like spam.
- Too long: smooths variation (useful in B2B with fewer customers) but slows feedback. Too few touchpoints lead users to forget the product.
- Brittany Bingham: anchor acquisition metrics on the **first event that meaningfully predicts downstream customer behavior**, not the first moment of acquisition.

## Worked example(s)
| Company | North Star | Unit of value | Quality | Frequency |
|---|---|---|---|---|
| ClassPass | # classes taken per member per week | # classes taken per member | "taken" = attended (no-shows excluded); "member" = paying, not unactivated trial | Weekly. Monthly hides disengagement; daily is too little signal. |
| ClassPass | # new members per month | # new members | Member excludes unactivated free trials | Monthly (billing cycle) |
| Gusto | # new Complete accounts per month | # new accounts | "Complete" tier | Monthly. Volume too low for daily/weekly. |
| Gusto | # payroll employees per plan per month | # employees | per plan (paying company), payroll employees (added to Gusto) | Monthly |
| Credit Karma | New members per month / monthly active members / monthly revenue | members / members / revenue | Credit report can be produced; active = views credit report | Monthly. Weekly spikes around bill-pay dates; scores move slowly. |
| Slack | New sign-ups per month / messages per user per day / recurring revenue | sign-ups / messages / revenue | see qualifiers above | Monthly / daily / monthly |
| Cash App Taxes (Block) | BHAG "become #1 tax prep" → acquire X million tax-filing members per month | tax-filing members | filed taxes with you | Monthly |

**Inputs mistaken for North Stars**
- Credit Karma: **app downloads**. They signal intent; they are not an outcome.
- Miro: **pricing-page visits** are intent. But for G2, reading/writing reviews *is* a real retention outcome, because the UGC loop runs on it.
- **Pricing-page traffic** as North Star: PPC lands users directly on pricing, they arrive unprimed, bounce rises and conversions fall. Use **new paid accounts**.
- SurveyMonkey: optimizing **free accounts from the post-survey completion page** produced sign-ups that didn't continue the loop. It switched to **new survey deployers** and used the end page as a "digital billboard with cookies" to build latent demand.
- Guru inputs: contact-us form, pricing-page view → North Star: new customers, WAU. Grove inputs: site visits, product views, add-to-cart → North Star: new customers, revenue.

**Quality failures**
- Ancestry: North Star was free-trial sign-up volume with no quality bar. The team scaled an incentivized affiliate that gave game points for sign-ups. Few converted.
- G2: without "reviewers", the metric rewards visitors.
- ClassPass: without "attended", the team would push CTAs/notifications for bookings users won't attend.

**Frequency failure**
- Grove Collaborative tested moving "second order within a month" to "within two weeks". It clashed with the natural purchase frequency of cleaning supplies and turned off users who would have reordered later.

## Common pitfalls
- Using an unproven input metric (downloads, page visits, sign-ups) as the unit of value.
- Quality measure missing or too broad, which rewards volume that doesn't convert or retain.
- Frequency out of sync with the natural cycle: too short is noisy or spammy, too long is slow and forgettable.
- Leaving a BHAG as the North Star with no who / where / what-counts-as-success.
- Changing the period inconsistently. Track over one consistent window so trends are comparable.

## Apply it: checklist / questions to ask
- Which lever is this North Star for: acquisition, retention, or monetization?
- Unit of value: if it rises, does an outcome in the growth model rise directly?
- Quality: acquisition (user type, intent, behavior, monetization level)? Retention (breadth action plus depth: rate, spread, intensity)? Monetization (recurring or not; total, breadth or depth)?
- Frequency: what is the consideration cycle / natural usage frequency / billing cycle? Ask the user; don't guess.
- Write the qualified unit of value and the full metric sentence: "<unit> (<quality>) per <frequency>".
- Is any goal a BHAG that needs translating?
- Fill the North Star block of `templates/constellation-of-metrics.md`.
