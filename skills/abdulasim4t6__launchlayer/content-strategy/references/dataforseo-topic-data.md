# Optional Live Data: DataForSEO MCP for the Topic Strategy

DataForSEO (`mcp__dataforseo__*`) is an optional data source for the four-step topic strategy. The method works without it from user exports (Google Search Console, Ahrefs or similar).

## Rules

- Before calling it, confirm the location and language with the user, and tell them the calls are paid API requests. Wait for a go-ahead.
- Label every number with its source and date range.
- If the tools are unavailable or the user declines, ask for exports instead. Never estimate search numbers.
- Search Console stays the primary source for topical authority (branded search, step 2). DataForSEO supplements it.

## Tools per Step

| Step | What it can supply | Suggested tools |
|---|---|---|
| 1 – Competitors per theme | Who holds the top SERP positions for each theme | `serp_organic_live_advanced`, `dataforseo_labs_google_serp_competitors`, `dataforseo_labs_google_competitors_domain` |
| 1 – Competitor traffic and top pages | Estimated organic traffic, top URLs by traffic | `dataforseo_labs_google_domain_rank_overview`, `dataforseo_labs_google_relevant_pages`, `dataforseo_labs_bulk_traffic_estimation` |
| 1 – Branded vs. non-branded keywords | Keywords each competitor (and the user's site) ranks for, to split brand terms out | `dataforseo_labs_google_ranked_keywords` |
| 1 – Authority column | Backlink-based rank as a *substitute* for Moz domain authority (name it as such) | `backlinks_summary`, `backlinks_bulk_ranks` |
| 2 – MSV for keyword patterns | Search volume for patterns from the Search Console export | `dataforseo_labs_google_keyword_overview`, `kw_data_google_ads_search_volume` |
| 2 – Supplement to Search Console | The user's own ranked keywords and positions | `dataforseo_labs_google_ranked_keywords` |
| 3 – Adjacent topic ideas and MSV | Related and suggested keywords around each authority topic | `dataforseo_labs_google_related_keywords`, `dataforseo_labs_google_keyword_suggestions`, `dataforseo_labs_google_keyword_ideas` |
| 3 – Competitiveness signal | Keyword difficulty as one extra data point (not a substitute for topical authority) | `dataforseo_labs_bulk_keyword_difficulty` |
| 1, 4 – Search intent | Intent labels for keywords | `dataforseo_labs_search_intent` |
| 4 – Sub-topic keywords | Keywords and MSV per adjacent topic | `dataforseo_labs_google_keyword_suggestions`, `dataforseo_labs_google_related_keywords` |
| 4 – Competitor page inspiration | Ranking pages and their structure (headings, media) | `serp_organic_live_advanced`, `on_page_content_parsing` |

The `seo-dataforseo` skill or agent can also run these pulls, if installed. Search Console data can also come through a connected Search Console integration (for example the `windsor-ai:google-search-console` skill).
