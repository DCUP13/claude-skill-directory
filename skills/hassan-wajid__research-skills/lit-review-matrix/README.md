# Literature Review Matrix (`lit-review-matrix`)

Structured cross-paper comparison matrix, hidden-assumption contradiction mapper, and verified BibTeX builder. Built to replace disconnected paper-by-paper summaries.

## Outputs Produced

Running `scripts/build_matrix.py` compiles verified JSON paper records into three files:
- `literature_matrix.md`: Uniform Markdown table comparing claim, assumptions, splits, baselines/compute, results, and failure modes.
- `literature_matrix.csv`: Spreadsheet-ready CSV for Excel or Notion.
- `references.bib`: Formatted BibTeX entries for cited works.

## Starter Prompt

```text
Use lit-review-matrix to compare these papers across uniform axes (assumptions, datasets/splits, compute budget, exact metrics, failure modes). Mark any unverified number as [UNVERIFIED — check source PDF], expose two direct methodological clashes, and build the matrix via build_matrix.py.
```

## CLI Compiler (`scripts/build_matrix.py`)

Try the included sample immediately:

```sh
python skills/lit-review-matrix/scripts/build_matrix.py \
  --input skills/lit-review-matrix/examples/sample_papers.json \
  --out_dir .tmp/lit_out
```

See [references/synthesis_rubric.md](references/synthesis_rubric.md) for contradiction-mapping rules and anti-fabrication standards.
