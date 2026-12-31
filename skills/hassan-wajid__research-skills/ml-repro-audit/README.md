# ML Reproducibility Audit (`ml-repro-audit`)

Pre-submission ML reproducibility, data-leakage, secret-hygiene, and paper-vs-code integrity auditor.

## Five-Pass Audit Protocol

1. **Pass 1 — Repo Hygiene & Secret Scan:** Checks for committed `.env` files, hardcoded API keys, machine-specific absolute paths, missing dependency manifests, and large binary artifacts.
2. **Pass 2 — Data Leakage & Split Integrity:** Audits `fit` / `fit_transform` ordering relative to splits, entity/group overlap, and test-set threshold/prompt tuning.
3. **Pass 3 — Statistical & Compute Fairness:** Checks seed determinism (`torch`, `numpy`, `random`) and fair baseline tuning/parameter budgets.
4. **Pass 4 — Paper-vs-Code Sync Audit:** Cross-checks `.tex` / `README.md` hyperparameters, losses, and metrics (`F1-macro` vs `F1-micro`, `AUROC`, `Recall@K`) against executable code.
5. **Pass 5 — Fresh-Clone Reproducibility Verdict:** Produces prioritized blockers and exact reproduction commands, tagging every check `[PASS]`, `[WARN]`, `[FAIL]`, or `[NOT VERIFIED]`.

## Starter Prompt

```text
Run ml-repro-audit on this repository before public release. Execute scripts/audit_repo.py first, then audit train/eval splits for leakage and compare README claims against actual scripts.
```

## CLI Scanner (`scripts/audit_repo.py`)

```sh
python skills/ml-repro-audit/scripts/audit_repo.py --repo /path/to/ml-repo
```

Optional JSON report output:

```sh
python skills/ml-repro-audit/scripts/audit_repo.py --repo /path/to/ml-repo --out audit_report.json
```

See [references/leakage_checklist.md](references/leakage_checklist.md) for the manual split and paper-sync inspection checklist.
