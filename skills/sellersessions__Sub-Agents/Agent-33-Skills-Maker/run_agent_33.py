#!/usr/bin/env python3
"""
Agent-33: Skills Maker
Single agent with three modes: create, sop, migrate
Generates Claude Desktop skills from any input source.
"""

import sys
import argparse
import os
from pathlib import Path

# Add core modules to path
sys.path.insert(0, str(Path(__file__).parent / 'core'))
sys.path.insert(0, str(Path(__file__).parent / 'parsers'))

from skill_generator import SkillGenerator
from package_builder import PackageBuilder
from sop_parser import SOPParser
from agent_parser import AgentParser


def create_mode(args):
    """Mode 1: Create skill from scratch"""
    print(f"🔨 Creating skill: {args.name}")

    if args.interactive:
        print("\n=== Interactive Skill Creation ===\n")
        name = input("Skill name (kebab-case): ").strip()
        description = input("Brief description: ").strip()
        mcps = input("Required MCPs (comma-separated, or none): ").strip()
        examples = input("Example use cases (comma-separated): ").strip()
    else:
        name = args.name
        description = args.description
        mcps = args.mcps
        examples = args.examples

    # Parse MCPs
    mcp_list = [m.strip() for m in mcps.split(',')] if mcps else []
    example_list = [e.strip() for e in examples.split(',')] if examples else []

    # Generate skill
    generator = SkillGenerator()
    skill_data = {
        'name': name,
        'description': description,
        'mcps': mcp_list,
        'examples': example_list,
        'mode': 'create'
    }

    output_dir = generator.generate(skill_data)

    # Package as .zip
    builder = PackageBuilder()
    zip_path = builder.create_package(output_dir)

    print(f"\n✅ Skill created: {output_dir}")
    print(f"📦 Package ready: {zip_path}")
    print(f"\n💡 Import to Claude Desktop: Settings → Skills → Add Skill")


def sop_mode(args):
    """Mode 2: Convert SOP to skill"""
    print(f"📄 Converting SOP: {args.input}")

    if not os.path.exists(args.input):
        print(f"❌ Error: SOP file not found: {args.input}")
        sys.exit(1)

    # Parse SOP
    parser = SOPParser()
    sop_data = parser.parse(args.input)

    # Add name from args
    sop_data['name'] = args.name
    sop_data['mode'] = 'sop'

    # Generate skill
    generator = SkillGenerator()
    output_dir = generator.generate(sop_data)

    # Package as .zip
    builder = PackageBuilder()
    zip_path = builder.create_package(output_dir)

    print(f"\n✅ SOP converted to skill: {output_dir}")
    print(f"📦 Package ready: {zip_path}")
    print(f"\n💡 Import to Claude Desktop: Settings → Skills → Add Skill")


def migrate_mode(args):
    """Mode 3: Migrate existing agent to skill"""

    if args.agent:
        # Migrate from Sub-Agent (numbered)
        agent_path = Path(__file__).parent.parent / f"Agent-{args.agent}-*"
        matches = list(Path(__file__).parent.parent.glob(f"Agent-{args.agent}-*"))

        if not matches:
            print(f"❌ Error: Agent-{args.agent} not found in Sub-Agents/")
            sys.exit(1)

        agent_dir = matches[0]
        print(f"🔄 Migrating Agent-{args.agent}: {agent_dir.name}")

    elif args.agent_file:
        # Migrate from simple agent file
        agent_path = Path(args.agent_file)
        if not agent_path.exists():
            print(f"❌ Error: Agent file not found: {args.agent_file}")
            sys.exit(1)

        agent_dir = agent_path
        print(f"🔄 Migrating agent: {agent_path.name}")

    else:
        print("❌ Error: Must specify --agent NUMBER or --agent-file PATH")
        sys.exit(1)

    # Parse agent
    parser = AgentParser()
    agent_data = parser.parse(str(agent_dir))

    # Add name from args
    agent_data['name'] = args.name
    agent_data['mode'] = 'migrate'

    # Generate skill
    generator = SkillGenerator()
    output_dir = generator.generate(agent_data)

    # Package as .zip
    builder = PackageBuilder()
    zip_path = builder.create_package(output_dir)

    print(f"\n✅ Agent migrated to skill: {output_dir}")
    print(f"📦 Package ready: {zip_path}")
    print(f"\n💡 Import to Claude Desktop: Settings → Skills → Add Skill")


