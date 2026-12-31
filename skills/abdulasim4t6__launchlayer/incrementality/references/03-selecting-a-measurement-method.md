# Step 2: Select an incrementality measurement method
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Methods vary on two axes: **level of accuracy** and **level of effort** (cost, time, skills, data). Pick the **most accurate method you can resource**: aim top-right and move down-left only as needed.
- Three families: **advanced models** (most accurate, most costly), **lift tests** (accurate if run properly, accessible), **ad hoc measurement** (easy, least accurate).
- Lift test order of preference: **platform audience holdout → creative/PSA lift → geographic (matched market) lift**. Run samples in parallel. Use **pulse tests** only when parallel splits are impossible.
- Ad hoc methods: post-conversion surveys, vanity URLs / link tracking, promo codes. Use them where lift tests are impractical (webinars, events, influencers, sponsorships).
- Methods can be combined (e.g. survey responses as a weighted variable in a Rockerbox model; promo code plus "how did you hear about us").

## Key concepts & definitions
| Term | Definition |
|---|---|
| Advanced models | Regression or ML models on spend, traffic and sales history that estimate each lever's contribution (in-house, or Google, Facebook, Rockerbox, Fospha) |
| Lift test | Structured experiment comparing a control group (not shown the touchpoint) to an exposed group |
| % incremental | Lift-test incremental impact ÷ channel-reported impact. Apply it to future channel reporting. |
| Platform audience holdout | Platform (e.g. Facebook) or vendor (e.g. Measured) removes part of the target audience from the campaign |
| Creative lift / PSA test | Placebo design: control sees a non-branded ad (e.g. a public service announcement) |
| Geographic lift / matched market | Matched geographies (DMAs, states, cities, regions): one holdout, one exposed |
| Pulse test | Turn a lever off, measure, turn it back on, compare. Repeat pulses to correct for seasonality. |
| Ad hoc measurement | Non-experimental data gathered as customers move through the journey |

## Framework / process

### The 2×2: accuracy vs effort
| Method | Accuracy | Effort | Use when |
|---|---|---|---|
| Advanced models | Very high (with enough data) | Very high | Large spend, much of it on view-based channels, years of granular data |
| Lift tests | High when set up properly | Medium | Default for most teams; offline channels; no budget or data for models |
| Ad hoc | Lower | Low | Channel makes lift tests impractical; early or small channels |

### Advanced models
- Benefits: very accurate with the right data. Uses your own history, not benchmarks. Forward or backward looking. Large datasets control for seasonality.
- Drawbacks: expensive (internal resourcing or third-party fees). Only worth it with heavy spend, much of it view-based. Needs lots of data over time across channels. Offline media is hard to include in turnkey models. Hard to operationalize: a "black box" that makes buy-in difficult.
- Mark Fisk (Credit Karma): spent over $100M across 3+ years, plus daily impression data, to feed the model. A company just testing Facebook can't get signal and can't afford it.

### Lift tests
Lift tests produce customer data as an output; models require it as an input.

| Type | Benefits | Drawbacks |
|---|---|---|
| **Platform audience holdout** | Fairly accurate. Cheaper than PSA (no paid impressions for the holdout). Platform/vendor sets it up. | Only where the platform offers it (rare for linear TV, OOH, radio). Often meaningful minimum spend. Holdout pools get muddied ("platforms grading their own homework"). |
| **Creative lift (PSA)** | Clean read of incremental impact. Works across more channel types. | You pay for the placebo inventory. Minimum spend for significance can be large. |
| **Geographic (matched market)** | Works for offline and low-visibility channels (TV, radio, OOH billboards). Immune to tracking blocks and privacy changes (iOS 14.5). | Channel must support geo-targeting (podcasts usually don't). Local buys can cost more (local vs national TV unless remnant). Slices reduce scale. May need multiple pairs. Opportunity cost of dark markets. |

Matching markets: there are no standard pairings. Match on the ICP's defining traits from the use case map (DoorDash: urban millennials, or extreme-weather seasons). Common shortcut: index on **customer penetration** (most common, since it normalizes other variables) and category awareness or usage. Example: DMAs 1 and 2 both have 5% DoorDash penetration, so pair them.

**Pulse tests:** for channels that can't be split 50/50 at one time (linear TV, terrestrial radio). Data from different time periods is exposed to seasonality, so hold all other lever exposure constant. Brittany Bingham: pulse tests give directional sanity where parallel tests are impossible.

**Lift test preference:** platform-specific first → creative/PSA → geographic. Run in parallel. Pulse only if parallel is impossible.

### Ad hoc measurement
| Method | Benefits | Drawbacks |
|---|---|---|
| **Post-conversion survey** ("How did you discover us?") | Acceptable proxy for less measurable channels. Validates credit hypotheses. Fast feedback. Granular follow-ups ("Which creator?") | Measures channel, not messaging. Known biases: "TV" gets picks even with no TV ads. Recency bias, especially in long cycles. Fix: include many options to set a **baseline false-response rate** (e.g. 2% pick "podcast" with no podcast running). |
| **Vanity URL / link tracking** | Effective in high-CTR environments (integrations, web app directories). Quick to set up. | People don't type URLs, so it undervalues the channel. Online channels and conversions only. |
| **Promo codes** (incl. referral, loyalty codes) | Quick. The incentive gets codes entered, so it doesn't undervalue. | Dilutes a brand that isn't promo-driven. Erodes margin. **Code leakage** to affiliate sites (RetailMeNot) overstates impact. |

Reattribution rule for offline: if a survey shows 5% of organic visitors heard of you at a speaking event, reattribute 5% of organic traffic to events.

## Worked example(s)
- **Coinbase PSA test:** 90% of the audience sees the Coinbase ad, 10% sees an American Red Cross PSA. If conversion rates are similar, the channel touchpoint isn't incremental.
- **Grove Collaborative podcast** (Radiolab): a campaign-specific vanity URL, or a podcast promo code plus a post-conversion "how did you hear about us" survey.
- **Grain** (early stage, paid search/Google Ads plus podcast sponsorships, limited resources): skip advanced models. Run Google platform holdout tests for digital. Use promo codes for podcasts, and graduate to a lift test if podcasts become a big channel.

**Worksheet example: method selection**
| Channel | Method | Rationale |
|---|---|---|
| Search/SEM non-brand | Platform holdout test (Google) | Easy and accurate testing option |
| Instagram | Platform holdout test (Facebook) | Easy and accurate testing option |
| TV | Geographic lift test | Offline channel; sufficient scale to run across geos |

## Common pitfalls
- Buying an advanced model without the spend, data or view-based mix to justify it.
- Letting platforms or agencies contaminate holdout pools.
- Running pulse tests when a parallel split was possible.
- Taking survey answers at face value without a baseline false-response rate.
- Using promo codes for a non-promo brand, and ignoring leakage.
- Pairing geographies arbitrarily instead of on ICP traits and customer penetration.

## Apply it: checklist / questions to ask
- Per lever: monthly spend, online/offline, click or view, and does the platform offer a holdout?
- Budget, data history and analytics/data-science support available? (Ask.)
- Can the channel be geo-targeted? Can it be split 50/50 at one time?
- Is the brand promo-driven?
- Choose the most accurate feasible method per lever and record the rationale in the "Measurement Method" section of `templates/incrementality-program.md`.
