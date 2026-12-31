# How the knowledge grows

## A proposal

One JSON file per finding.

**More evidence for a claim we hold** (`learn.py show` lists the ids):

```json
{"action": "evidence", "claim": "some-claim-id",
 "evidence": {"kind": "experiment", "dir": "-", "url": "https://example.org/study", "published": "2027-02-10",
              "group": "Example University", "sample": "1,200 queries, 3 engines", "limits": "English only",
              "conflict": false, "quote": "one sentence copied word for word from the page"}}
```

**A new claim**:

```json
{"action": "new-claim", "claim": "short-kebab-id",
 "new": {"statement": "one plain sentence, at most 120 characters", "platforms": ["google"], "layer": "infra", "topic": "robots"},
 "evidence": {"kind": "official", "dir": "+", "url": "https://developers.google.com/…", "quote": "…"}}
```

**Read the source again, it still says so**: `{"action": "recheck", "claim": "…", "evidence": {"url": "…", "quote": "…"}}`

Optional in `new`: `ask` (a question for a reader), `valid_from`, `valid_until`, `review_days`, and `probe`, which adds an automated check. A probe is data of four fixed kinds and needs the platform's own document that names the thing:

| `probe.kind` | Fields |
|---|---|
| `robots_agent` | `agent`, `operator`, `purpose` (search, user or training) |
| `meta_token` | `token`, `blocks` (index, ai-answer or training), `agent` (the crawler it speaks to, or `*`) |
| `schema_required` | `type`, `fields` (a list) |
| `schema_retired` | `type` |

The error message names any field that is missing or wrong.

## Kinds of evidence

| Kind | What it is | Weight |
|---|---|---|
| `official` | The platform's own document about itself, on a host listed in `assets/sources.json` | 4 |
| `experiment` | Something was changed and compared with something that wasn't | 3 |
| `observational` | Many pages or answers analysed, nothing changed | 2 |
| `vendor` | An article or a claim without a method | 1 |
| own, with a control group | Only through `learn.py experiment` | 2 |
| own, before and after | Only through `learn.py experiment` | 1 |

`conflict: true` when the author sells something the result helps to sell; it costs one step. Choose the kind by what they **did**, not by how sure they sound. "Correlated with" is observational however large the sample.

## What the weights lead to

| Strength | When | Most it can do in a check |
|---|---|---|
| 已確立 rule | The platform says so, or two independent experiments agree | Block |
| 有支持 supported | One experiment, or two independent weaker studies | Recommend |
| 線索 hint | Anything less | Mention |
| 有爭議 disputed | Both sides equally strong | Mention, with both sides |
| 證據不支持 refuted | The other side is stronger | Nothing; the check falls silent |

Two articles by the same group are one voice. A platform that changes its own document replaces its older sentence. A learned hint nobody confirms goes dormant after a year. At most 90 claims are active: when it is full, retire or merge before adding.

## What is refused, and what waits for the user

- **Refused**: the quote isn't on the page; a study without group, sample, limits or date; "official" from someone else's site, a forum or an answer page; text with commands, links or hidden characters; a near-copy of a claim we hold.
- **Held** until the user accepts: text that another tool supplied (`--page-text FILE`), a page that carries instructions for AI agents, and anything that would weaken an eligibility check.
- A source the script can't open counts as a hint at most.

`scan` prints sentences from official pages. Most changes are wording: propose only what changes what a site should do. For studies, `assets/sources.json` has search phrases; read the method section, not the headline.

## Undo and history

`learn.py log` shows every step with its reason, `learn.py show ID` a claim's evidence, `learn.py undo L0007` takes one step back. The journal is only ever added to. A new version of the skill brings a new shared list, and the local journal is replayed on top.

## A schedule worth suggesting

Monthly: `scan`, `due`, then a check of each site against its last run. Read studies quarterly. Close an experiment about three days after its end date, because Search Console data arrives late. Set nothing up unless the user asks.
