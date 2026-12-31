# Inbound channels

"Buyers come on their own" means the buyer is already searching for a solution in a place where a new product can appear in front of them. Rank channels by how directly they carry existing purchase intent to a newcomer.

## Channel tiers

| Tier | Channel type | Examples to consider | Typical time to first buyer |
| --- | --- | --- | --- |
| A | Marketplaces with built-in search by task | Chrome Web Store, Shopify App Store, WordPress.org plugin directory, Figma Community, Notion template gallery, Google Workspace Marketplace, Atlassian Marketplace, Raycast Store, Setapp, Mac App Store, Microsoft Store, Telegram bot catalogs, Gumroad Discover, Etsy digital, Envato, Fiverr / Kwork for productized services, integration directories (Zapier, Make, Slack, Zoom, HubSpot) | days to weeks, if the zero-review check passes |
| B | Search intent with a commercial query | "[competitor] alternative", "[competitor] vs", "[task] for [platform]", "[task] tool", a free single-purpose web tool that ranks for a task query, YouTube how-to searches | months for organic SEO; faster with a small paid search test |
| C | Communities where the founder already has presence or the buyers gather | the founder's own channels and groups, niche forums, subreddits, Telegram chats, Discord servers, Product Hunt and similar launch sites | one-off spikes; repeatable only with ongoing participation |
| D | Outbound | cold email, DMs, calls, events, partnerships | excluded in `solo-inbound` mode except for validation when the profile allows it |

Pick one primary channel per idea. A second channel is a bonus, not a requirement.

## Zero-review discoverability check

Run this for the primary channel of every serious candidate and record the results with links and today's date.

1. **Buyer queries.** Write 3–5 queries in the buyer's words (from reviews, threads, and competitor listings), not the product category.
2. **Search the channel itself.** Run the queries inside the marketplace or search engine. For each query record how many results appear and what the first page looks like.
3. **Newcomer evidence.** On the first page or close to it, look for listings with few reviews or low installs, or that launched or were last updated recently. Find at least one comparable listing that appeared within roughly the last two years and reached visible installs, reviews, or sales. If every first-page result is an old listing with thousands of reviews, the channel is likely closed to a newcomer for this query; try narrower queries or another channel.
4. **Demand signals.** Collect install counts, review counts, prices, and listing ages of the top results. `scripts/scan.py` prints these for WordPress, Firefox, Chrome, App Store, and Shopify; `scripts/suggest.py` shows the queries buyers type. Review counts are a rough proxy for sales; if you convert them into a sales estimate, state the assumed review rate and label it an estimate.
5. **Wedge from reviews.** Run `scripts/reviews.py <source> <id>` on the top listings, or read recent 1–3 star reviews by hand. Repeated complaints about price, a missing platform or language, abandonment, or bloat are the wedge.
6. **Rules and money.** Check from official pages: listing fee, revenue share, review or approval requirements, whether paid listings are allowed, how money is collected (some marketplaces do not process payments and need an external provider), and whether payouts work from the founder's country.

Pass the check only when steps 3 and 6 succeed. Otherwise say which step failed.

## Notes

- A marketplace lets you appear without an audience, but the platform owns the ranking and can change fees or rules. Name that dependency.
- Search-intent pages compound over time but usually take months to rank. Do not present SEO as fast inbound.
- A free tool or free tier that ranks or lists well is a legitimate inbound engine when it leads to a paid upgrade. State what the upgrade is.
- If the founder already has an audience, tier C may beat tier A for the first sales. Use the profile.
