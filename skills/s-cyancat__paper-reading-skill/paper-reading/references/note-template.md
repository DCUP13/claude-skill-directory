# Mode 2: Four-Layer Reading Companion Template & Writing Rules

Read this file only when executing **Mode 2 (Deep Reading Companion)**. All file links inside the note must be relative to `<library_root>/<slug>/`. Write every heading, explanation, glossary definition, figure walkthrough, and equation unpacking in the resolved **`target_lang`** (keeping source terms and direct quotes in **`source_lang`**).

---

## 1. YAML Frontmatter Contract

```yaml
---
title: "Original Paper Title"
title_local: "Localized Title (omit when source_lang == target_lang)"
authors:
  - First Author
  - Second Author
affiliation: Google DeepMind
date: 2026-10-31
source_type: paper          # paper | blog
source_lang: en             # Concrete BCP-47 code (never literal "auto")
target_lang: zh-CN          # Concrete BCP-47 code (never literal "auto")
arxiv: "2611.05417"         # MUST be double-quoted string; omit if non-arXiv
url: https://arxiv.org/abs/2611.05417
pdf: ./2026-10_DeepMind_Organizing-Intelligence.pdf   # Omit for blogs without PDF
domain: AI Systems          # Localized or English domain tag
tags:
  - Topic-Tag-1
  - Topic-Tag-2
status: read                # to-read | reading | read | reviewed (legacy Chinese statuses also accepted)
read_date: 2026-11-30
---
```

**YAML Guardrails**:
- Wrap any value containing `: ` (e.g. `"Attention: All You Need"`) in double quotes so Obsidian Properties parse cleanly.
- `title_zh` remains accepted as a legacy alias for `title_local`.
- `pdf` must be relative (`./<slug>.pdf`); never write `/Users/...`, `/home/...`, `/tmp/...`, or `file://`.

---

## 2. Dual-Mode Language Adaptation

Adapt Layers 1, 2, and 3 automatically based on `source_lang` vs. `target_lang`:

- **Cross-Language Mode (`source_lang != target_lang`, e.g., `en -> zh-CN`, `en -> ja`, `zh-CN -> en`)**:
  - Layer 1 Glossary: `Source Term & Symbol | Target-Language Translation | Plain-Language Mental Model & Literal-Translation Trap`
  - Layer 2 Abstract & Layer 3 Key Quotes: `Source Quote (<SOURCE>)` -> `Idiomatic Translation (<TARGET>)` -> `Annotation (jargon, subtext, hidden assumptions)`
- **Same-Language Plain-Language Mode (`source_lang == target_lang`, e.g., `en -> en`, `zh-CN -> zh-CN`)**:
  - **Never paraphrase the source with synonyms and call it a translation.** Instead, decode dense academic prose into crisp engineering language:
  - Layer 1 Glossary: `Academic Term / Symbol | Plain-Language Meaning | Engineering Mental Model & Common Pitfall`
  - Layer 2 Abstract & Layer 3 Key Quotes: `Original Quote` -> `Plain-Language Unpacking (what this actually means in concrete terms)` -> `Hidden Assumptions / Why It Matters`

---

## 3. Four-Layer Note Skeleton (Target 300–500 Lines, Scaled to Paper Depth)

Translate all section headings and prompts below into `target_lang`:

````markdown
# <Original Title> (<Localized Title if cross-language>) — Reading Companion

> **Paper Metadata**
> - **Title**: *<Original Title>*
> - **Authors**: <Authors & key context>
> - **Affiliation & Date**: <Org> | <Date> ([arXiv / Source](<url>))
> - **Positioning**: <One sentence situating the paper's discipline & focus>

> [!TIP]
> **Recommended Reading Path**
> Tailor a 3–4 step route to this specific paper's length, math density, and highest-leverage section (do not reuse boilerplate).

---

## 0. One-Page Overview

### The Core Puzzle / Bottleneck
Explain in 2–4 plain sentences what breaks in practice and why naive approaches fail.

### One-Sentence Answer
> One bold, high-density sentence stating the paper's core mechanism.

### Logical Architecture Diagram
```mermaid
flowchart TD
    A["Core Bottleneck (always quote labels with parentheses)"] --> B["Key Mechanism"]
    B --> C["Primary Result or Trade-off"]
```

---

## 1. Core Terminology & Notation Glossary (Pre-Read Minefield)

Select **10–15** recurring terms or symbols that are easy to misread literally:

| Source Term / Symbol | Meaning / Translation (`target_lang`) | Plain-Language Mental Model & Pitfall |
| :--- | :--- | :--- |
| **Term** ($x$) | Concise rendering | Concrete engineering/domain analogy + what it does NOT mean |

---

## 2. Abstract: Sentence-by-Sentence Guided Reading

