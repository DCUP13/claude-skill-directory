# Output contract

Every report must identify its evidence and expose collection limits. Use this structure.

## Scope and method

- Original request and interpreted topic/search terms.
- Collection timestamp, requested time range, resolved dates, output language, analysis
  focus, detail-visit bound, and comment/reply settings.
- A statement that “all” means safely accessible current-run results only, never complete
  Xiaohongshu or full-platform coverage.

## Coverage statistics

Report search candidates, candidates after feed-ID deduplication, detail attempts, detail
successes, detail failures, time-filter inclusions/exclusions, relevance inclusions,
relevance exclusions by reason, reported comment counts when available, collected comment
counts, and any risk-control stop. Report comment coverage with separate
`collected_parent_count` and `collected_total_count` fields; the total includes visible
replies and may exceed the `--max-comment-items` parent-comment target. Include both fields
below verbatim:

```yaml
completeness_guaranteed: false
comment_completeness: best_effort_not_guaranteed
```

Explain that the time filter covers only successfully detailed candidates and cannot
recover results the platform did not return. Do not convert missing detail or comment data
into zero evidence.

## Evidence and citations

For every included post, retain these fields when available:

- feed ID, post title, author display name, publication time, feed URL;
- evidence location: post body, comment, or visible reply;
- short supporting excerpt or faithful evidence summary;
- comment or reply author only when analytically necessary;
- relevance classification and any exclusion reason.

Every material conclusion, solution route, opinion summary, contradiction, minority view,
and recommendation must cite one or more supporting records. A report citation must show
the post title, author when available, feed URL, and evidence location. Never cite an
imagined, failed, or merely searched record as detailed evidence. Distinguish inference
from directly observed claims and attach a confidence level to each conclusion.

## Synthesis and limitations

Present solution routes with prerequisites and suitable scenarios; positive, negative,
and mixed opinions; repeated problems, objections, risks, contradictions, minority views,
unresolved questions; and a small evidence-weighted set worth validating first. State all
collection failures, missing fields, comment gaps, relevance exclusions, safety stops, and
other limitations.

Minimize personal data. Omit unnecessary handles and verbatim personal details. Never
copy or expose credentials, cookies, session tokens, browser-profile contents, or QR data.
Transient access data such as `xsecToken` may exist only in local Git-ignored raw artifacts
when required for reproducibility. It must never appear in processed datasets, reports,
summaries, console output, or committed files.
