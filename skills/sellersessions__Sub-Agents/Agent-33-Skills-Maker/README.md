# Agent-33: Skills Maker

**Single agent, three modes of operation** - creates Claude Desktop skills from descriptions, SOPs, or existing agents.

## What It Does

Converts any input into a ready-to-deploy Claude Desktop skill package:
- **Mode 1 (Create):** Generate skill from scratch based on description
- **Mode 2 (SOP):** Convert Standard Operating Procedures into skills
- **Mode 3 (Migrate):** Transform existing agents into Claude Desktop skills

## Output Format

All modes produce the same output:
```
output/skill-name/
├── SKILL.md           # Complete skill definition with frontmatter
├── README.md          # Installation and usage instructions
├── examples/          # Optional example files
└── skill-name.zip     # Ready for Claude Desktop import
```

## Installation

```bash
cd "/Users/dannymcmillan/My Drive/Claude-Code-Projects/Sub-Agents/Agent-33-Skills-Maker"
chmod +x run_agent_33.py
```

## Usage

### Mode 1: Create from Scratch

```bash
./run_agent_33.py create \
  --name "skill-name" \
  --description "What the skill does" \
  --mcps "notion,gmail,playwright"
```

**Interactive mode:**
```bash
./run_agent_33.py create --interactive
```

### Mode 2: Convert SOP to Skill

```bash
./run_agent_33.py sop \
  --input "path/to/sop.md" \
  --name "skill-name"
```

### Mode 3: Migrate Existing Agent

```bash
./run_agent_33.py migrate \
  --agent 1 \
  --name "master-log-skill"

# Or migrate from simple agent definition
./run_agent_33.py migrate \
  --agent-file ".claude/agents/code-reviewer.md" \
  --name "code-review-skill"
```

### Batch Operations

```bash
# Migrate all Sub-Agents
./run_agent_33.py batch-migrate --type sub-agents

# Migrate all simple agents
./run_agent_33.py batch-migrate --type simple-agents
```

## Examples

### Example 1: Create Supabase Skill
```bash
./run_agent_33.py create \
  --name "supabase-query-helper" \
  --description "Help users query Supabase databases with proper syntax and best practices" \
  --mcps "supabase" \
  --examples "Show table schema, Generate SQL queries, Explain RLS policies"
```

### Example 2: Convert Content Workflow SOP
```bash
./run_agent_33.py sop \
  --input "SOPs/weekly-content-workflow.md" \
  --name "weekly-content-automation"
```

### Example 3: Migrate Agent-1 (Master Log)
```bash
./run_agent_33.py migrate \
  --agent 1 \
  --name "master-log-updater"
```

## How to Deploy Skills to Claude Desktop

1. **Locate the generated .zip file:**
   ```
   output/skill-name/skill-name.zip
   ```

2. **Open Claude Desktop Settings:**
   - Click your profile icon
   - Go to "Settings" → "Skills"

3. **Import the skill:**
   - Click "Add Skill"
   - Upload the .zip file
   - Skill will auto-activate based on keywords

## Skill Activation

Skills auto-activate when Claude Desktop detects relevant keywords in your conversation:

**Example:**
- **Skill:** `master-log-updater`
- **Keywords:** "update log", "master log", "session summary"
- **User says:** "Update the master log with today's work"
- **Claude Desktop:** Automatically activates the skill

## Template Reference

Agent-33 uses your 3 working skills as templates:
- `curv-design-system` - Design system guidelines
- `dashboard-auto-generation` - Data visualization patterns
- `formula-botanica-slides` - Presentation generation

All generated skills follow the same proven structure.

## Output Structure

### SKILL.md Format
```markdown
---
name: skill-name
description: Brief description of what the skill does
---

# Skill Title

## Core Principle
[One-sentence purpose]

## When to Activate
[List of triggers and keywords]

## [Skill-Specific Sections]
[Guidelines, templates, examples]

## Success Checklist
- ✅ Criterion 1
- ✅ Criterion 2
```

### README.md Format
```markdown
# Skill Name

Brief description.

## Installation
[Import instructions for Claude Desktop]

## Usage
[Examples of how to use]

## Dependencies
[Required MCPs, if any]
```

## MCP Integration

Agent-33 automatically detects and includes MCP dependencies:

**Supported MCPs:**
- notion / notionApi
- gmail / server-gmail-autoauth-mcp
- playwright
- filesystem
- supabase
- wordpress-mcp
- elementor
- firecrawl-mcp
- fetch
- context7
- sequential-thinking
- applescript-control-mac

## Quality Standards

All generated skills include:
- ✅ Proper frontmatter (name, description)
- ✅ Clear activation triggers
- ✅ MCP integration (if applicable)
- ✅ Success criteria checklist
- ✅ Examples and templates
- ✅ Validation against your 3 working skills

## Troubleshooting

**Issue:** Skill doesn't activate in Claude Desktop
**Fix:** Check activation keywords in SKILL.md are specific enough

**Issue:** .zip file import fails
**Fix:** Ensure SKILL.md has proper frontmatter (name and description)

**Issue:** Skill conflicts with another skill
**Fix:** Review activation keywords - make them more specific

## Version

- **Agent:** Agent-33-Skills-Maker
- **Version:** 1.0.0
- **Created:** 2025-10-20
- **Location:** `/Users/dannymcmillan/My Drive/Claude-Code-Projects/Sub-Agents/Agent-33-Skills-Maker/`

## Next Steps After Generation

1. Review generated SKILL.md for accuracy
2. Test activation keywords in Claude Desktop
3. Refine guidelines if needed
4. Deploy to Claude Desktop via .zip import
5. Test in real conversations
