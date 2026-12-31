# Why incrementality beats rules-based attribution
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Attribution (assigning credit to channels or initiatives) drives every strategy and budget change. Yet most teams take the easy path: **rules-based models** (last click, first click, time decay).
- Rules-based models are inherently flawed, because real influence doesn't follow those rules. Results range from misleading to wrong.
- **Incrementality** measures the true impact of a lever on growth outcomes at a point in time: *"In the absence of this lever, how much would we lose?"*
- Measure it by comparing people exposed to a touchpoint with similar people who were not.
- It isn't perfect. Treat it as an asymptote: get as close to the truth as possible.

## Key concepts & definitions
| Term | Definition |
|---|---|
| Attribution | Assigning credit for an outcome to marketing levers (channel, initiative). The basis for strategy and investment changes. |
| Incrementality | What a marketing lever actually adds to a growth outcome during a period: the outcome you would lose without it. |
| Last click | Rules-based: all credit to the final touchpoint. Favors click-based, high-intent channels (brand search). |
| First click | Rules-based: all credit to the first digital touchpoint. Overcounts view/discovery channels. Misses offline. |
| Time decay | Rules-based: credit spread by order and time to conversion. Closer to reality, but hard to explain, hard to update, and still not true impact. |
| Exposed vs unexposed group | Similar people who did / didn't see the touchpoint. The behavior difference is the incremental lift. |

Andrew Salard: growth teams are very data-driven, but not always research-driven. They're used to data arriving fast and struggle when they must go and get it.

## Framework / process
Why attribution is hard (two reasons):
1. **Touchpoints differ in influence.** A "sponsored by" mention at a webinar's start is not a sales video call. A YouTube pre-roll is not a programmatic display ad beside an article.
2. **Users differ in intent.** It's hard to tell whether channels complement each other or are redundant for users who would have converted anyway. Someone searching "Thai food delivery" may convert without your ad (organic ranking). A push notification may reach someone who wasn't planning to order.

The incrementality measurement program (this skill's steps, using the Incrementality tab):
1. **Determine potential upside.** Is it worth measuring? → `02-potential-upside.md`
2. **Select a measurement method.** Advanced model / lift test / ad hoc → `03-selecting-a-measurement-method.md`
3. **Set testing parameters.** Sample size, test length (lift tests) → `04-lift-test-sample-size-and-length.md`
4. **Operationalize.** Adjust targets, set refresh cadence → `05-operationalizing-incrementality.md`

## Worked example(s)
**Everlane customer journey ("Emily").**
1. Sees a friend's Everlane shorts and learns the brand (offline word of mouth).
2. About a month later: YouTube pre-roll ad.
3. Over the next few days: Instagram ads while scrolling.
4. Season changes; clicks an Instagram ad and browses clothes.
5. A week later (payday): Googles "Everlane", clicks a brand search ad, buys a dress.

| Model | Credit goes to | Distortion |
|---|---|---|
| Last click | Brand search | Undervalues the low-intent awareness touchpoints that shaped intent |
| First click | YouTube | Undervalues high-intent touchpoints that captured demand. Misses the offline word of mouth that came first (and TV and other non-click channels). |
| Time decay | Spread across all | Closer to the truth, but complex, hard to update, not true impact |
| Incrementality | Measured lift | Find people like Emily. Expose some to the touchpoint and not others. If exposed convert and unexposed don't, the touchpoint is incremental. |

Chloe Stoller (Reforge lifecycle): teams fight over first or last touch ("I shook his hand at an event" vs "he downloaded my ebook") when in reality every touchpoint played a part.

## Common pitfalls
- Defaulting to last- or first-click because it's the path of least resistance (e.g. a Google Analytics default).
- Taking rules-based results at face value and misreading lever performance.
- Ignoring offline and view-based channels that click-based models can't see.
- Avoiding incrementality tests because collecting the data seems hard.
- Expecting perfection. Aim for "closer to the truth", then act.

## Apply it: checklist / questions to ask
- Which attribution model drives the user's current budget decisions? (Ask.)
- Map a typical multi-touch journey for the product. How many touchpoints, which offline or view-based?
- Where could channels be redundant for users who would convert anyway (brand search, retargeting)?
- Which decisions would change if channel credit moved by 10–30%?
- Proceed to `02-potential-upside.md` to decide whether a program is worth it.
