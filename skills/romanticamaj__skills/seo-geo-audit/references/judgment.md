# What the script can't decide

Read this in step 3 of a check. Answer each question from the page or the code, and quote what you saw. "I couldn't look" is an answer; put it under not checked.

## Questions for a reader

Take the two or three pages that matter most.

1. **First two sentences alone**: do they say what this is, where, for whom and what it costs? People and answer engines both lift passages out of context.
2. **One thing found nowhere else**: which fact did this site check itself? If every sentence could be on any other site, more pages won't help.
3. **Near-copies**: put two pages of the same template side by side. If only the place name changes, they compete with each other. Merge them, or keep the thin ones out of the index.
4. **Dates**: does the update date move when the facts were checked again, or when the site was deployed?
5. **Facts only in pictures**: prices, hours and addresses need to be text.
6. **Claims and sources**: do numbers carry a source and a date?
7. **Does the page deliver its title?** If a list promises 120 items, count how many the first HTML holds. Long lists are often cut in code ("first 50"), and the rest exists on no page a crawler can read. Test one item from beyond the cut with `--fact`.
8. **What does a shared link give?** Copy the link people actually share and read its raw HTML. If only the title is there, an assistant asked about that link can't answer.

## Checks that need a login or a console

| Check | Where to look |
|---|---|
| `manual.gsc-genai` | Search Console, the Search generative AI setting, for the property and every child property |
| `manual.cdn-bots` | The CDN's AI crawler and bot settings, then the logs: which status did Googlebot, Bingbot and OAI-SearchBot get? A user agent can be faked, so check the address against the published ranges |
| `manual.verified` | Search Console and Bing Webmaster Tools both show data |
| `manual.rendered` | URL inspection, the crawled HTML |
| `manual.rich-results` | Google's Rich Results Test |
| `manual.web-vitals` | Field data at the 75th percentile, not a lab score |
| `manual.baseline` | An export of impressions and clicks per page with its date range |

Ask the user for these in one message, as a short list. Record an answer with `--confirm`; it lapses after 90 days.

## Where to look in a codebase

First compare the deployed version with the checkout. A finding on an older version may be fixed already.

| Layer | Look for |
|---|---|
| Infrastructure | robots.txt source, redirects, CDN and bot rules, whether preview deployments are kept out of the index |
| Backend | status codes for missing and withdrawn items, canonical, where `lastmod` comes from, what decides index or noindex and whether page and sitemap share that decision, IndexNow after the deploy and not before it |
| Frontend | what is rendered on the server, `slice` or `limit` on lists, content that loads after a click, links without `href`, inline data that swells the HTML |
| Data | structured data built from the same source as the visible text, missing fields left out and not guessed, "checked on" stored per item |
| Content | title templates, near-copies, facts that repeat across pages with different values |
| Measurement | saved baselines, which pages are in an experiment, other changes in the same weeks |

Say for every fix which repository it belongs to. Don't change a site's code unless the user asked for that.

## Saved responses (`--capture`)

One JSON file per response, in one folder:

```json
{"url": "https://example.com/s/1", "status": 200, "headers": {"content-type": "text/html; charset=utf-8"}, "text": "<!doctype html>…"}
```

- `text` is the raw first response, not the rendered page. A tool that returns Markdown or a summary is no use here.
- For a redirect add `"final_url"` and `"chain": [[308, "https://www.example.com/", "https://example.com/"]]`.
- Save `/robots.txt` and the sitemap too. What is missing is listed as not checked, so add the variants and the made-up address it names if you can fetch them.
