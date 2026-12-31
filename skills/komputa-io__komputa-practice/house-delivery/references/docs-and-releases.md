# Release Notes, Advisories, Distributed Notices & Docs CI Checks

Every tool below is defined by **capability**; named tools are verified examples, not mandatory defaults. Push every documentation check as high in the quality funnel as it holds (generation → CI check → template default → prose).

## 1. Release Notes & Audience-Segmented Changelogs

- **Baseline format (`CHANGELOG.md`):** Follow **Keep a Changelog 1.1.0** — reverse chronological order, `[Unreleased]` header at top, ISO 8601 release dates (`YYYY-MM-DD`), version comparison links, aligned with SemVer 2.0.0, and the six standard headings (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`). Never dump raw `git log` output directly as customer release notes.
- **Hybrid automation + curation:**
  - Automate draft collection so no breaking change or user-visible feature is missed (capabilities: commit-driven release-PR generator such as `release-please`; PR-sidecar change-intent collector such as `Changesets`; or template-driven git renderer such as `git-cliff`).
  - Curate before publishing to strip internal noise (`chore`, `refactor`, internal dependency bumps) and frame changes in user outcomes.
- **Audience segmentation (Commercial Launch):**

| Audience | What They Need | Tone & Channel |
| :--- | :--- | :--- |
| **End Users ("What's New")** | New value without surprise; zero internal jargon | Benefit-led plain language, short visuals, link to help docs (in-app drawer, web feed, app-store notes) |
| **Tenant / IT Admins** | Rollout schedules, release tracks/rings, feature-flag default states (ON vs OFF), sandbox windows, SSO/RBAC/UI impact, explicit *"Admin action required"* flags | Concise operational notes (admin portal, RSS/webhook feed) |
| **Developers / Integrators** | Exact SemVer/date versions, wire/schema breaking changes, RFC 9745 `Deprecation` / RFC 8594 `Sunset` dates, migration guides | `CHANGELOG.md`, forge releases, developer portal changelog + RSS |
| **Security & Compliance** | CVE/GHSA IDs, CVSS severity, affected vs. patched ranges, mitigations, machine-readable advisory + exploitability status | Security advisory portal + **GHSA/CVE** + **OASIS CSAF 2.0 (ISO/IEC 20153)** / **VEX** (CSAF VEX, CycloneDX VEX, or OpenVEX) |

## 2. Distributed Artefact Notices & SBOMs

Whenever a pipeline ships an artefact that another party installs or runs (mobile APK/IPA, desktop installer/archive, CLI binary, OCI image, SDK package):

- Generate a machine-readable **SBOM** in **SPDX** (ISO/IEC 5962 / SPDX 3.0.1) or **CycloneDX** (ECMA-424 / v1.6) from locked dependency graphs.
- Generate and bundle third-party open-source license texts, copyright notices, and upstream Apache-2.0 §4(d) `NOTICE` attributions into a distributed `NOTICE` file or an in-app *Third-Party Licenses* resource.
- For commercial digital products placed on the EU market (EU CRA Reg. (EU) 2024/2847), verify Annex II user security instructions (including declared support end date) and CVD policy links ship alongside releases.

## 3. Docs CI Quality Funnel (Capability Map)

Split fast deterministic PR gates from slow or third-party-dependent scheduled sweeps:

| CI Capability | Cadence | What It Catches | Verified Examples (No Default) |
| :--- | :--- | :--- | :--- |
| **Structural Markdown linting** | Every PR | Broken heading hierarchy, missing code-fence language tags, malformed tables/lists | `markdownlint-cli2`, `rumdl` |
| **Syntax-aware prose & glossary linting** | Every PR (docs/guides) | Terminology drift (against `CONTEXT.md`/TBX), banned idioms, passive voice, house style rules (ignoring code blocks) | `Vale`, `textlint` |
| **Internal link & anchor checking** | Every PR (blocking) | Broken relative paths, dead `#anchor` fragments, missing images | `lychee --offline`, `Linkinator`, site smoke script |
| **External URL link checking** | Scheduled (nightly/weekly) | Dead third-party URLs without flaking PRs on transient 429/5xx responses | `lychee`, `Linkinator`, `markdown-link-check` |
| **OpenAPI / AsyncAPI contract linting & breaking-change diff** | Every API PR | Missing summaries/examples, invalid schemas, accidental breaking wire changes | `Spectral`, `Redocly CLI`, `Vacuum` |
| **Executable doctests & snippet testing** | Every PR | Code samples that fail to compile, outdated imports/flags, drifted outputs | `pytest --doctest-modules`, `cargo test --doc`, `go test`, `Doc Detective` |
| **Diagram-as-code & deterministic screenshot generation** | PR / release | Diagram syntax breaks; stale UI screenshots (pinned Linux container, frozen clock, disabled animations, seeded data) | Mermaid / D2 / PlantUML; Playwright `toHaveScreenshot()`, `shot-scraper` |
| **Automated WCAG 2.2 accessibility scan** | Every docs-site PR | Missing `alt`, invalid ARIA, programmatic contrast failures, missing `<html lang>` (note: automated gates catch ~30–40% of barrier types; manual audits still required pre-launch) | `axe-core`, `Pa11y CI`, `Lighthouse CI` |
| **Agent-readability & SEO smoke checks** | Every docs-site PR | Client-only SPA empty shells (`curl` non-JS HTML test), broken `Accept: text/markdown` (`Vary: Accept`) / `.md` endpoints, missing `/llms.txt` (dev docs), missing `noindex, follow` on EOL versions | Lightweight Node/shell smoke test against built site |
| **Security contact freshness** | Scheduled / PR | Expired `Expires:` field in `/.well-known/security.txt` (RFC 9116) | Simple date assertion in CI smoke script |
