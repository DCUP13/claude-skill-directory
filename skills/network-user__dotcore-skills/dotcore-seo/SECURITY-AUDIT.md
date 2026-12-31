# Static upstream audit

Source: [AgriciDaniel/claude-seo at 56bf97ddef1c700f92da6c7b2b1662ac77bd261b](https://github.com/AgriciDaniel/claude-seo/tree/56bf97ddef1c700f92da6c7b2b1662ac77bd261b). Retrieved as a bare Git snapshot and read without checkout or execution. Independent archive inventory confirmed 646 regular files, 30 main + 8 extension skill entrypoints (33 distinct names), 24 agent cards (21 distinct). This was a static review of entrypoints and execution paths, not a proof that every upstream script or dependency is secure. No upstream installers, agents, tests, hooks or commands ran.

## Update and execution paths

| Component | Observed behavior at pinned revision | Adaptation |
| --- | --- | --- |
| [Shell installer](https://github.com/AgriciDaniel/claude-seo/blob/56bf97ddef1c700f92da6c7b2b1662ac77bd261b/install.sh) / PowerShell installer | Downloads a tagged checkout, modifies installed skill files, can run runtime setup. A version tag is not an immutable SHA. | No installers or uninstallers. |
| [Runtime](https://github.com/AgriciDaniel/claude-seo/blob/56bf97ddef1c700f92da6c7b2b1662ac77bd261b/scripts/runtime.py#L363-L387) | Creates venv, installs from requirements and can download Chromium. | No execution or dependencies. |
| [Hooks](https://github.com/AgriciDaniel/claude-seo/blob/56bf97ddef1c700f92da6c7b2b1662ac77bd261b/hooks/hooks.json) / host manifests | Claude hook wrappers launch Node/Python and can access tool payloads. Runtime Lighthouse variants and some extension setup paths can download packages via npm. | No host manifests, hooks, npm packages or tool allowlists. |
| [FLOW synchronization](https://github.com/AgriciDaniel/claude-seo/blob/56bf97ddef1c700f92da6c7b2b1662ac77bd261b/scripts/sync_flow.py) / SEO updates | FLOW can fetch and rewrite local prompt files; not necessarily pinned. SEO update chronology is local documentation, not a package updater. No persistent self-update mechanism was identified in the reviewed paths. | No remote synchronization or automatic updates; no separate CC BY FLOW text copied. |
| [Public crawling, credentials and exports](https://github.com/AgriciDaniel/claude-seo/blob/56bf97ddef1c700f92da6c7b2b1662ac77bd261b/PRIVACY.md) | Base audit may use the host's network tools and public dataset downloads. Configured extensions can send URLs/page or query data to third parties and read credentialed reports. Some operations write or incur costs. | Offline evidence first, bounded approved browsing only, no keys, API calls or external writes. |
| Repository automation | CI/devcontainer and extension packages perform their own setup, outside skill review scope unless analyzed as an execution path. | None bundled. |

Use the bundled MIT license for provenance. A refreshed version requires a new manual review, not a remote update at invocation time.

## Each upstream entrypoint

“Decision” describes the corresponding feature in this adaptation. No upstream entrypoint was copied verbatim or granted tool permissions.

| Upstream path | Static finding / capability | Decision |
| --- | --- | --- |
| `extensions/banana/skills/seo-image-gen/SKILL.md` | Gemini or MCP, costs and image generation; dedicated prompt/cost logging and direct fallback | no generation; SEO image review in separate reference |
| `extensions/bing-webmaster/skills/seo-bing/SKILL.md` | Webmaster credentials and IndexNow submission | export analysis; no submission |
| `extensions/dataforseo/skills/seo-dataforseo/SKILL.md` | paid provider calls, credentials and cost ledger | supplied exports only |
| `extensions/firecrawl/skills/seo-firecrawl/SKILL.md` | credentialed external crawler, sends URLs to provider | analyse supplied crawl exports only |
| `extensions/matomo/skills/seo-matomo/SKILL.md` | token-authenticated server reports | analyse supplied report exports only |
| `extensions/posthog/skills/seo-posthog/SKILL.md` | HTTP MCP, project analytics reads | supplied analysis exports only |
| `extensions/shopify/skills/seo-shopify/SKILL.md` | environment probe and store crawl | check user-provided product and feed data |
| `extensions/unlighthouse/skills/seo-unlighthouse/SKILL.md` | npm launches scanner, can generate report files | analyse supplied report exports only |
| `skills/seo-agentic/SKILL.md` | Lighthouse via npm, API and policy drafts | static agent UX and evidence review |
| `skills/seo-audit/SKILL.md` | automated crawl, multiple tools and stored output | bounded representative sampling |
| `skills/seo-backlinks/SKILL.md` | bulk data downloads, backlink crawl and provider calls | analysis of supplied backlink exports |
| `skills/seo-bing/SKILL.md` | Webmaster credentials and IndexNow submission | export analysis; no submission |
| `skills/seo-cluster/SKILL.md` | crawl, optional autocomplete/paid SERP, generated files | intent grouping from supplied evidence |
| `skills/seo-competitor-pages/SKILL.md` | competitive research and external evidence | comparison from user-approved sources |
| `skills/seo-content-brief/SKILL.md` | references, keyword and competitor evidence | section plan, evidence and outcomes |
| `skills/seo-content/SKILL.md` | HTML fetching and text-rewrite script writing output | read-only content quality assessment |
| `skills/seo-dataforseo/SKILL.md` | paid provider calls, credentials and cost ledger | supplied exports only |
| `skills/seo-drift/SKILL.md` | local baselines and repeated fetching | one-off diff of supplied snapshots |
| `skills/seo-ecommerce/SKILL.md` | render/crawl, optional paid merchant checks | product and feed consistency from evidence |
| `skills/seo-flow/SKILL.md` | remote synchronization and separate CC BY 4.0 material | not copied; original audit workflow instead |
| `skills/seo-geo/SKILL.md` | simulated search observations, local chronology script | evidence-based AI-visibility review |
| `skills/seo-google/SKILL.md` | API key/OAuth/service account and project reads | supplied GSC, GA4 and CWV reports |
| `skills/seo-hreflang/SKILL.md` | language mapping with validation inputs | reciprocal language/region checklist |
| `skills/seo-image-gen/SKILL.md` | Gemini or MCP, costs and image generation | no generation; SEO image review in separate reference |
| `skills/seo-images/SKILL.md` | remote image probes, optional IPTC file mutation | read-only image metadata and UX review |
| `skills/seo-local/SKILL.md` | profile and citations research, local schema evaluation | local-site checklist, no profile edits |
| `skills/seo-maps/SKILL.md` | Maps API credentials, grid calls and provider costs | read supplied grid and lookup reports |
| `skills/seo-page/SKILL.md` | network render and extraction scripts | single-page review from accessible evidence |
| `skills/seo-plan/SKILL.md` | site and keyword evidence for strategy | manual backlog and measurable outcomes |
| `skills/seo-posthog/SKILL.md` | HTTP MCP, project analytics reads | supplied analysis exports only |
| `skills/seo-programmatic/SKILL.md` | mass generation/release practices and similarity checks | sample and propose pilot, no batch writes |
| `skills/seo-publish/SKILL.md` | Git branch/PR and optional CMS operations | pre-publication QA only |
| `skills/seo-schema/SKILL.md` | HTML fetch and GSC inspection | static schema, visible facts and rich-result eligibility |
| `skills/seo-shopify/SKILL.md` | environment probe and store crawl | check user-provided product and feed data |
| `skills/seo-sitemap/SKILL.md` | discovery and optional expansion through URL lists | bounded comparison of provided sitemap and URL sample |
| `skills/seo-sxo/SKILL.md` | rendering and cross-source UX research | review provided pages and snapshots |
| `skills/seo-technical/SKILL.md` | network transport checks, scripts, optional PageSpeed | technical SEO checklist; no active probing |
| `skills/seo/SKILL.md` | runtime setup, conditional connector discovery, agent dispatch | dispatcher with no installs or autodiscovery |
