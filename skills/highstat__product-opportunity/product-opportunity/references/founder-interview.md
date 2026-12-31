# Founder interview

Run this before any research when the profile is missing, stale (confirmed more than 90 days ago), or has unconfirmed required fields. The goal is a short set of hard facts the search can filter on, not a personality profile.

## How to ask

- Ask in the user's language, grouped and numbered, so the user can answer in a few lines. Ask the seven required questions first, in one message; ask optional ones only when they would change the search. Show the current profile value next to a question when one exists, so the user can just confirm or correct it.
- Offer example answers or options in brackets. Accept short answers.
- If your agent has a structured question tool, use it for the multiple-choice items (product forms, sales tolerance, budget band, hours) and ask the open items in plain text.
- Skip questions whose answers are already confirmed and current in the profile.
- After asking, stop and wait. Do not start research in the same turn.

## Questions

Required (marked R) must be answered or explicitly left as an assumption.

1. **(R) Country and payouts.** Where do you live and pay taxes? Which ways of receiving money from abroad do you already have or can open: local bank card and its currency, PayPal (receiving, not only sending), Wise, Payoneer, a company or bank account in another country, crypto?
2. **(R) Money budget.** How much can you spend in the first 3 months on fees, hosting, ads for tests, developer accounts? [$0 / up to $50 / up to $200 / more]
3. **(R) Time.** How many hours a week, and for how many weeks, before you need to see first money?
4. **(R) Income goal.** How much per month, and by when, would count as success? Is this side income or a replacement for a salary?
5. **(R) Building skills.** What can you build yourself with an AI coding assistant? [web app, Telegram bot, browser extension, macOS app, iOS/Android, WordPress/Shopify plugin, Figma plugin, Notion/Google Sheets templates, design, video, writing]
6. **(R) Product forms you accept.** [SaaS subscription, one-time paid app, plugin or extension, templates or digital products, productized service where you do part of the work, content or courses]
7. **(R) Sales tolerance.** [no outreach at all / outreach only to validate an idea / I am fine selling actively]
8. **Specific knowledge.** Jobs, industries, hobbies, or tools you know better than most people. Problems you have personally paid to solve.
9. **Languages and markets.** Which languages can you write a landing page and support customers in? Which countries' business habits do you understand?
10. **Existing audience and communities.** Any followers, channels, groups, forums, or professional circles where people already know you?
11. **Accounts.** Which platform accounts do you already have (Apple Developer, Google Play, Shopify Partner, Chrome Web Store developer, Gumroad, Lemon Squeezy, Paddle, Stripe, a domain, a server)?
12. **Exclusions and history.** Industries or ideas you will not do. Ideas you already tried, and what happened.

## Save the profile

Write the answers to `founder-profile.md` in the data directory (printed by `scripts/opps.py status`), keeping the format of that file. For each field record the value, `confirmed: YYYY-MM-DD` when the user stated it, or `assumed` with the reason when you inferred it. Set the mode:

- `solo-inbound` (default): one person, buyers must come through channels with built-in demand; outreach only for validation if allowed.
- `solo-sales`: the user accepts active selling.
- `team`: more than one builder or a sales partner.

Then confirm the saved profile in two or three lines and start research.
