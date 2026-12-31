---
name: product-opportunity
description: "Find, evaluate, and validate a small online product a solo builder can sell where buyers find it on their own: SaaS, paid apps, browser extensions, plugins, templates, or productized services. Interviews the founder, filters by payouts in their country, budget, and skills, scans marketplaces with scripts for proven and abandoned demand, checks AI and platform risk, tries to kill its own best idea, and ends with a cheap demand test before anything is built. Keeps a local database of explored ideas and experiments and resumes unfinished runs. Use for niche discovery, what to build or sell, evaluating a product idea, finding inbound channels, or reviewing demand-test results; not for guaranteeing revenue or building the product."
---

# Product Opportunity

Find one thing this founder can sell online that people already pay for or are actively searching to replace. It should reach buyers through a channel where they search on their own, and the founder must be able to get paid for it from their country. Then hand them a test they can run this week before building. Answer in the user's language.

Be honest about the limit: no product guarantees inbound buyers. Marketplaces with built-in search come closest. SEO usually takes months. Say this whenever a recommendation depends on SEO.

## Paths and scripts

- **Skill directory.** `<skill dir>` is the directory that contains this file. The working directory is usually another project, so run scripts by absolute path: `python3 <skill dir>/scripts/opps.py status`. On Windows use `py -3` or `python` instead of `python3`.
- **Scripts.** They need Python 3.9+ and nothing else.
- **Data directory.** Personal state (profile, database, checkpoint, cache) lives outside the skill, in `~/.product-opportunity` unless `PRODUCT_OPPORTUNITY_DATA` is set. `opps.py status` prints the exact path. Read and write personal files only there, never in the user's project.

## Step 0. Choose the path and load state

Follow [the run plan](references/run-plan.md). In short:

1. Run `python3 <skill dir>/scripts/opps.py status` first. It prints the data directory, the unfinished-run checkpoint, profile gaps, due experiments, and watch triggers in a few lines.
2. Ask for results of finished experiments first. Check watch triggers. Resume an unfinished run when there is one.
3. Read `founder-profile.md` in the data directory. Run [the founder interview](references/founder-interview.md) when required fields are unknown, the profile is older than 90 days, or the user says their situation changed. Ask the questions, then **stop and wait for the answers**. Save them with today's date.
4. If the user says to skip the interview, proceed with the profile as it is and list each assumption in one line.
5. Run `python3 <skill dir>/scripts/opps.py exclusions` once. Everything it lists is already explored.

Choose the depth yourself: go as deep as the funnel allows within the budget rules in the run plan. Tell the user in one line which path you took.

## Step 1. Apply the founder's hard filters

Drop any candidate that fails one of these, before spending research on it:

- **Getting paid.** The founder can receive money from this channel or payment provider in their country. Check the provider's or marketplace's **current official supported-countries or payouts page on every run**, link it, and date it. Never rely on memory for payout eligibility. Record results under "Payout notes" in the profile.
- **Budget.** Required fees fit the profile budget. Verify them on official pages.
- **Build capacity.** A sellable first version is buildable with the founder's skills and an AI coding assistant within the profile's time. Name the stack.
- **Platform access.** Note required accounts and identity or tax checks, and whether they work from the founder's country.
- **Sales tolerance.** In the default `solo-inbound` mode, drop anything whose only route to buyers is outreach. Outreach is allowed only for validation, if the profile allows it.

## Step 2. Wide scan: at least 30 signals

Generate ideas from demand that already pays. Use these sources:

- [Money angles](references/money-angles.md): abandoned demand, orphaned users, compliance deadlines, integration gaps, template sellers, productizable gigs, unbundling, buying instead of building, and language arbitrage.
- [Wealth and niche principles](references/wealth-principles.md).
- [Public research](references/public-research.md).

Scan rules:

- Use the scripts first: `scan.py` (WordPress, Firefox, Chrome, App Store, Shopify), `reviews.py`, and `suggest.py`. Each prints a compact table.
- Use at least three angles and two channel types. Run scan agents in parallel as described in the run plan.
- Add every signal to the database right away with `opps.py add`. Do not narrow before 30 signals.
- Consider every product form the profile allows. Prefer the stair step: a narrow product in **one** inbound channel first, recurring revenue later.
- Use [the operator perspective](references/operator-perspective.md) for B2B workflows where you need to understand the buyer's constraint.

