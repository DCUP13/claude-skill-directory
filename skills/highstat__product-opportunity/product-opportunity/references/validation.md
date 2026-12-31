# Validation before building

Every recommendation ends with one test the founder can run this week. The test checks the assumption that would kill the idea, usually "buyers in this channel will pay this price". Do not recommend building the full product until the test passes.

## Pick one test

| Test | When it fits | What to publish | Pass signal |
| --- | --- | --- | --- |
| Marketplace minimum listing | The marketplace accepts a small working version quickly (extension, plugin, template, bot) | The smallest version that delivers the core result, with a paid tier or upgrade link | installs from search and at least one paid upgrade or a clear click-through to pricing |
| Pre-order page | The product takes weeks to build | A landing page with the offer, price, and a real checkout for a pre-order with a stated delivery date and full-refund promise | paid pre-orders |
| Waitlist with price shown | Payment collection is not possible yet from the founder's country | A landing page showing the price and an honest "not available yet, join the list" button | sign-ups after seeing the price, plus replies to a follow-up asking for a deposit |
| Productized service first | The result can be produced by hand for the first few buyers | A fixed-scope, fixed-price offer listed where buyers search (marketplace, service platform) | paid orders; the founder learns the job before automating it |
| Small paid search test | The channel is search intent and SEO is too slow | 2–3 ads for the buyer queries pointing to the pre-order or waitlist page, within the profile budget | click-through and conversion to pre-order or sign-up |
| Problem conversations | Only when the profile allows outreach | Short conversations following The Mom Test rules | the person shows past spending or a workaround and commits time, money, or an introduction |

Be honest in every test: never take money for something that will not be delivered, show "not available yet" clearly on a waitlist, and refund pre-orders on request.

## Specify the test

Write each test as:

- **Assumption tested:** the one belief that, if false, kills the idea.
- **What to publish and where:** the exact page, listing, or offer and the channel from the inbound check.
- **Metric and threshold:** a number set before starting. Base it on the income goal and price, for example the visits and conversions needed for the first paid customers. State the reasoning.
- **Timebox:** 7–14 days.
- **Cost cap:** within the profile budget, with fees verified.
- **Decision:** pass → build the smallest sellable version; weak → change price, wedge, or channel once and rerun; fail → move on.

Register the test with `python3 scripts/opps.py exp-add <opp-id> --test ... --metric ... --threshold ... --ends YYYY-MM-DD`. When the user reports numbers, log them with `opps.py exp-log <exp-id> --result ... --decision pass|weak|fail --learned ...`. Before the next run, read the `learned` column of past experiments: channels and prices that worked or failed for this founder should shape the next search.

## Mom Test rules for any conversation

- Ask about what they did last time, not what they would do.
- Ask what they currently use and what it costs them in money or time.
- Do not pitch until the end; compliments and "I would pay" are not evidence.
- Count commitments: money, a pre-order, a scheduled time, or an introduction.
