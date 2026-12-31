# Mode 0: Trending & Frontier Lab Discovery Radar

Read this file only when the user asks for **trending recent papers, heavyweight releases from frontier labs (OpenAI, Google/DeepMind, Anthropic, DeepSeek, Meta, Qwen, NVIDIA, etc.), or high-citation papers in a domain**. Render all user-facing tables, summaries, and prompts in the resolved `target_lang`.

---

## 1. Multi-Source Query Playbook

Run [discover_papers.py](../scripts/discover_papers.py) (zero pip dependencies; automatically scans `<library_root>` to annotate `already_read` / `local_status` across both `*_reading-notes.md` and legacy `*_双语精读笔记.md` notes; complete Step 0 config first if uninitialized):

| User Request Pattern | Primary Command | Required Companion Action |
| :--- | :--- | :--- |
| "Recent heavyweight papers from OpenAI / Google DeepMind / Anthropic?" | `discover_papers.py lab --labs openai,google --days 60 --limit 12` | **Run `search_web`** using the script's `official_blog_queries` to catch major lab technical reports / system cards published on official blogs before arXiv/HF |
| "Top trending AI papers this week / month?" | `discover_papers.py trending --days 14 --limit 12` | Add `--topic "<keyword>"` to narrow scope; add `--verify-affiliations 10` when matching labs on untagged high-upvote HF papers |
| "Most cited papers on `<topic>` over the past year?" | `discover_papers.py citations --query "<topic>" --days 365 --limit 10` | Optionally combine with `trending` to capture breakthroughs < 1 month old |
| Verify lab affiliation & Lead vs. Collab role for arXiv IDs | `discover_papers.py verify-lab <id1> <id2>` | Parses `arxiv.org/html/<id>` author blocks first, falling back to HF Paper API / arXiv abs on 404 |

> **Built-in Lab Registry**: Covers 20+ labs (`openai`, `deepmind`, `google` [auto-includes Google Research + DeepMind], `anthropic`, `meta`, `deepseek`, `qwen`/`alibaba`, `bytedance`, `microsoft`, `nvidia`, `apple`, `tencent`, `xai`, `mistral`, `stanford`, `mit`, `berkeley`, `cmu`, `tsinghua`, `pku`) plus arbitrary custom institution names.

---

## 2. Presentation Format & Metric Transparency

Output a clean, numbered shortlist in `target_lang` so the user can pick papers by number. **Never fabricate hype scores or unverified metrics.**

1. **One-line scope header**: State the time window, queried sources (e.g., HF Daily Papers + OpenAlex + Official Lab Blogs), and transparently note if any source was rate-limited or unavailable.
2. **Shortlist table (6–12 papers, ranked by heavyweight signals; keep already-read papers visible and clearly marked)**:

| # | Paper Title (`source` + brief `target_lang` gloss if different) | Lab (Lead / Collab) | Date | Verified Signals | One-Line Takeaway (`target_lang`) | Library Status |
| :---: | :--- | :--- | :---: | :--- | :--- | :---: |
| 1 | *Paper Title* `[arXiv:xxxx]` | Google DeepMind (Lead) | 2026-11 | HF 171👍 · GH 1.6k⭐ · 12 cit. | Concrete bottleneck solved or assumption overturned | New |

3. **Signal honesty rules**:
   - Display **only real signals actually returned** (`HF <N>👍`, `💬<N>`, `GH <N>⭐`, `OpenAlex <N> cit.`, `Official Research Release`). Omit missing fields—never backfill zeros or invent 0–100 scores.
   - Distinguish **Lead** (first or last/corresponding author at the lab) from **Collab** (co-author only) so minor co-authorships are not misrepresented as flagship lab releases.
   - If `already_read: true`, show the local status (e.g., `✅ Read` / `📖 Reading` localized to `target_lang`) with a clickable `file://` link to `local_note`.

---

## 3. Seamless Handoff to Reading

End with 2 concise lines (in `target_lang`) handing control back to the user:
- Reply **`deep read 2`** (or localized equivalent) -> jump directly into **Mode 2 (4-Layer Companion + HD Figures + Archive)**.
- Reply **`triage 1, 3`** -> jump into **Mode 1 (5-minute side-by-side screening cards, no archiving yet)**.
- Offer easy pivots (e.g., expand window to 6 months, add labs, filter by topic).
