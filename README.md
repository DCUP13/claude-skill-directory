# Claude Skill Directory

A large, searchable collection of public Claude skills: **70,792 skills from 3,672 GitHub repositories**, ready to copy, plus links to **222,101 more**.

Collected December 30 and 31, 2026 by checking more than 17,000 public GitHub repositories named by skill directories and curated lists, including skills.sh, VoltAgent, ComposioHQ, Chat2AnyLLM, AgentSkillsHub, the Kortix skills index and majiayu000/claude-skill-registry. Exact duplicates were removed.

## Find a skill

- [`catalog/skills.csv`](catalog/skills.csv) lists every skill in this repo with its description, source, license and folder.
- [`catalog/more-skills/`](catalog/more-skills) lists skills that were found but not copied, with their repo, path and the reason, split by the first letter of the repo owner.

[majiayu000/claude-skill-registry](https://github.com/majiayu000/claude-skill-registry) holds over 300,000 more skill files. The ones it marks as free to copy were added here from their original repositories, minus duplicates. Most of the rest have no license that clearly allows copying, so they are not listed here.

From a terminal:

```bash
grep -i "invoice" catalog/skills.csv
grep -ri "invoice" catalog/more-skills/
```

## Install a skill

Copy the one folder you want. Use `~/.claude/skills/` to have it everywhere, or `.claude/skills/` inside one project.

```bash
mkdir -p ~/.claude/skills
cp -r skills/anthropics__skills/frontend-design ~/.claude/skills/
```

Install only what you need. Claude reads the name and description of every installed skill, so thousands at once would crowd out the useful ones.

## Before you use one

These skills were written by third parties and nobody has reviewed them all by hand. A skill can tell Claude to run commands on your computer, so read its `SKILL.md` and scripts first.

An automated scan left out 67 skills with possible leaked keys, reverse shells or similar patterns. Many of those are ordinary security training material, and a scan cannot prove the rest are safe. The `has_scripts` and `mentions_curl_pipe_shell` columns in the catalog show which skills deserve a closer look.

## Well-known sources

| Source | Skills | Folder |
|---|---:|---|
| [anthropics/skills](https://github.com/anthropics/skills) | 18 | [open](skills/anthropics__skills) |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | 60 | [open](skills/anthropics__claude-plugins-official) |
| [openai/skills](https://github.com/openai/skills) | 35 | [open](skills/openai__skills) |
| [obra/superpowers](https://github.com/obra/superpowers) | 15 | [open](skills/obra__superpowers) |
| [mattpocock/skills](https://github.com/mattpocock/skills) | 39 | [open](skills/mattpocock__skills) |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | 4 | [open](skills/vercel-labs__agent-skills) |
| [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | 5 | [open](skills/vercel-labs__agent-browser) |
| [microsoft/azure-skills](https://github.com/microsoft/azure-skills) | 12 | [open](skills/microsoft__azure-skills) |
| [google/skills](https://github.com/google/skills) | 245 | [open](skills/google__skills) |
| [NVIDIA/skills](https://github.com/NVIDIA/skills) | 144 | [open](skills/NVIDIA__skills) |
| [huggingface/skills](https://github.com/huggingface/skills) | 28 | [open](skills/huggingface__skills) |
| [trailofbits/skills](https://github.com/trailofbits/skills) | 97 | [open](skills/trailofbits__skills) |
| [cloudflare/skills](https://github.com/cloudflare/skills) | 25 | [open](skills/cloudflare__skills) |
| [getsentry/skills](https://github.com/getsentry/skills) | 29 | [open](skills/getsentry__skills) |
| [supabase/agent-skills](https://github.com/supabase/agent-skills) | 2 | [open](skills/supabase__agent-skills) |
| [neondatabase/agent-skills](https://github.com/neondatabase/agent-skills) | 7 | [open](skills/neondatabase__agent-skills) |
| [prisma/skills](https://github.com/prisma/skills) | 11 | [open](skills/prisma__skills) |
| [firecrawl/skills](https://github.com/firecrawl/skills) | 277 | [open](skills/firecrawl__skills) |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | 151 | [open](skills/github__awesome-copilot) |
| [aws/agent-toolkit-for-aws](https://github.com/aws/agent-toolkit-for-aws) | 186 | [open](skills/aws__agent-toolkit-for-aws) |
| [forcedotcom/sf-skills](https://github.com/forcedotcom/sf-skills) | 292 | [open](skills/forcedotcom__sf-skills) |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 23 | [open](skills/heygen-com__hyperframes) |
| [garrytan/gstack](https://github.com/garrytan/gstack) | 72 | [open](skills/garrytan__gstack) |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 53 | [open](skills/coreyhaines31__marketingskills) |
| [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) | 173 | [open](skills/K-Dense-AI__claude-scientific-skills) |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | 319 | [open](skills/affaan-m__ECC) |
| [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) | 809 | [open](skills/davila7__claude-code-templates) |
| [mukul975/Anthropic-Cybersecurity-Skills](https://github.com/mukul975/Anthropic-Cybersecurity-Skills) | 816 | [open](skills/mukul975__Anthropic-Cybersecurity-Skills) |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 7 | [open](skills/nextlevelbuilder__ui-ux-pro-max-skill) |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | 405 | [open](skills/alirezarezvani__claude-skills) |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 3 | [open](skills/pbakaus__impeccable) |
| [stripe/ai](https://github.com/stripe/ai) | 11 | [open](skills/stripe__ai) |
| [expo/skills](https://github.com/expo/skills) | 25 | [open](skills/expo__skills) |

All 3,672 sources are in `skills/`, one folder each, named `owner__repo`.

## Licenses

Each skill belongs to its original author and keeps its own license. Every source folder has a `SOURCE.md` with the original link and exact commit, plus the author's license files. Only skills with a license that allows redistribution were copied. Some, such as GPL and CC BY-SA, have conditions if you share changes.

To have your work removed or corrected, open an issue.
