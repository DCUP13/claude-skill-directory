# Anti-Sycophancy & Idea Maturity Rubric (0–25 Scale)

Score each of the 5 dimensions from `0` to `5` only after rigorous cross-examination. Never award `4` or `5` without concrete refutation thresholds or controls.

| Dimension | 0–1 (Raw Intuition) | 2–3 (Emerging Hypothesis) | 4–5 (PhD / Venue-Ready) |
| :--- | :--- | :--- | :--- |
| **1. Problem Sharpening** | Broad goal ("make AI safer/brain-like"); no failure case cited. | Concrete task identified, but unclear why SOTA fails fundamentally. | Quantified failure mode, explicit operating constraint, clear reason trivial tuning fails. |
| **2. Mechanistic Precision** | Hand-wavy metaphor ("inspired by sleep / predictive coding"). | Component diagram exists, but causal link to metric gain is unstated. | Operational mechanism + explicit conditions under which mechanism fails. |
| **3. Falsifiability & Controls** | Only plans to measure accuracy on one benchmark; no negative control. | Includes standard baselines, but lacks component ablations or refutation rules. | Killer 48h refutation experiment + ablation of the core claim + pre-registered failure threshold. |
| **4. Prior-Art Positioning** | Unaware of adjacent classics or recent papers. | Knows main related works, claims "we combine X and Y." | Articulates exact experimental/theoretical delta vs. closest 2-3 baselines. |
| **5. Claim Calibration** | Overclaims ("zero false negatives", "solves continual learning"). | Mostly reasonable, but extrapolates beyond tested domains. | Every claim bounded by tested assumptions, compute budget, and failure modes. |

## Maturity Thresholds
- **0–9**: Premature — do NOT write code or paper drafts yet; stay in Gate 1–2.
- **10–17**: Workable Prototype — ready for a **48-hour killer experiment** (Gate 3), not full-scale sweeps.
- **18–25**: Mature Research Plan — ready for implementation, workshop submission, or advisor pitch.

## Epistemic Red Flags (Automatic Gate Block)
- User changes the metric after seeing an objection.
- User claims biological plausibility without specifying what computational constraint biology imposes.
- User cannot name a single experimental outcome that would falsify their hypothesis.
- User equates "training-free" or "zero-shot" with "no hidden tuning/prompt leakage".
