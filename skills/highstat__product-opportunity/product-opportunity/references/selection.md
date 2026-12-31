# Select ideas worth testing

Use these checks to keep, narrow, or drop a candidate. Hard filters come first; a candidate that fails one is dropped without further scoring. Report where the evidence for a recommendation is incomplete.

## Hard filters (from the founder profile)

| Filter | What should survive |
| --- | --- |
| Get paid | The founder can receive money through this channel or provider from their country. Verified today on an official page and linked. |
| Fit the budget | Required fees and test costs fit the profile budget, verified on official pages. |
| Fit the builder | A sellable first version is buildable with the founder's skills and an AI coding assistant within the profile's time. |
| Fit the sales tolerance | In `solo-inbound` mode there is a tier A–C channel from inbound-channels.md. Outbound-only ideas are dropped. |
| Not already explored | Not in `opps.py exclusions`, unless its revisit rule allows it and the new evidence addresses the old reason. |

## Core checks

| Check | What should survive |
| --- | --- |
| Proof of money | At least one comparable product with a visible price plus installs, reviews, sales, or public revenue, at evidence grade A (see risk-checks.md). An empty category with no paid competitor is a warning, not an opportunity, unless you can show where that demand is paid for today. |
| Wedge against the paid competitor | A concrete reason a segment of buyers would pick this: price, platform, language or country, segment, neglect, or simplicity, supported by reviews, pricing pages, changelogs, or listings. Drop only when a free, good substitute is already built into where the buyer works, or no wedge has evidence. |
| Inbound discoverability | The primary channel passes the zero-review discoverability check in inbound-channels.md. |
| Deliver value online | The buyer can install or sign up, supply what the product needs, and get a useful result without bespoke setup or training. State what the first session accomplishes. |
| Repeat or recurring value | Name what brings the buyer back, if anything. A one-time purchase is acceptable in the stair-step approach; recurring value is a bonus that justifies a subscription. |
| Fit the intended market | Identify the buyer and the first country or language market. Use local evidence for the problem, alternatives, and channel. Flag changes needed for a second market. |
| Swap the industry | The product relies on a real constraint, document, format, or rule of this market, so it is not a generic tool with nouns swapped. |
| Find the owner of the cost | Name who pays, what problem they pay to avoid, and how often it happens. |
| Bound the implementation | State the inputs, how the key operation works, and what limits the first version. Watch for hard integrations or products that need several parties to switch. |
| Try the cheaper fix | If a checklist, a template, or a saved export removes most of the cost, consider selling that template or a productized service instead of software. |

## Advisory checks for deep B2B products

Apply these strictly in `team` or `solo-sales` mode, or when the idea is a B2B workflow product priced above simple tools. In `solo-inbound` mode they are advisory: a simple tool with proven demand, a wedge, and a working channel passes even if it mostly reads, matches, displays, or reminds.

| Check | What it asks |
| --- | --- |
| Give the operator perfect records | If the business's data were complete and its staff attentive, would the problem disappear? If so, the value may be thin for a high price. |
| Remove the interface | Describe the product in one sentence. If the mechanism is only reading, matching, displaying, routing, or reminding, look for an action it enables that the buyer could not take before. |

## Scorecard

Score each finalist 1–5, save it with `python3 scripts/opps.py set <id> --scores money,wedge,channel,build,payout,speed`, and show the row in the deliverable. Any hard filter failed means the idea is not shown as a recommendation. After the scorecard, run [the risk checks](risk-checks.md).

| Idea | Proof of money | Wedge | Inbound channel | Build fit | Payout fit | Speed to first $ | Weakest CENTS letter | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

Guidance: 5 means verified with links; 3 means plausible with partial evidence; 1 means assumed. Rank by total, then by speed to first dollar. Explain any score of 1 or 2.

## Make each round different

Compare candidates by buyer, wedge, channel, and product form. Merge entries that solve the same failure the same way. For follow-up rounds use everything in `opps.py exclusions` as exclusions unless the user asks for variations. When discovery stalls, change the product form or channel, not just the industry.

## Identify the next decision

Use the strongest disconfirming fact to rank the shortlist and name it when it changes the recommendation. The validation test should target the assumption that makes the product possible or valuable.
