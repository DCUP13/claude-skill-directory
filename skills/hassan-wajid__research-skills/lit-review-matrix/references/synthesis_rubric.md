# Literature Synthesis & Contradiction Rubric

Use this rubric whenever synthesizing 2 or more papers with `lit-review-matrix`.

## 1. Anti-Fabrication & Citation Hygiene
- Never guess missing DOIs, page numbers, exact benchmark percentages, or dataset sizes.
- Write `[UNVERIFIED — check source PDF]` whenever an exact field was not directly read from a primary source.
- Separate **observed measurement** (what the paper actually evaluated) from **synthesized gap** (what remains untested).

## 2. Uniform Comparison Axes (`build_matrix.py` Schema)

| JSON Key | Required Standard |
| :--- | :--- |
| `cite_id` | Stable BibTeX identifier (`firstauthorYYYYkeyword`) |
| `title`, `authors`, `year`, `venue` | Verified bibliographic fields |
| `core_claim` | One bounded sentence stating what the method achieves under its stated regime |
| `mechanism` | Core architectural, optimization, or statistical mechanism |
| `assumptions` | Explicit preconditions (e.g., large pretraining scale, clean labels, IID split) |
| `datasets_and_splits` | Benchmarks tested plus split protocol (IID, OOD, zero-shot, cross-domain) |
| `baselines_and_compute` | Reference baselines, parameter scale, or compute regime |
| `reported_results` | Exact observed metrics + metric definitions (or `[UNVERIFIED — check source PDF]`) |
| `failure_modes` | Documented weaknesses, scaling limits, or sensitivity gaps |

## 3. Contradiction Categories to Check
1. **Assumption Clash:** Paper A assumes inductive locality bias while Paper B relies on large-scale global attention to overcome weaker inductive bias.
2. **Metric / Split Mismatch:** Papers claim superiority on incompatible metrics (`Acc@1` vs `mIoU`, `macro-F1` vs `weighted-F1`) or non-comparable pretraining/external-data regimes.
3. **Uncovered Cell:** Identify an `(Assumption × Regime)` combination absent from every paper in the table.