Split the abstract into **5–8 logical chunks**. For each chunk:

### Chunk 1: <Short Label>
> **Original:** <Exact source sentence>
>
> **Translation / Plain-Language:** <Idiomatic target-language rendering, or concrete plain-language unpacking if same-language>
>
> **Note:** Decode jargon, dense syntax, unstated premises, and what the claim quietly rules in or out.

---

## 3. Reasoning Reconstruction & Section-by-Section Walkthrough

### 3.0 Author's Reasoning Path (First Principles — No Hindsight!)
Before presenting the final method or theorem, reconstruct **how the authors were forced toward this idea** strictly from prior methods' concrete failure modes and empirical bottlenecks. Never cite later experimental wins as premises.

### 3.1–3.N Discipline-Adaptive Section Breakdown
Choose the lens that fits the paper:
- **AI / ML & Algorithms**:
  1. Walk one concrete end-to-end example (`raw input -> intermediate state/tensors -> output`);
  2. Derive the intuition behind core losses/architectures from scratch (what breaks if each term is removed?);
  3. Reorganize experiments around **Sub-claim -> Experimental Design -> Quantitative Result & Boundary** rather than table numbers.
- **Systems / Infrastructure / Engineering**:
  1. Quantify hardware, memory, network, or scheduling bottlenecks with exact numbers from the paper;
  2. Lay out the architecture trade-off matrix (why design B won over A, and what cost it paid);
  3. Trace the critical data path / state machine plus tail-latency, throughput, and failure-recovery stress tests.
- **Economics / Theory / Formal Models**:
  1. Work through the paper's toy example numerically until every equation balances;
  2. De-symbolize abstract math objects into concrete domain objects (e.g., mapping a measure to a company roster);
  3. Explain positive/negative feedback loops and regime/phase-transition thresholds.

**Three Fidelity Anchors for Section 3**:
1. **Source Quote Anchors**: Include 1–2 highest-density source excerpts per major section with translation/plain-language unpacking and notes.
2. **HD Figure Anchors**: Extract **5–10 load-bearing figures** into `./figures/` as white-backed PNGs (`![Figure N: Title](./figures/fig-xxx.png)`), followed by a panel-by-panel walkthrough (left/right, axes, line styles, inflection points). **Always inspect each `./figures/*.png` via `read_file` before writing its explanation.**
3. **Plain-Language Equations**: Present core equations in standard KaTeX-compatible LaTeX, immediately followed by a plain-language translation of every symbol and limiting case.

---

## 4. Critical Stress Test (Three Cuts)

1. **Most Fragile Assumption**: Which 1–2 implicit premises, if removed, weaken or flip the main conclusion?
2. **Counterexample Construction**: Under what realistic scale, distribution shift, or market constraint will this break?
3. **1-Week Minimum PoC / Verification**: How could an engineer test the single most important claim in one week? (Optionally use `search_web` for notable follow-ups or rebuttals if relevant.)

---

## 5. Engineering Takeaways & Post-Reading Reflections

Extract **3–5 actionable takeaways** for software engineering and applied AI.
- **Anti-Boilerplate Rule**: If `~/.paper-reading/reader-profile.md` exists (or the user described their role in chat) **and** the paper genuinely connects to their context, tailor concrete actions to that profile. For pure low-level kernels, compilers, or unrelated theory, stick to pure technical takeaways—never force generic team/career boilerplate.
- Supports incremental post-reading additions via `edit_file` (annotated when appended from follow-up discussions).
````

---

## 4. Math, Formatting & Voice Rules

- **KaTeX / Obsidian MathJax Hygiene**:
  - Never use `\bm` (use `\boldsymbol{}` or `\mathbf{}`) or `\mbox` (use `\text{}`). Expand paper-specific `.tex` macros (e.g., `\E` -> `\mathbb{E}`).
  - No leading/trailing spaces inside inline `$...$`; escape literal currency as `\$100` (or write currency words).
  - Put blank lines around multi-line `$$...$$` blocks; escape pipes inside Markdown tables as `\|`; leave a blank line before tables.
  - Mermaid: use only standard diagram types (`flowchart`, `graph`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`, `xychart-beta`) and always quote labels containing parentheses or brackets (`id["Label (Detail)"]`).
- **Writing Voice & Epistemic Hygiene**:
  - Write like a candid senior researcher/engineer (direct, quantitative, high signal-to-noise; minimal filler, sparse em-dashes, no repetitive "not X, but Y" cadence).
  - Strictly separate four information tiers: (1) **explicit paper claims**, (2) **established prior consensus**, (3) **companion analogies / reasonable derivations**, and (4) **open speculation / critique**. Never blur tier 3 or 4 into tier 1.
