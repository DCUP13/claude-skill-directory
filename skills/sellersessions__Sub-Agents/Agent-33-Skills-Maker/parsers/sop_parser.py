"""
SOP Parser - extracts structure and content from SOP documents
"""

import re
from pathlib import Path


class SOPParser:
    """Parse Standard Operating Procedure documents"""

    def parse(self, sop_path):
        """
        Parse SOP file and extract structured data

        Args:
            sop_path (str): Path to SOP file

        Returns:
            dict: Structured SOP data
                - description: Brief description
                - steps: List of step dictionaries
                - mcps: Detected MCP dependencies
        """
        sop_path = Path(sop_path)

        with open(sop_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract title (first # heading)
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1) if title_match else sop_path.stem

        # Extract description (first paragraph after title)
        description = self._extract_description(content)

        # Extract steps (numbered lists or headings)
        steps = self._extract_steps(content)

        # Detect MCP dependencies
        mcps = self._detect_mcps(content)

        return {
            'title': title,
            'description': description,
            'steps': steps,
            'mcps': mcps,
            'original_content': content
        }

    def _extract_description(self, content):
        """Extract description from SOP content"""
        # Remove title
        lines = content.split('\n')
        description_lines = []

        in_description = False
        for line in lines:
            stripped = line.strip()

            # Skip title
            if stripped.startswith('# '):
                in_description = True
                continue

            # Stop at first heading or list
            if in_description and (stripped.startswith('#') or
                                  stripped.startswith('-') or
                                  stripped.startswith('1.')):
                break

            # Collect description lines
            if in_description and stripped:
                description_lines.append(stripped)

        description = ' '.join(description_lines)
        return description if description else "Automated workflow from SOP"

    def _extract_steps(self, content):
        """Extract steps from SOP content"""
        steps = []

        # Try numbered list format (1., 2., 3., etc.)
        numbered_pattern = r'^\s*(\d+)\.\s+(.+?)(?=^\s*\d+\.|$)'
        numbered_matches = re.finditer(numbered_pattern, content,
                                       re.MULTILINE | re.DOTALL)

        for match in numbered_matches:
            step_num = match.group(1)
            step_content = match.group(2).strip()

            # Extract title (first line)
            lines = step_content.split('\n')
            title = lines[0].strip()

            # Extract actions (bullet points)
            actions = []
            for line in lines[1:]:
                stripped = line.strip()
                if stripped.startswith('-') or stripped.startswith('*'):
                    action = stripped.lstrip('-*').strip()
                    if action:
                        actions.append(action)

            steps.append({
                'number': step_num,
                'title': title,
                'description': step_content,
                'actions': actions
            })

        # If no numbered steps found, try headings
        if not steps:
            steps = self._extract_steps_from_headings(content)

        return steps

    def _extract_steps_from_headings(self, content):
        """Extract steps from headings (## Step 1, ## Step 2, etc.)"""
        steps = []

        # Match headings that indicate steps
        heading_pattern = r'^##\s+(?:Step\s+)?(\d+)?:?\s*(.+?)(?=^##|\Z)'
        heading_matches = re.finditer(heading_pattern, content,
                                      re.MULTILINE | re.DOTALL)

        for i, match in enumerate(heading_matches, 1):
            step_num = match.group(1) if match.group(1) else str(i)
            title = match.group(2).strip().split('\n')[0]
            description = match.group(2).strip()

            # Extract actions
            actions = []
            for line in description.split('\n')[1:]:
                stripped = line.strip()
                if stripped.startswith('-') or stripped.startswith('*'):
                    action = stripped.lstrip('-*').strip()
                    if action:
                        actions.append(action)

            steps.append({
                'number': step_num,
                'title': title,
                'description': description,
                'actions': actions
            })

        return steps

    def _detect_mcps(self, content):
        """Detect MCP dependencies from content"""
        mcps = set()

        # MCP keyword mappings
        mcp_keywords = {
            'notion': ['notion', 'database', 'page', 'workspace'],
            'gmail': ['email', 'gmail', 'inbox', 'send email'],
            'playwright': ['browser', 'screenshot', 'navigate', 'click'],
            'filesystem': ['file', 'folder', 'directory', 'read file', 'write file'],
            'supabase': ['supabase', 'database', 'query', 'postgres'],
            'wordpress-mcp': ['wordpress', 'post', 'blog', 'cms'],
            'fetch': ['download', 'fetch', 'web page', 'scrape'],
            'firecrawl-mcp': ['crawl', 'scrape', 'extract'],
        }

        content_lower = content.lower()

        for mcp, keywords in mcp_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    mcps.add(mcp)
                    break

        return list(mcps)
