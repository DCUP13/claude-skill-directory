# Constellation of Metrics: <Product name>
> Based on the "Constellation of Metrics" tab of the Reforge Module 3 Metrics and Measurement Template. Build one column per North Star (usually 1–3: acquisition, retention, monetization). Fill every cell from facts the user gave you. If a fact is missing, ask for it before filling the cell.

## 0. Context (from the user)
| Item | Answer |
|---|---|
| Product and core use case | |
| Growth model loops (acquisition / habit loops) | |
| Monetization model (subscription / transactional / freemium / sales-led) | |
| Consideration cycle · natural usage frequency · billing cycle | |
| How the growth team is organized (channel / product-feature / market) | |
| Who owns each outcome (product vs growth marketing) | |
| Data available (event tracking, history length, incrementality data per channel) | |

## 1. North Star metrics
| Component | North Star 1 | North Star 2 | North Star 3 |
|---|---|---|---|
| **Which growth model lever?** (Acquisition / Retention / Monetization) | | | |
| **Unit of value** (new users / active users / money earned) | | | |
| **Quality measure** (acq: user type, intent, behavior, monetization level · ret: breadth action + depth (rate, spread, intensity) · mon: recurring vs non-recurring; total / breadth / depth) | | | |
| **Qualified unit of value** | | | |
| **Frequency** (acq: consideration cycle · ret: natural usage frequency · mon: billing cycle) | | | |
| **Full metric statement** ("# <qualified unit> per <frequency>") | | | |
| Outcome test: when this rises, which part of the growth model improves directly? | | | |

## 2. Input metrics (3 slices per North Star; slice options: action, use case, channel, product/feature, market/geography)
| Slice | NS1: sliced by → input metrics | NS2: sliced by → input metrics | NS3: sliced by → input metrics |
|---|---|---|---|
| Slice 1 | | | |
| Slice 2 | | | |
| Slice 3 | | | |
| Owner(s) | | | |
| Evidence of relationship (causal / correlation coefficient / qualitative) | | | |

### Correlation check (optional: one row per hypothesized input)
| Input metric | North Star correlated against | Period · grain | Coefficient (−1 to 1) | Outcome (confirmed / low / no standout / possible confounder) | Next action |
|---|---|---|---|---|---|
| | | | | | |

Decision rules: low for all inputs → find new inputs. No standout → re-run against a longer-window version of the North Star (e.g. WAU → day-30 retention). Suspected confounder → ask why users sign up, pay or return, then test those variables.

## 3. Counter metrics
| | NS1 | NS2 | NS3 |
|---|---|---|---|
| Counter metric 1 | | | |
| Counter metric 2 | | | |
| Counter metric 3 | | | |
| Externality guarded (quality vs quantity / short vs long term / cost) | | | |

Generate them with two questions: (1) What downsides occur if I fully optimize this metric today? (2) If I fully optimize it, what changes in my North Stars by next week, next month, in several months?

---

## Reference examples (from the course worksheet)

### Credit Karma
| Component | NS1 | NS2 | NS3 |
|---|---|---|---|
| Metric | # of new members per month | # of monthly active members | # paying customers per month |
| Lever | Acquisition | Retention | Monetization |
| Unit of value | # of new members | # of members | Revenue (proxy measurement) |
| Quality measure | Must be able to tie member to SSN and data to deliver a credit report | Definition of active | Non-recurring revenue; breadth (# customers vs $ per customer) |
| Qualified unit | # of new members (defined) | # of active members | Paying customers |
| Frequency | Monthly | Monthly | Monthly |
| Slice 1 | Channels: paid search, social, etc. | Action: # monthly email opens | Product: credit cards (beginner, traveler), loans (auto, personal, home) |
| Slice 2 | Geographies: US vs non-US | Use case: individual user vs head of household | Action: # customers who go to "See More Details" or "Get Quote" |
| Slice 3 | Action: # new account starts | Product: tax, savings, mortgage | Geographies: US vs non-US |
| Counter metrics | CAC; CLV | Unsubscribe rate; CLV; NPS | CAC |

### SurveyMonkey
| Component | NS1 | NS2 |
|---|---|---|
| Metric | # of new paying users per week | # of deployed surveys per subscription term |
| Lever | Acquisition and monetization | Retention |
| Unit of value | # of new paying users | # of deployed surveys |
| Quality measure | Definition of "paying user" | Definition of a survey "deployed" |
| Frequency | Weekly (7-day trailing) | Per subscription term |
| Slice 1 | Channels: paid search, direct, viral survey thank-you page | Use case: individual vs team collaborator |
| Slice 2 | Action: # new accounts with deployed survey | Action: email opens or last log-in date |
| Slice 3 | Value: subscription term and package | |
| Counter metrics | CAC; CLV; Renewals | Unsubscribe rate |
