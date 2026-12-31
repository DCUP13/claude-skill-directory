#!/usr/bin/env python3
"""Deploy to Azure Container Apps using azd."""

import argparse
import subprocess
import sys


def run(cmd: list[str], check: bool = True) -> int:
    """Run a command and return the exit code."""
    print(f"\n{'=' * 60}")
    print(f"Running: {' '.join(cmd)}")
    print("=" * 60)
    result = subprocess.run(cmd)
    if check and result.returncode != 0:
        print(f"\n❌ Failed: {' '.join(cmd)}")
        sys.exit(result.returncode)
    return result.returncode


def main() -> int:
    """Deploy to Azure."""
    parser = argparse.ArgumentParser(description="Deploy to Azure Container Apps")
    parser.add_argument(
        "--mode",
        choices=["full", "provision", "deploy"],
        default="deploy",
        help="Deployment mode: full (up), provision only, or deploy only (default)",
    )
    parser.add_argument(
        "--skip-checks",
        action="store_true",
        help="Skip quality checks before deploy",
    )
    args = parser.parse_args()

    # Run quality checks unless skipped
    if not args.skip_checks and args.mode in ("full", "deploy"):
        print("\n📋 Running quality checks...")
        run(["uv", "run", "ruff", "format", "--check", "."])
        run(["uv", "run", "ruff", "check", "."])
        run(["uv", "run", "pytest", "-q"])

    # Deploy based on mode
    if args.mode == "full":
        print("\n🚀 Running full deployment (azd up)...")
        run(["azd", "up"])
    elif args.mode == "provision":
        print("\n🏗️ Provisioning infrastructure...")
        run(["azd", "provision"])
    else:
        print("\n📦 Deploying application...")
        run(["azd", "deploy"])

    print("\n" + "=" * 60)
    print("✅ Deployment complete!")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