def batch_migrate_mode(args):
    """Batch migrate multiple agents"""
    print(f"🔄 Batch migrating: {args.type}")

    parser = AgentParser()
    generator = SkillGenerator()
    builder = PackageBuilder()

    if args.type == 'sub-agents':
        # Migrate all Sub-Agents
        sub_agents_dir = Path(__file__).parent.parent
        agent_dirs = [d for d in sub_agents_dir.iterdir()
                     if d.is_dir() and d.name.startswith('Agent-')]

        for agent_dir in agent_dirs:
            print(f"\n📦 Processing: {agent_dir.name}")
            agent_data = parser.parse(str(agent_dir))
            agent_data['mode'] = 'migrate'

            output_dir = generator.generate(agent_data)
            zip_path = builder.create_package(output_dir)
            print(f"  ✅ {zip_path}")

    elif args.type == 'simple-agents':
        # Migrate all simple agents (.claude/agents/*.md)
        simple_agents_dir = Path(__file__).parent.parent.parent / '.claude' / 'agents'
        agent_files = list(simple_agents_dir.glob('*.md'))

        for agent_file in agent_files:
            print(f"\n📦 Processing: {agent_file.name}")
            agent_data = parser.parse(str(agent_file))
            agent_data['mode'] = 'migrate'

            output_dir = generator.generate(agent_data)
            zip_path = builder.create_package(output_dir)
            print(f"  ✅ {zip_path}")

    print(f"\n✅ Batch migration complete!")
    print(f"📁 All skills in: output/")


def main():
    parser = argparse.ArgumentParser(
        description='Agent-33: Skills Maker - Create Claude Desktop skills',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create from scratch
  %(prog)s create --name "email-automation" --description "Automate emails" --mcps "gmail"

  # Convert SOP
  %(prog)s sop --input "sop.md" --name "workflow-skill"

  # Migrate agent
  %(prog)s migrate --agent 1 --name "master-log-skill"

  # Batch migrate
  %(prog)s batch-migrate --type sub-agents
        """
    )

    subparsers = parser.add_subparsers(dest='mode', help='Operation mode')

    # Mode 1: Create
    create_parser = subparsers.add_parser('create', help='Create skill from scratch')
    create_parser.add_argument('--name', help='Skill name (kebab-case)')
    create_parser.add_argument('--description', help='Brief description')
    create_parser.add_argument('--mcps', help='Required MCPs (comma-separated)', default='')
    create_parser.add_argument('--examples', help='Example use cases (comma-separated)', default='')
    create_parser.add_argument('--interactive', action='store_true', help='Interactive mode')

    # Mode 2: SOP
    sop_parser = subparsers.add_parser('sop', help='Convert SOP to skill')
    sop_parser.add_argument('--input', required=True, help='Path to SOP file')
    sop_parser.add_argument('--name', required=True, help='Skill name (kebab-case)')

    # Mode 3: Migrate
    migrate_parser = subparsers.add_parser('migrate', help='Migrate agent to skill')
    migrate_parser.add_argument('--agent', type=int, help='Agent number (e.g., 1 for Agent-1)')
    migrate_parser.add_argument('--agent-file', help='Path to agent file (for simple agents)')
    migrate_parser.add_argument('--name', required=True, help='Skill name (kebab-case)')

    # Batch migrate
    batch_parser = subparsers.add_parser('batch-migrate', help='Batch migrate agents')
    batch_parser.add_argument('--type', required=True,
                             choices=['sub-agents', 'simple-agents'],
                             help='Type of agents to migrate')

    args = parser.parse_args()

    if not args.mode:
        parser.print_help()
        sys.exit(1)

    # Route to appropriate mode
    if args.mode == 'create':
        create_mode(args)
    elif args.mode == 'sop':
        sop_mode(args)
    elif args.mode == 'migrate':
        migrate_mode(args)
    elif args.mode == 'batch-migrate':
        batch_migrate_mode(args)


if __name__ == '__main__':
    main()
