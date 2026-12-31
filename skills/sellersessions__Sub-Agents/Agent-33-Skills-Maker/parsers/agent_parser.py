"""
Agent Parser - extracts structure and content from existing agents
Handles both Sub-Agents (directories) and simple agents (.md files)
"""

import re
from pathlib import Path


class AgentParser:
    """Parse existing agents and convert to skill format"""

    def parse(self, agent_path):
        """
        Parse agent and extract structured data

        Args:
            agent_path (str): Path to agent directory or .md file

        Returns:
            dict: Structured agent data
                - name: Agent name (kebab-case)
                - description: Brief description
                - agent_content: Original agent content
                - mcps: Detected MCP dependencies
        """
        agent_path = Path(agent_path)

        if agent_path.is_dir():
            # Sub-Agent (directory with multiple files)
            return self._parse_sub_agent(agent_path)
        elif agent_path.is_file() and agent_path.suffix == '.md':
            # Simple agent (.md file)
            return self._parse_simple_agent(agent_path)
        else:
            raise ValueError(f"Invalid agent path: {agent_path}")

    def _parse_sub_agent(self, agent_dir):
        """Parse Sub-Agent directory"""
        # Extract agent name from directory name
        # Format: Agent-X-Name-With-Hyphens
        dir_name = agent_dir.name
        name_match = re.search(r'Agent-\d+-(.+)', dir_name)

        if name_match:
            # Convert to kebab-case skill name
            name_parts = name_match.group(1).split('-')
            name = '-'.join(name_parts).lower()
        else:
            name = dir_name.lower()

        # Look for README.md or SKILL.md
        readme_path = agent_dir / 'README.md'
        skill_path = agent_dir / 'SKILL.md'

        if skill_path.exists():
            content = skill_path.read_text(encoding='utf-8')
            description = self._extract_description_from_content(content)
        elif readme_path.exists():
            content = readme_path.read_text(encoding='utf-8')
            description = self._extract_description_from_content(content)
        else:
            content = ""
            description = f"Skill migrated from {dir_name}"

        # Detect MCPs
        mcps = self._detect_mcps(content)

        return {
            'name': name,
            'description': description,
            'agent_content': content,
            'mcps': mcps,
            'source_type': 'sub-agent',
            'source_path': str(agent_dir)
        }

    def _parse_simple_agent(self, agent_file):
        """Parse simple agent .md file"""
        # Extract name from filename
        name = agent_file.stem  # Already in kebab-case

        # Read content
        content = agent_file.read_text(encoding='utf-8')

        # Extract description
        description = self._extract_description_from_content(content)

        # Detect MCPs
        mcps = self._detect_mcps(content)

        return {
            'name': name,
            'description': description,
            'agent_content': content,
            'mcps': mcps,
            'source_type': 'simple-agent',
            'source_path': str(agent_file)
        }

    def _extract_description_from_content(self, content):
        """Extract description from agent content"""
        # Look for first paragraph after title
        lines = content.split('\n')
        description_lines = []

        found_title = False
        for line in lines:
            stripped = line.strip()

            # Skip frontmatter
            if stripped == '---':
                continue

            # Found title
            if stripped.startswith('# '):
                found_title = True
                continue

            # Stop at next heading or code block
            if found_title and (stripped.startswith('#') or
                               stripped.startswith('```')):
                break

            # Collect description
            if found_title and stripped:
                description_lines.append(stripped)

            # Stop after first paragraph
            if found_title and len(description_lines) > 0 and not stripped:
                break

        description = ' '.join(description_lines[:3])  # First 3 lines max
        return description if description else "Agent migrated to skill format"

    def _detect_mcps(self, content):
        """Detect MCP dependencies from agent content"""
        mcps = set()

        # MCP keyword mappings (same as SOP parser)
        mcp_keywords = {
            'notion': ['notion', 'notionapi', 'database', 'page'],
            'gmail': ['email', 'gmail', 'inbox'],
            'playwright': ['browser', 'screenshot', 'navigate'],
            'filesystem': ['file', 'folder', 'directory', 'read', 'write'],
            'supabase': ['supabase', 'database', 'query'],
            'wordpress-mcp': ['wordpress', 'post', 'blog'],
            'fetch': ['download', 'fetch', 'web'],
            'firecrawl-mcp': ['crawl', 'scrape', 'firecrawl'],
            'sequential-thinking': ['sequential', 'thinking', 'step-by-step'],
            'applescript-control-mac': ['applescript', 'mac', 'automation'],
        }

        content_lower = content.lower()

        for mcp, keywords in mcp_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    mcps.add(mcp)
                    break

        return list(mcps)
