# Provenance and modifications

## NVIDIA SkillSpector

- Upstream: https://github.com/NVIDIA/SkillSpector
- Pinned commit: d162d9b343e559be13df8ebba093df3bc9d58c90
- Package: 2.11.2
- Skill: `skills/skill-inspector/SKILL.md`
- NVIDIA-derived material: Apache-2.0, see bundled `LICENSE`.
- Original skill preserved in `nvidia-upstream.md` for comparison/attribution only,
  not additional execution instructions.

Modified: custom rules, isolated two-scanner runner, credential-stripped child
environment, Python-level network blocking, sanitized reports, conservative
completeness handling, and Russian output policy.
Not NVIDIA-endorsed or a security certification.

## Local Security Scanner Integration

Integrates with the workspace's `leak-scan` skill (`scripts/skill_injection_scan.py`)
for local static security scanning alongside the NVIDIA SkillSpector static rules.

## Runtime maintenance

Use an isolated Python 3.11+ venv for SkillSpector (`SKILLSPECTOR_VENV` or
`~/.gemini/tools/skillspector`).
Upstream code is commit-pinned; installed versions are recorded in
`runtime-lock.txt`. Review updates and rerun regression tests; do not
auto-update during an ordinary audit.

## Unified discovery and routing adaptation

Discovery concepts are adapted from Vercel Labs `find-skills`:
https://github.com/vercel-labs/skills/tree/main/skills/find-skills

Routing is adapted from Matt Pocock `ask-matt` (MIT, see `LICENSE-MATT`):
https://github.com/mattpocock/skills/tree/c55ee46073ed923f86ce59a5eb3b6d895095d1b7/skills/engineering/ask-matt

Changes: replace static maps with local skill inventory plus marketplace
discovery; verify actual candidate entrypoints; retain situation/flow branches
and recommend-only boundary. Remove fixed context thresholds and implicit
assumptions about installed skills.

`scripts/audit_skill.py` supports `--nvidia-timeout` (default 900 s), converts
scanner timeouts into `{"status": "incomplete", "reason": "timeout"}` instead of
aborting the report, and refuses to write reports inside active skill/plugin
roots (`~/.gemini/config/skills`, `~/.claude/skills`, `~/.codex/skills`,
`~/.agents`).
