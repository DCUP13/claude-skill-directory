# Dialectica Research Critic (`dialectica-research-critic`)

Adversarial Socratic research partner that refuses sycophancy and challenges every hypothesis, assumption, baseline, and claim across five maturity gates before you commit weeks to building.

## Modes

| Mode | Behavior | When to Use |
| :--- | :--- | :--- |
| `gentle-socratic` | Constructive probing questions without hostility; still blocks hand-waving | Early-stage brainstorming |
| `reviewer-2` *(default)* | Skeptical NeurIPS / ICML / CVPR Area Chair testing trivial baselines, leakage, and causal gaps | Mid-stage design & paper framing |
| `red-team` | Maximum adversarial pressure trying to break hypotheses via shortcuts and prior-art overlaps | Pre-submission & defense prep |

## The Five Maturity Gates

1. **Gate 1 — Problem Steelman & Premise Challenge:** Steelman the idea in 2 sentences, then ask why a 5-line trivial baseline doesn't already solve it.
2. **Gate 2 — Mechanism & Hidden Assumption Excavation:** Surface at least 3 hidden assumptions (shift, compute, noise, leakage).
3. **Gate 3 — Falsification & 48-Hour Killer Experiment:** Define the smallest negative control + numeric Refutation Threshold.
4. **Gate 4 — Prior-Art & Blindspot Audit:** Pinpoint the exact experimental delta vs. the closest baseline.
5. **Gate 5 — Claim Calibration & Research Brief:** Calibrate claims into bounded scientific statements (`Maturity >= 18/25`).

## Starter Prompt

```text
Use dialectica-research-critic in reviewer-2 mode. Stress-test my research idea one gate at a time and do not let me skip a blocker: [describe hypothesis, target metric, and dataset].
```

## CLI Helper (`scripts/critique_session.py`)

```sh
python skills/dialectica-research-critic/scripts/critique_session.py init \
  --session .tmp/session.json \
  --title "Working Idea Title" \
  --intuition "Initial intuition" \
  --mode reviewer-2

python skills/dialectica-research-critic/scripts/critique_session.py log-turn \
  --session .tmp/session.json \
  --gate 1 \
  --claim "Model fails under domain shift because ..." \
  --objection "Why doesn't class reweighting fix this?" \
  --status BLOCKED

python skills/dialectica-research-critic/scripts/critique_session.py score \
  --session .tmp/session.json \
  --problem 4 --mechanism 3 --falsifiability 4 --prior-art 3 --calibration 4

python skills/dialectica-research-critic/scripts/critique_session.py export \
  --session .tmp/session.json \
  --out .tmp/research_brief.md
```
