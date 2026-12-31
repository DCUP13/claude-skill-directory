"""
Core skill generation logic
Converts any input data into a complete Claude Desktop skill
"""

import os
from pathlib import Path
from datetime import datetime


class SkillGenerator:
    """Generates Claude Desktop skills from input data"""

    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.output_dir = self.base_dir / 'output'
        self.templates_dir = self.base_dir / 'templates'
        self.output_dir.mkdir(exist_ok=True)

    def generate(self, skill_data):
        """
        Generate a complete skill from input data

        Args:
            skill_data (dict): Skill configuration
                - name: skill name (kebab-case)
                - description: brief description
                - mcps: list of required MCPs
                - examples: list of example use cases
                - mode: 'create', 'sop', or 'migrate'
                - [other mode-specific fields]

        Returns:
            Path: Path to generated skill directory
        """
        name = skill_data['name']
        skill_dir = self.output_dir / name
        skill_dir.mkdir(exist_ok=True)

        print(f"  📝 Generating SKILL.md...")
        self._generate_skill_md(skill_dir, skill_data)

        print(f"  📄 Generating README.md...")
        self._generate_readme(skill_dir, skill_data)

        # Add examples if provided
        if skill_data.get('examples'):
            print(f"  📋 Generating examples...")
            self._generate_examples(skill_dir, skill_data)

        return skill_dir

    def _generate_skill_md(self, skill_dir, skill_data):
        """Generate SKILL.md with frontmatter and content"""
        name = skill_data['name']
        description = skill_data['description']
        mcps = skill_data.get('mcps', [])
        examples = skill_data.get('examples', [])
        mode = skill_data.get('mode', 'create')

        # Build frontmatter
        frontmatter = f"""---
name: {name}
description: {description}
---
"""

        # Build skill content based on mode
        if mode == 'create':
            content = self._build_create_content(skill_data)
        elif mode == 'sop':
            content = self._build_sop_content(skill_data)
        elif mode == 'migrate':
            content = self._build_migrate_content(skill_data)
        else:
            content = self._build_default_content(skill_data)

        # Write SKILL.md
        skill_md = skill_dir / 'SKILL.md'
        with open(skill_md, 'w') as f:
            f.write(frontmatter)
            f.write('\n')
            f.write(content)

    def _build_create_content(self, skill_data):
        """Build SKILL.md content for create mode"""
        name = skill_data['name']
        description = skill_data['description']
        mcps = skill_data.get('mcps', [])
        examples = skill_data.get('examples', [])

        # Convert kebab-case to Title Case
        title = name.replace('-', ' ').title()

        content = f"""# {title}

## Core Principle
{description}

## When to Activate

Activate this skill when user:
"""
        # Generate activation triggers from examples
        if examples:
            for example in examples:
                content += f"- {example}\n"
        else:
            content += f"- Mentions \"{name.replace('-', ' ')}\"\n"
            content += f"- Requests help with this workflow\n"

        content += "\n**Do NOT ask clarifying questions** - execute based on the request.\n"

        # Add MCP integration section if MCPs specified
        if mcps:
            content += "\n## MCP Integration\n\n"
            content += "This skill uses the following MCPs:\n\n"
            for mcp in mcps:
                content += f"- **{mcp}**: {self._get_mcp_description(mcp)}\n"

        # Add guidelines section
        content += """
## Guidelines

### Step 1: Understand the Request
- Parse the user's intent
- Identify required data or context
- Determine the best approach

### Step 2: Execute the Workflow
- Use appropriate MCPs if needed
- Follow best practices
- Maintain quality standards

### Step 3: Deliver Results
- Present output clearly
- Include relevant details
- Offer next steps if applicable

## Success Checklist

When this skill executes successfully, the output should have:
- ✅ Addressed the user's request completely
- ✅ Used MCPs efficiently (if applicable)
- ✅ Provided clear, actionable results
- ✅ Maintained quality standards
"""

        # Add examples section
        if examples:
            content += "\n## Example Use Cases\n\n"
            for i, example in enumerate(examples, 1):
                content += f"{i}. {example}\n"

        return content

    def _build_sop_content(self, skill_data):
        """Build SKILL.md content for SOP mode"""
        name = skill_data['name']
        description = skill_data['description']
        steps = skill_data.get('steps', [])
        mcps = skill_data.get('mcps', [])

        title = name.replace('-', ' ').title()

        content = f"""# {title}

## Core Principle
{description}

## When to Activate

Activate this skill when user requests this workflow or mentions related keywords.

**Do NOT ask questions** - execute the SOP steps automatically.

## Standard Operating Procedure

"""
        # Add steps from SOP
        if steps:
            for i, step in enumerate(steps, 1):
                content += f"### Step {i}: {step.get('title', f'Step {i}')}\n\n"
                content += f"{step.get('description', '')}\n\n"

                if step.get('actions'):
                    content += "**Actions:**\n"
                    for action in step['actions']:
                        content += f"- {action}\n"
                    content += "\n"

        # Add MCP integration if detected
        if mcps:
            content += "\n## MCP Integration\n\n"
            for mcp in mcps:
                content += f"- **{mcp}**: {self._get_mcp_description(mcp)}\n"

        content += """
## Success Checklist

- ✅ All SOP steps completed
- ✅ Quality standards met
- ✅ Output matches expected format
- ✅ No steps skipped or modified
"""

        return content

    def _build_migrate_content(self, skill_data):
        """Build SKILL.md content for migrate mode"""
        name = skill_data['name']
        description = skill_data['description']
        agent_content = skill_data.get('agent_content', '')
        mcps = skill_data.get('mcps', [])

        title = name.replace('-', ' ').title()

        # Use agent content if provided, otherwise generate default
        if agent_content:
            content = f"""# {title}

## Core Principle
{description}

{agent_content}
"""
        else:
            content = self._build_create_content(skill_data)

        return content

    def _build_default_content(self, skill_data):
        """Build default SKILL.md content"""
        return self._build_create_content(skill_data)

    def _generate_readme(self, skill_dir, skill_data):
        """Generate README.md"""
        name = skill_data['name']
        description = skill_data['description']
        mcps = skill_data.get('mcps', [])

        title = name.replace('-', ' ').title()

        readme_content = f"""# {title}

{description}

## Installation

1. Download `{name}.zip`
2. Open Claude Desktop
3. Go to Settings → Skills
4. Click "Add Skill"
5. Upload the .zip file

## Usage

This skill activates automatically when you:
- Mention keywords related to this workflow
- Request help with this specific task

Simply describe what you need, and the skill will activate.

## Dependencies
"""

        if mcps:
            readme_content += "\nThis skill requires the following MCPs:\n\n"
            for mcp in mcps:
                readme_content += f"- {mcp}\n"
        else:
            readme_content += "\nNo MCP dependencies.\n"

        readme_content += f"""
## Generated By

Agent-33: Skills Maker
- **Date:** {datetime.now().strftime('%Y-%m-%d')}
- **Mode:** {skill_data.get('mode', 'create')}

## Support

For issues or questions, refer to the main Agent-33 documentation.
"""

        readme_file = skill_dir / 'README.md'
        with open(readme_file, 'w') as f:
            f.write(readme_content)

    def _generate_examples(self, skill_dir, skill_data):
        """Generate example files if applicable"""
        examples_dir = skill_dir / 'examples'
        examples_dir.mkdir(exist_ok=True)

        # Create a simple example file
        example_file = examples_dir / 'usage-example.md'
        with open(example_file, 'w') as f:
            f.write(f"# Usage Examples\n\n")
            f.write(f"## Example 1\n\n")
            f.write(f"User: [Example request]\n\n")
            f.write(f"Claude: [Skill activates and responds]\n\n")

    def _get_mcp_description(self, mcp_name):
        """Get description for known MCPs"""
        mcp_descriptions = {
            'notion': 'Notion workspace integration',
            'notionApi': 'Notion API for pages and databases',
            'gmail': 'Gmail email management',
            'server-gmail-autoauth-mcp': 'Gmail with auto-authentication',
            'playwright': 'Browser automation and testing',
            'filesystem': 'File system operations',
            'supabase': 'Supabase database queries',
            'wordpress-mcp': 'WordPress content management',
            'elementor': 'Elementor page builder',
            'firecrawl-mcp': 'Advanced web scraping',
            'fetch': 'Web content fetching',
            'context7': 'Library documentation lookup',
            'sequential-thinking': 'Step-by-step problem solving',
            'applescript-control-mac': 'Mac application control'
        }
        return mcp_descriptions.get(mcp_name, 'MCP integration')