## Step 3. Shortlist, then find the wedge

Apply the hard filters and [the selection checks](references/selection.md) to the signals and keep 5–8.

A paid competitor proves demand. Keep a niche when you can name a concrete gap the competitor leaves open: price, platform, language or country, segment, neglect, or simplicity. Call this the wedge. Use `reviews.py` to find it, and describe it with the Eliminate / Reduce / Raise / Create grid.

Score each candidate with `opps.py set <id> --scores ...`.

## Step 4. Deep check of the top three

For each finalist:

- proof of money with A-grade evidence;
- the zero-review discoverability check from [inbound channels](references/inbound-channels.md);
- the payout page for the founder's country;
- unit economics with `econ.py` against the profile's income goal;
- all [risk checks](references/risk-checks.md): saturated ideas, AI commoditization, platform absorption, support load, legal and platform rules, and evidence grades.

Run deep agents in parallel when available.

## Step 5. Killer pass and pre-mortem

Try to kill the top one or two ideas with a fresh-context subagent, as described in the risk checks. If your agent has no subagents, do the same pass yourself and look only for disconfirming evidence.

Record killed ideas with the reason and move on. Write a pre-mortem for the idea that survives.

## Step 6. Design the offer and the test

- **Offer.** Write it with the value equation from the principles file: the result, how fast the buyer gets it, how much effort it takes, and a guarantee the founder can honor through the payment provider's refund flow.
- **Test.** Pick one from [validation](references/validation.md). Specify what to publish, where, the metric, the threshold, the timebox (7–14 days), the cost cap, and what to do on pass or fail. Register it with `opps.py exp-add`. Do not recommend building the full product before the test passes.

## Continue until there is a result

When candidates fail, use the reason to choose the next search. Change the angle, buyer, product form, channel, or language market within the founder's filters.

- A crowded category is a reason to look for the wedge, not to leave.
- An empty category with no paying competitor is a warning sign.
- If an access limit, the usage budget, or the task budget stops progress, write a checkpoint as the run plan describes. Then say what blocked progress, give the strongest remaining direction, and name the one unresolved fact that matters most.

Label unverified directions as unverified. If nothing survives, say so plainly instead of forcing a recommendation.

## Deliver

Put the strongest idea first, and show at most three. For each idea give:

1. **What to sell and to whom.** Product form, buyer, and the first country or language market.
2. **Proof of money.** A comparable product with a visible price plus installs, reviews, or revenue, linked, dated, and graded.
3. **Wedge.** Why a buyer picks this over the paid competitor, with the complaint themes from reviews.
4. **Where buyers come from.** The primary inbound channel and the result of the discoverability check, with links. Say plainly if it depends on SEO.
5. **How the founder gets paid.** The payment provider or marketplace payout that works from the founder's country, with the official page checked today.
6. **Offer.** Result, speed, effort, guarantee, and price.
7. **Economics.** The `econ.py` result: the sales or subscribers, and the visitors, needed for the income goal.
8. **Build.** Stack and a realistic build time for the first sellable version.
9. **This week's test.** Threshold and kill criteria, registered as an experiment.
10. **Risks.** AI and platform risk, support load, the killer-pass verdict, and a three-line pre-mortem.

Add the scorecard row for each idea. Grade claims A, B, or C. Skip stock personas and pitch jargon.

After delivering:

- Set statuses in the database: `recommended`; `rejected` with a reason and a revisit rule; or `watch` with a trigger.
- Write `phase done: 5` to `run-state.md`.
- Tell the user that when the test ends, they can send the numbers, and the skill will log them and decide the next step.

## Boundaries

Follow the responsible-conduct rules in the risk checks:

- No spam, deception, prohibited scraping, or covert data collection.
- No external actions without explicit permission.
- This is not financial, legal, tax, or investment advice.
