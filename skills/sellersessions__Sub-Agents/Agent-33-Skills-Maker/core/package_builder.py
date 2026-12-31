"""
Package builder - creates .zip files for Claude Desktop import
"""

import zipfile
from pathlib import Path


class PackageBuilder:
    """Builds .zip packages for Claude Desktop skills"""

    def create_package(self, skill_dir):
        """
        Create a .zip package from skill directory

        Args:
            skill_dir (Path): Path to skill directory

        Returns:
            Path: Path to created .zip file
        """
        skill_dir = Path(skill_dir)
        skill_name = skill_dir.name
        zip_path = skill_dir / f"{skill_name}.zip"

        # Remove existing zip if present
        if zip_path.exists():
            zip_path.unlink()

        print(f"  📦 Packaging skill as .zip...")

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add all files in skill directory
            for file_path in skill_dir.rglob('*'):
                # Skip problematic files
                if (file_path.name.endswith('.zip') or
                    '__pycache__' in str(file_path) or
                    file_path.name.startswith('Icon') or  # macOS Icon files
                    'Icon\r' in file_path.name or  # macOS Icon with carriage return
                    file_path.name.startswith('.DS_Store') or  # macOS metadata
                    file_path.name.startswith('.')):  # All hidden files
                    continue

                if file_path.is_file():
                    # Store with relative path
                    arcname = file_path.relative_to(skill_dir)
                    zipf.write(file_path, arcname)
                    print(f"    ✓ Added: {arcname}")

        file_size = zip_path.stat().st_size / 1024  # KB
        print(f"  📊 Package size: {file_size:.1f} KB")

        return zip_path

    def validate_package(self, zip_path):
        """
        Validate that package contains required files

        Args:
            zip_path (Path): Path to .zip file

        Returns:
            bool: True if valid, False otherwise
        """
        required_files = ['SKILL.md', 'README.md']

        with zipfile.ZipFile(zip_path, 'r') as zipf:
            file_list = zipf.namelist()

            # Check for required files
            for req_file in required_files:
                if not any(req_file in f for f in file_list):
                    print(f"❌ Missing required file: {req_file}")
                    return False

            # Check SKILL.md has frontmatter
            skill_content = zipf.read('SKILL.md').decode('utf-8')
            if not skill_content.startswith('---'):
                print("❌ SKILL.md missing frontmatter")
                return False

            # Check for name and description in frontmatter
            frontmatter_end = skill_content.find('---', 3)
            if frontmatter_end == -1:
                print("❌ SKILL.md frontmatter malformed")
                return False

            frontmatter = skill_content[3:frontmatter_end]
            if 'name:' not in frontmatter or 'description:' not in frontmatter:
                print("❌ SKILL.md missing name or description")
                return False

        print("✅ Package validation passed")
        return True
