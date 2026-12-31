# Building out input metrics
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- North Stars are too broad to brainstorm against. Break each one into **layers of input metrics** until you reach metrics the team can move directly, then build strategies and experiments against them.
- Keep asking "what actions would lead users to do more of the North Star?" and drill down until the inputs are close to the product and actionable.
- There are **five ways to slice inputs**: by action, by use case, by channel, by product/feature, and by market/geography. Each has its own benefits and challenges. Slices can be combined.
- Choose slices that fit how the team is organized, so each person owns a metric in their scope.
- Lifecycle constellations are usually larger than acquisition ones, because there are many more micro-actions along the lifecycle.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Layer of input metrics | A decomposition of a metric into the actions that produce it. Each lower layer is more granular and more actionable. |
| Slice | The dimension used to break a metric down (action, use case, channel, product/feature, geography). |
| Critical actions | The 3–10 actions with a causal or highly correlated relationship to the North Star (when slicing by action). |
| MQL | Marketing qualified lead. A viable potential customer that marketing passes to sales. |

Andrew Salard: improving a North Star is about solving customer problems through **micro-actions** that build momentum toward the key moment (acquisition, retention, monetization).

## Framework / process
1. Start from one North Star (`02-defining-north-star-metrics.md`).
2. Ask: *what actions would lead users to produce more of this?* List the 2–3 direct drivers.
3. For each driver, ask the same question again. Stop when the metric is something a team member can move with a campaign, message, or experiment.
4. Choose the slice(s) that match the team structure and the data you have (table below).
5. Within a loop, add inputs at the steps where cohorts get stuck.
6. Keep only inputs with a causal or highly correlated relationship to the North Star. Validate them (`04-...md`).
7. Record each slice and its inputs in the constellation template.

### The five slices
| Slice | Benefits | Challenges |
|---|---|---|
| **Action** | Best when the North Star has a long frequency. Gives leading indicators along the way. | Easy to over-measure every step. Isolate **3–10 critical actions** and keep re-validating the relationship. |
| **Use case** | Inputs are true sub-components of the North Star, so the contribution is certain. | You must be able to identify use cases in data. Hard when inferred from behavior (Pinterest browser vs project planner). |
| **Channel** | Cleanest way to delegate ownership, since roles map to channels. Inputs sum to the North Star (clear causal link). Valuable even alongside other slices. | Needs accurate **incrementality** measurement per channel, or channel data misleads (see incrementality). |
| **Product / feature** | Delegates ownership to marketers of a specific product component. | Over-reliance leads to over-communication. Credit Karma (Mark Fisk): if every business-line leader got the emails they wanted, frequency would exceed two per day. |
| **Market / geography** | Gets closer to an actionable input at scale. Reveals patterns across populations. | Outside factors drive differences. Judge in context: a high-opportunity market may underperform core markets and still deserve investment. |

## Worked example(s)
**Spotify (hypothetical).** North Star: time spent listening.
- Layer 1: bring users back more often | longer listening per session.
- Layer 2: new-artist notifications, personalized recommendations (more often); playlists, new-song discovery (longer sessions).
- Within the new-artist notification loop (trigger: push/email → action: open and play → reward: personal new music, plus social being first to share):
  - Slice by action: click-throughs vs "press play" users, to find where cohorts stall.
  - Slice by channel: push vs email. This gives a push marketer and an email marketer each a metric aligned to the same North Star.
  - If the team is organized by feature: define loops per feature (notifications, recommendations, playlists, discovery), then slice by action inside each.

**Guru (B2B, knowledge management).** North Star: New ARR.
- Builder plan (freemium / 30-day trial): New ARR = # trial accounts × % converting.
  - Trial accounts ← % of traffic that starts a trial.
  - Conversion ← activation signals: created company content, used Slack/email integration, introduced the product to other employees.
- Expert plan (sales-led): input = MQLs → next layer = MQLs by channel (paid search, social).

**Pinterest.** North Star: daily active pinners. Slice by use case: browsing for fun vs planning a project, then by project type. Messaging and channel differ per use case.

**SurveyMonkey UGC loop.** Sign up → create survey → send → respondents see branding → sign up. North Star: # new survey deployers.
- Cohorts stall between sign-up and creating a survey, so add "surveys started".
- Go deeper: % of new users' surveys with a title; % of new accounts with a question added.

**ClassPass.** North Star: # new members per month.
- Paid loops sliced by channel (Facebook, Instagram, paid search, other placements).
- Viral referral loop sliced by action (clicked referral link but didn't sign up), by referral channel, or by class type.

**Course worksheet examples (Constellation tab)**
| Company | North Star | Slices → input metrics |
|---|---|---|
| Credit Karma | # new members per month (acquisition) | Channels: paid search, social…; Geographies: US vs non-US; Action: # new account starts |
| Credit Karma | # monthly active members (retention) | Action: # monthly email opens; Use case: individual vs head of household; Product: tax, savings, mortgage |
| Credit Karma | # paying customers per month (monetization) | Product: credit cards (beginner, traveler), loans (auto, personal, home); Action: # customers who go to "See More Details" or "Get Quote"; Geographies: US vs non-US |
| SurveyMonkey | # new paying users per week, 7-day trailing (acquisition + monetization) | Channels: paid search, direct, viral survey thank-you page; Action: # new accounts with a deployed survey; Value: subscription term and package |
| SurveyMonkey | # deployed surveys per subscription term (retention) | Use case: individual vs team collaborator; Action: email opens or last log-in date |

## Common pitfalls
- Brainstorming directly against the North Star. It's too all-encompassing to act on.
- Measuring every possible step instead of 3–10 critical actions.
- Slicing by channel without incrementality data, which produces wrong channel credit.
- Feature-by-feature ownership that floods users with messages.
- Reading geographic underperformance without context.
- Inputs that don't match how the team is organized, so nobody owns them.

## Apply it: checklist / questions to ask
- How is the growth team organized: by channel, by product/feature, by market? (Ask.) Slice to match.
- For each North Star, what are the first-layer drivers? Second layer?
- Where do cohorts get stuck in each loop? Put an input metric there.
- Can use cases be identified in the data? Which events signal each use case?
- Is there incrementality data per channel? If not, flag that channel inputs need incrementality.
- Are there 3–10 critical actions, not 30?
- Fill the Input Metrics block (Slice 1–3 per North Star) in `templates/constellation-of-metrics.md`.
