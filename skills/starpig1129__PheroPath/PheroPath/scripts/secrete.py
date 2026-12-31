#!/usr/bin/env python3
"""Script to secrete (write) digital pheromones onto files using extended attributes.

This script attaches a JSON payload to the 'user.pheropath' extended attribute of a file.
It supports standard signals (DANGER, TODO, SAFE, INSIGHT) and tracks metadata like
creation time and initial intensity.
"""

import argparse
import enum
import sys
import time
from typing import Dict, Any, Optional
import os

# Add local directory to path to allow importing storage when run directly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    import storage
except ImportError:
    # Fallback if somehow path setup fails or running from package
    try:
        from . import storage
    except ImportError:
        print("Error: Could not import storage module.", file=sys.stderr)
        sys.exit(1)


class SignalType(enum.Enum):
    """Enumeration of valid pheromone signal types."""
    DANGER = "DANGER"
    TODO = "TODO"
    SAFE = "SAFE"
    INSIGHT = "INSIGHT"


def secrete(path: str, signal: SignalType, message: str, intensity: float = 1.0, ttl: int = 72) -> None:
    """Writes a pheromone signal to the specified file path.

    Args:
        path: The absolute or relative path to the target file.
        signal: The type of signal to leave.
        message: The content message of the signal.
        intensity: Initial signal intensity (default 1.0).
        ttl: Time-to-live in hours (default 72).

    Raises:
        FileNotFoundError: If the target path does not exist.
        OSError: For other OS-level errors during attribute writing.
    """
    if not os.path.exists(path):
        print(f"Error: File '{path}' not found.", file=sys.stderr)
        sys.exit(1)

    payload: Dict[str, Any] = {
        "signal": signal.value,
        "message": message,
        "created_at": time.time(),
        "initial_intensity": intensity,
        "ttl_hours": ttl,
        "author": os.getenv("USER", "unknown_agent")
    }

    try:
        storage.write_metadata(path, payload)
        print(f"✅ Pheromone secreted on {path}")
    except Exception as e:
        print(f"Error writing pheromone to '{path}': {e}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    """Main entry point for the secrete script."""
    parser = argparse.ArgumentParser(description="Secrete a digital pheromone on a file.")
    parser.add_argument("path", help="Target file path")
    parser.add_argument("signal", choices=[t.value for t in SignalType], help="Signal type")
    parser.add_argument("message", help="Message content")
    parser.add_argument("--intensity", type=float, default=1.0, help="Initial intensity (default: 1.0)")
    parser.add_argument("--ttl", type=int, default=72, help="Time-To-Live in hours (default: 72)")

    args = parser.parse_args()

    try:
        secrete(
            args.path,
            SignalType(args.signal),
            args.message,
            args.intensity,
            args.ttl
        )
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
