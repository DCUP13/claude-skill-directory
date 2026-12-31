# ML Leakage & Reproducibility Audit Checklist

Use this checklist alongside `scripts/audit_repo.py` during Passes 2–5.

## 1. Repository Hygiene & Secrets
- [ ] No `.env`, credential JSON, or private key committed in git history or working tree.
- [ ] `.env.example` documents required environment variables with placeholder values only.
- [ ] No hardcoded `/home/<user>/`, `/Users/<user>/`, or `C:\Users\<user>\` paths inside `.py` or `.sh` files.
- [ ] Dependency manifest exists (`requirements.txt`, `pyproject.toml`, or `environment.yml`) with major/minor versions specified.

## 2. Data Split & Preprocessing Leakage
- [ ] Scalers, normalizers, PCA, TF-IDF vectorizers, tokenizers, and SMOTE/oversamplers are fit **strictly inside** the training fold (`fit` on `X_train`, `transform` on `X_val`/`X_test`).
- [ ] Multi-sample entities (patients, authors, speakers, video clips, documents, user sessions) use `GroupKFold` or entity-disjoint splits so one entity never spans train and test.
- [ ] Temporal datasets split strictly forward in time (no random shuffling across future timestamps).
- [ ] Near-duplicate filtering or deduplication runs before split assignment.

## 3. Evaluation & Tuning Integrity
- [ ] Decision thresholds, early-stopping checkpoints, LoRA ranks, and prompt templates are tuned on validation, never on test.
- [ ] Random seeds (`random`, `numpy`, `torch`, CUDA deterministic flags) are set and logged.
- [ ] Multi-seed mean ± std is reported when differences over baselines are small.

## 4. Paper-vs-Code Consistency
- [ ] Exact loss function, learning rate, scheduler, optimizer, batch size, and epoch count in the paper match the committed default config/script.
- [ ] Metric implementation (`macro` vs `micro` vs `weighted` average, `AUROC`, `Recall@K`) matches table headers.
- [ ] Fresh-clone `pip install` + smoke test command runs cleanly without missing files or unpushed private modules.
