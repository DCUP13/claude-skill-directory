# Archiving Details, Tech Blog Extraction & Obsidian Synergy

Read this file only when archiving **technical research blogs** or when the user requests **Obsidian Bases (`.base`), Canvas (`.canvas`), or vault views**. Do not duplicate Obsidian syntax manuals here—delegate on demand to installed [`obsidian-skills`](https://github.com/obsidianmd/obsidian-skills) skills.

---

## 1. Library Layout & Compatibility Conventions

- **Library Root (`<library_root>`)**: Resolved via `--library-root` > `PAPER_LIBRARY_DIR` > `~/.paper-reading/config.json` > default `~/Documents/paper-reading/`.
- **ASCII-Safe Folder Slug**: `<YYYY-MM>_<Org-or-Author>_<Short-ASCII-Title>/`
  - Prefer well-known lab abbreviations (`DeepMind`, `OpenAI`, `Anthropic`, `DeepSeek`, `Meta`, `Stanford`, `Berkeley`, `MIT`, `Qwen`, etc.), else first author's ASCII surname;
  - Use 2–4 hyphen-separated English keywords for `<Short-ASCII-Title>` (for non-English papers, translate to 2–4 concise English words so paths stay portable across macOS APFS, Git, Windows, and Obsidian Sync).
- **Per-Item Contents**:
  - Academic paper: `<slug>.pdf` + `<slug>_reading-notes.md` + `figures/*.png`
  - Tech blog (no PDF): `<slug>_reading-notes.md` + `figures/*.png` (set `source_type: blog` and `url:` in YAML, omit `pdf:`; `archive_manager.py index` automatically renders `[Source](url) · [Reading Notes](./...)` on English index tables or `[原文链接](url) ｜ [双语精读笔记](./...)` on Chinese index tables).
  - **v1 Legacy Compatibility**: Existing `*_双语精读笔记.md` files, `title_zh`, Chinese `status` enums, and Chinese `README.md` tables remain 100% supported across duplicate checks, validation, Mode 0 library scans, and atomic index updates.
- **Portable Links**: Always use standard Markdown relative paths (`./figures/xxx.png`, `./<slug>.pdf`) so notes render identically in Obsidian, VS Code, GitHub, and Typora. Escape wikilink pipes inside Markdown tables as `[[Note\|Alias]]`.

---

## 2. Technical Blog / Long-Form Web Extraction (`defuddle` + Fallback)

For engineering blogs (Anthropic Engineering, OpenAI Blog, Karpathy, Lil'Log, etc.):
1. **Run `fetch_paper.py web <url> --out-dir <scratch>`**:
   - Automatically prefers the `defuddle` CLI (`defuddle parse <url> --md`) when installed;
   - Falls back cleanly to Python stdlib HTML-to-Markdown + image extraction if `defuddle` is absent (optionally mention `npm install -g defuddle` for cleaner web extraction).
2. **Anti-Bot / Paywall Stop**: If `fetch_paper.py web` returns `blocked_by_bot_protection` (exit code 3), stop immediately—never bypass CAPTCHA/Cloudflare. Ask the user to save the page as PDF or paste the text.
3. **Localize Key Figures**: Download essential blog diagrams into `./figures/` (and optionally flatten transparent PNGs/SVGs onto white via `pdf_toolkit.py pdf2png`) so notes stay offline-safe.

---

## 3. On-Demand Handoff to `obsidian-skills`

If the user's environment has [obsidian-skills](https://github.com/obsidianmd/obsidian-skills) installed, read the matching installed skill's `SKILL.md` before generating Obsidian-specific artifacts (if not installed, inform the user or stick to portable Markdown):

| User Goal | Installed Skill to Delegate To | How It Connects to Our YAML Properties |
| :--- | :--- | :--- |
| Build a sortable table / Kanban view (`.base`) | `obsidian-bases` | Queries `domain`, `tags`, `status`, `affiliation`, `date`, `read_date`, `source_type`, `source_lang`, `target_lang` across `<library_root>` |
| Create a multi-paper concept / evolution board (`.canvas`) | `json-canvas` | Connects archived paper notes, core claims, and rebuttals visually |
| Advanced Obsidian callouts / embeds / properties | `obsidian-markdown` | Confirms callout/property syntax details |
| Search or operate on an open vault via CLI | `obsidian-cli` | Only when the user confirms Obsidian desktop CLI is enabled |
