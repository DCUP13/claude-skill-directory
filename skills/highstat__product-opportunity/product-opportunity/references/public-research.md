# Public research

## Start where money is visible

In `solo-inbound` mode, begin each round from sources that show buyers already paying, then work back to the problem and the wedge. Check what each source actually shows today; availability and detail vary. Use `scripts/scan.py`, `scripts/reviews.py`, and `scripts/suggest.py` before opening pages, and see [money angles](money-angles.md) for search recipes. If a script fails, run `scripts/selftest.py` and fall back to web search for that source.

| Source | What it can show |
| --- | --- |
| Marketplace listings (Chrome Web Store, Shopify App Store, WordPress.org, Figma Community, Raycast, Setapp, Mac App Store, Gumroad, Etsy digital, Envato, Fiverr / Kwork) | price, installs or user counts, review counts and dates, listing age, recent complaints |
| Marketplaces for buying small online businesses (Acquire.com, Microns, Flippa) | asking price, stated revenue, traffic source, and why the owner sells; treat seller claims as claims |
| Public-revenue communities (Indie Hackers product pages, founders who share revenue on X) | stated revenue and the channel that produced it; trace to the original post |
| Review sites (G2, Capterra, app store reviews) | recurring complaints that point to a wedge |
| Pricing changes, sunsets, and abandoned products (vendor announcements, changelogs, "Killed by Google"-style lists) | buyers forced to look for an alternative right now |
| Search demand (autocomplete, "[competitor] alternative" results, Google Trends, free keyword tools) | whether people search for the task or for alternatives; relative, not absolute, volume |
| Freelance and job platforms | tasks people pay a person to do repeatedly, which may be productized |

## Build the search from how buyers work and buy

For an open brief, start across distinct buyer groups and types of work. Run independent searches in batches when the tools allow. Pair discovery from the work with discovery from the buying path. Use buyer vocabulary to find repeated tasks, incoming requests, fees, workarounds, and operational limits. Start the other way from places businesses actively seek and buy software, then trace repeated requests or feature gaps to the work that creates them. Treat channels with existing purchase intent as more informative than broadly popular communities.

Open promising hits. Read the thread, docs, or listing in context and collect the exact words buyers use for the task and its output. Search again using those words to find an independent operator, the current workaround and its costs, the nearest substitute, and the likely acquisition entry point. Run a separate search for disconfirming evidence, including exact outcome terms with current product and integration names. Search for the result the buyer needs rather than the proposed product category alone.

## Verify what is current

- Anchor the research to the current date. Use recent results to spot newer requests, workflow changes, and product releases. Use older operator accounts when they explain a durable constraint and check whether fresh evidence shows it still matters. Verify the date of the event as well as the date of the post or page update. A recently published summary can describe a resolved issue.
- For each serious candidate, inspect the nearest incumbent's current feature docs, integration docs, changelog, marketplace listing, and pricing as relevant. Check availability by country and plan. Revisit old complaints against later releases, migrations, and services that now do the work. Date material claims about market coverage. Sparse search results leave coverage uncertain.
- Use verified shifts in platforms, tooling, buyer behavior, or rules to look for emerging needs. Trace each shift to a change in the buyer's actual workflow or ability to pay. Use an official source for the change and independent evidence for the operational effect. A trend mention or launch announcement is a discovery lead.

## Change direction when the search stalls

Keep a short working list of candidates, source links, what disqualified each, and which branch to open next. If a tool already covers the exact outcome, investigate a narrower segment only when there is a concrete reason it cannot use that tool. If buyers have the problem but there is no low-touch channel, start the next round from a place buyers actively search for products and work back to their needs. If results repeat the same incident or vendor claim, switch workflows, source types, or search terms rather than collecting more copies. Try a materially different set of buyers and workflows before settling for the strongest lead. Stay within the audience and country constraints the user set.

## Check whether it travels across markets

