# Mode 1 / Mode 3 / Mode 4 Operating Contracts

Read only the section matching the active mode. Write all explanations, cards, annotations, and follow-up prompts in the resolved **`target_lang`** while keeping original excerpts/terms in **`source_lang`**.

---

## Mode 1: 5-Minute Triage

**When to use**: The user drops multiple papers to filter, or asks "is this worth reading / give me a 5-minute overview."
**Archiving**: **Chat-only by default**—do not create archive folders or touch `README.md` unless the user asks to proceed to Mode 2.
**Length cap**: Keep each paper within **1–1.5 screens** (for multi-paper triage, lead with a compact comparison table before per-paper cards).

### Output Structure (5 Blocks)
1. **One-Sentence Positioning & Core Bottleneck**: What problem is blocked and what is the paper's core contribution?
2. **Author's First-Principles Intuition (≤ 3 sentences)**: Explain the mental engine behind the approach—do not regurgitate the abstract.
3. **Key Jargon Minefield (≤ 5 terms)**: Top 3–5 source terms + target-language rendering (or plain-language meaning if same-language) + 1-line mental model.
4. **Most Fragile Assumption (1–2 bullets)**: What unstated condition does the claim hinge on, and where could it break?
5. **Read Verdict**: Clear recommendation—`Skip` / `Read Section X only (why)` / `Promote to Mode 2 Deep Read & Archive`—tied to practical engineering or applied-AI value.

---

## Mode 3: Paragraph-by-Paragraph Language & Reading Coach

**When to use**: The user wants to read the original paper closely (e.g., "coach me through Section 2", "help me unpack this paragraph").
**Strict Pacing**: **Output strictly 1–2 source paragraphs per turn.** Never dump an entire section and overwhelm the reader.

### Per-Turn Output Structure
1. **Source Paragraph (Skeleton Bolded)**: Reproduce the original paragraph with each sentence's core **subject–verb–object / main claim spine bolded** so the eye locks onto structure immediately.
2. **Syntax Decomposition (Hardest 1–2 Sentences)**: Break down the densest 1–2 sentences into `[Main Clause / Core Claim]` + `(Subordinate Clauses / Qualifiers / Formal Conditions)` and clarify pronoun/antecedent references:
   - Example: `[Organizations] (of complementary humans) [can nonetheless outperform AI] (even when AI beats the average human).`
3. **Target-Language Rendering & Domain Notes**:
   - **Cross-language (`source_lang != target_lang`)**: Idiomatic translation in `target_lang` + domain annotations explaining jargon, nuance, and logical pivots (`nonetheless`, `endogenously`, `at first order`).
   - **Same-language (`source_lang == target_lang`)**: Concrete plain-language restatement in `target_lang` (no synonym-swapping!) + jargon decoding and unstated assumptions.
4. **Reusable Academic Phrase / Pattern Cards (2–3 items)**: High-frequency academic expressions worth recognizing across papers, each with a concise example.
5. **Light Pause**: Close with one short prompt in `target_lang` inviting the user to say "next paragraph" or ask about any term/logic.

---

## Mode 4: Critical Deep-Dive, Cross-Paper Synthesis & Write-Back

**When to use**:
- Step-by-step math derivations, numeric toy-example checks, or deep table audits;
- Web lookup (`search_web`) for follow-up citations, reproductions, or rebuttals;
- Cross-paper synthesis across archived notes in `<library_root>` (resolved via `archive_manager.py config --show`);
- Connecting paper insights to the user's architecture or workflow.

### Post-Reading Incremental Write-Back Protocol
When Mode 4 (or follow-up Q&A after Mode 2) produces high-value takeaways, derivations, or engineering reflections:
1. **Ask or act on explicit instruction**: Briefly ask whether to append the new takeaways to Section 5 of the archived note (execute immediately if the user asks to save them).
2. **Incremental Edit Only**: Use `edit_file` to append to Section 5 (never overwrite the full note with `write_file`). Optionally upgrade YAML `status` from `read` -> `reviewed` (or `已读` -> `精读复盘` on legacy Chinese notes).
3. **Re-Validate & Re-Index**: Run `archive_manager.py validate <note>` and, if `status` changed, `archive_manager.py index --from-note <note>`.
