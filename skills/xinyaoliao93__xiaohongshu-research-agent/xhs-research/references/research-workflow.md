# Research workflow

## Natural-language task parameters

Resolve every request into these parameters before collection:

- **Keyword/topic:** use the user's exact term or a faithful, explicit search term. Do
  not silently broaden the subject. Ask when no usable topic is supplied.
- **Time range:** preserve the stated start/end dates or relative period. If absent, use
  no time filter and say so. Resolve relative dates against the collection date. A
  requested range must never be silently dropped.
- **Maximum detail visits:** an explicit numeric bound overrides the default. Otherwise,
  pass and disclose `--max-posts 3`. “All” never removes this bound; it means all safely
  accessible current-run results within the active bound, never the full platform corpus.
- **Comments:** ordinary requests for opinions/comments pass `--load-all-comments`;
  visible reply expansion remains optional. A request for replies, or for
  all/全部/所有 comments/评论, passes both comment flags as defined below. Comments and
  replies are always best effort and never complete by implication.
- **Comment item limit:** an explicit numeric bound overrides the default. Otherwise,
  pass and disclose `--max-comment-items 20`. This flag sets a parent-comment target.
  Replies do not count toward that target, so the normalized total may exceed `N` when
  visible replies are expanded. UI comment loading remains best effort, not a strict total
  cap.
- **Output language and focus:** follow the requested language, questions, stakeholder,
  and report emphasis. If absent, use the user's language and a general synthesis.

Ask a concise clarification only when the missing topic or a materially ambiguous bound
would change the run. Otherwise state the chosen conservative interpretation.

### Quick intent rules

- No numeric bounds: `--max-posts 3 --max-comment-items 20`. These are per-run
  conservative defaults and must be disclosed.
- Ordinary opinions/comments: add `--load-all-comments`; visible reply expansion remains
  optional unless replies are requested.
- “All/全部/所有 comments/评论” or an explicit replies request: add
  `--load-all-comments --click-more-replies`. Report comments and visible replies as best
  effort, with no completeness claim. Explicit numeric bounds override defaults, but
  “all” never silently removes bounds.

## Collection

1. Resolve the runtime repository as described in the main skill.
2. Confirm the isolated profile is connected and logged in; login challenges remain
   human-only.
3. Invoke only `research_keyword.py`, once per explicit search term, using the repository's
   locked Python interpreter and supported options: `--keyword`, `--max-posts`,
   `--load-all-comments`, `--click-more-replies`, `--max-comment-items`,
   `--published-after`, and `--published-before`. The canonical invocation must pass
   `--published-after` and/or `--published-before` for every requested boundary.
4. Keep terms and detail visits serial. Preserve raw responses before processing and
   deduplicate candidates by feed ID.
5. Stop immediately on QR, CAPTCHA, security verification, login challenge, or
   risk-control signals. Record the stop and do not retry around it.
6. The current runtime implements those flags as inclusive local filters over successfully
   detailed records; verify and report the resulting local time scope. For an older runtime
   that lacks the flags, a disclosed local post-detail filter is the only fallback. If that
   fallback cannot enforce the requested range, stop and disclose that the request cannot
   be met. Search results that were not detailed cannot be reliably time-filtered.

Analyze the processed local dataset only. Separate directly relevant, adjacent or
ambiguous, promotional or duplicated, and clearly irrelevant records. Record exclusion
reasons. Group relevant evidence into solution routes, prerequisites, suitable scenarios,
positive/negative/mixed opinions, recurring objections and risks, disagreements, and
unresolved questions. Evidence-weight recommendations by relevance, recency, diversity,
agreement or disagreement, and collection coverage; popularity is not proof.

The run's coverage boundary is the safely accessible results actually returned and
processed during this run. It makes no claim about hidden, deleted, unreturned, or
otherwise inaccessible content.