Search the first market in the buyer's working language. Confirm that the same operating role, trigger, and paid outcome exist in another plausible country when considering a global niche. Look for independent local evidence and a reachable buying channel there. Check whether the product depends on local documents, rules, payment rails, dominant integrations, units, or vendor norms. Choose the first market on evidence and ease of distribution. Label cross-border reach as plausible where the second market's demand or channel is still unverified.

## Language arbitrage

A product proven in English may have no good equivalent in the languages the founder speaks (from the profile). Search the same task in those languages and in their marketplaces and search engines. Count it as a wedge only when local buyers search for the task, the local alternatives are weak or missing, and the founder can get paid by those buyers: check payment methods buyers in that country can use and whether payouts reach the founder's country. Local rules, formats, and payment habits can make this a different product; say so.

## X / Twitter

- Combine `site:x.com` or `site:twitter.com` with terms drawn from the buyer's own vocabulary. Search both domain names when useful. Relax quotes, change the terms, or focus on practitioner replies if the first pass is sparse. Prioritize firsthand descriptions and replies from others with a separate case. When time matters, narrow the dates and verify the post date against relevant product changes.
- If native X search is already available through an authorized session or tool, use keywords, exact phrases, account or reply filters, and dates as appropriate. X's web Advanced Search requires sign-in. [X Advanced Search guide](https://help.x.com/en/using-x/x-advanced-search)
- Open the original post or thread before citing it as evidence. If only snippets appear or the post is gated, keep it as a search lead. Check the claim in independent sources and report whether X yielded usable posts. If the user asked for X-only coverage, disclose the access limit and offer precise queries or ask for post URLs if that would unblock the work.

## Access limits

Reddit and X often block direct reading or require sign-in. If your agent has an authorized reader tool for those platforms, use it. Otherwise use search-engine snippets as leads, and corroborate them in sources you can open. Say which platforms you could not read.

## Where else to look

| Question | Sources that can answer it |
| --- | --- |
| What actually breaks? | Relevant subreddits, trade and product-support forums, public LinkedIn posts, and public operator communities such as trade groups or indexed Telegram channels. Developer workflows may surface in GitHub issues or technical forums. Start with communities where the target buyer works. |
| What do people do about it? | User replies showing workarounds, review excerpts with concrete feature gaps, public templates and spreadsheets, manuals, trade-association guides, and RFP requirements. |
| Does the problem already cost money? | Published contract awards, service price lists, job ads allocating staff time, and operator accounts with specific costs. Verify which task the spend covers. |
| Who already solves it? | Official product and integration docs, changelogs, plan pages, support forums, specialist agencies, app marketplaces, and process changes that remove the work. |
| Where can the product reach buyers? | Run the zero-review discoverability check in [inbound channels](inbound-channels.md). Also: search results for the actual task, relevant software marketplaces, industry directories and associations, and public communities that buyers use. Open the specific destination, check what buyers can discover there, and trace how they could reach signup. Verify listing eligibility and fees where they matter. Record whether the channel depends on manual sales, a partnership, or event attendance. |

## Record and challenge the evidence

- Keep the original link, date, apparent role or source type, workflow detail, and what each source establishes. A public operator story establishes a reported case. A manual establishes how something works. A contract award establishes spend on its stated scope. Label gaps in frequency, geography, cost, and willingness to pay.
- Trace reposts, press coverage, founder threads, and review roundups to their originals. Count multiple mentions of the same incident or vendor claim once. Treat likes, launch rankings, “I'd pay” replies, and secondhand summaries as leads. Give more weight to independent reports that agree on the sequence of events or a document that supports why the failure recurs.
- Check whether the evidence is about the target buyer and current workflow. An old complaint about a feature may predate a fix. A complaint from another country may depend on local forms or rules. Link to the exact official feature or pricing page for claims about the current substitute. Say what was checked when coverage or price is unclear.
- Report the limits of the search. A single case can merit follow-up. Keep it as a lead if you cannot corroborate recurrence. Sparse results leave market and competitive coverage uncertain. A buyer's actual paid pilot is stronger evidence of willingness to pay than public interest.
