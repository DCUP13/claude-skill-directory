# Money angles

Generators that start from demand people already pay for or are actively searching to replace. Each angle lists what to look for, how to search cheaply, and what counts as a signal. Add every signal to the database right away (`scripts/opps.py add ... --source <angle>`), not to your context.

Script paths are relative to the skill directory, for example `python3 <skill dir>/scripts/scan.py wp search "booking" --abandoned`.

## 1. Abandoned demand

Listings with many users and signs of neglect: no update for two or more years, low rating, open support threads, or "abandoned" in reviews.

- Scripts: `scan.py <wp|amo> search "<task>" --abandoned`, `scan.py cws item <ids>` for Chrome extensions found by web search (`site:chromewebstore.google.com "<task>"`), `scan.py appstore search "<task>" --platform ios|mac` and look for STALE with many ratings. Then `reviews.py <source> <id> --themes-only`.
- Signal: users or ratings above the threshold plus STALE or LOWRATE plus reviews naming the problem.
- Wedge: a maintained, modern replacement with an import path from the old tool.

## 2. Orphaned users

People forced to leave a product: closed WordPress plugins, extensions broken by Chrome's Manifest V3 transition, apps removed from stores, products shut down after an acquisition, free tiers removed.

- Search: `"This plugin has been closed as of" <task> site:wordpress.org`, `"[product] shutting down"`, `"[product] discontinued" alternative`, `"no longer supported" extension <task>`, `"Manifest V3" "[extension]" alternative`. Check a closed plugin with `scan.py wp plugin <slug>`.
- Signal: a dated shutdown or closure plus people asking for alternatives (`suggest.py "<product> alternative"`).
- Note: speed matters; orphaned users pick a replacement within weeks or months.

## 3. Compliance deadlines

A rule with a date that forces businesses to change a tool or process: accessibility requirements, e-invoicing mandates, tax reporting formats, data-retention or consent rules, platform API shutdowns.

- Search: `"<country> e-invoicing mandate" <year>`, `"mandatory from" <year> <rule> small business`, `"API will be deprecated" <platform> <year>`, `"sunset" API <platform>`.
- Verify every deadline on an official source (government, regulator, platform developer docs) and record it in `deadlines.csv` in the data directory with the source URL and the date checked. Do not rely on memory or secondary blogs for dates.
- Signal: an official date within roughly 3–18 months plus small businesses asking how to comply.
- Risk: legal compliance tools carry liability; frame the product as a helper (format conversion, checklist, report), not legal advice.

## 4. Integration gaps

Two popular tools that buyers use together without a connector.

- Search: the integration directories of each tool (Zapier, Make, Shopify, HubSpot, Slack, Notion, Airtable), plus `suggest.py "<tool A> <tool B>"` and `"<tool A> <tool B> integration"`.
- Signal: both tools have large user bases, there is no native or well-rated connector, and people search or ask for it.
- Risk: one of the vendors may build it; check their public roadmap or changelog.

## 5. Spreadsheet and template sellers

Templates that sell well prove a workflow people pay to organize. An app can do the same job better.

- Search: `site:etsy.com "<task> template" spreadsheet`, Gumroad Discover, Notion template galleries, `"<task> spreadsheet template"`. Look at sales counts or reviews where shown.
- Signal: several templates with visible sales for the same job, and reviews complaining about manual work, formulas breaking, or lack of sharing.
- Two products: a better template (fast to test) or a small app that automates it.

## 6. Productizable gigs

Services bought repeatedly on freelance marketplaces that software or a fixed-scope package could deliver.

- Search: Fiverr, Kwork, Upwork categories and `site:fiverr.com "<task>"`. Fiverr and Upwork often block scripts; use web search snippets and a browser for a few pages.
- Signal: many sellers with many orders for the same narrow task at a stable price.
- Two products: a productized service listed on the same marketplace (fast first money), then a tool that does most of the work.

## 7. Unbundle a big tool

One feature of a large product that people pay a separate tool for, or complain is buried or expensive.

- Search: `"<big tool> for <task>" too expensive`, `"only use <big tool> for"`, `suggest.py "<big tool> alternative for"`, review complaints about price for one feature.
- Signal: a group of buyers using a small part of an expensive tool, and existing small tools that sell the one feature.

## 8. Buy instead of build

A small existing product with traffic and revenue can be the fastest path to "buyers already come". Only when the profile budget allows.

- Search: Microns, Acquire.com, Flippa listings in the founder's skill area. Seller claims are claims: check traffic sources, revenue proof, and why they sell.
- Signal: organic or marketplace traffic, a product the founder can maintain, a price within budget, and a fix the founder can make (price, platform, language, neglect).

## 9. Language arbitrage

See public-research.md. A product proven in English without a good local version in the founder's languages, where local buyers can pay and payouts reach the founder.

## Choosing angles

- Use at least three different angles in the wide scan, matched to the founder's skills and accepted product forms.
- Prefer angles 1, 2, and 3 when the founder wants buyers to come on their own: those buyers are already searching.
