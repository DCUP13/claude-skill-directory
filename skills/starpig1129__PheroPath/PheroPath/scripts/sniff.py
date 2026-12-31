#!/usr/bin/env python3
"""Script to sniff (read) digital pheromones from files and directories.

This script scans files for the 'user.pheropath' extended attribute, calculates
the current signal intensity based on time decay, and filters weak signals.
"""

import argparse
import json
import math
import os
import sys
import time
from typing import Dict, List, Any, Union

# Add local directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    import storage
except ImportError:
    try:
        from . import storage
    except ImportError:
        print("Error: Could not import storage module.", file=sys.stderr)
        sys.exit(1)

DECAY_RATE = 0.95  # 5% decay per hour


def calculate_intensity(initial_intensity: float, created_at: float) -> float:
    """Calculates current intensity based on time decay.
    
    Formula: I_curr = I_init * (0.95 ^ delta_hours)
    
    Args:
        initial_intensity: The intensity at creation time.
        created_at: The timestamp of creation.

    Returns:
        The current calculated intensity.
    """
    delta_seconds = time.time() - created_at
    delta_hours = delta_seconds / 3600.0
    # Avoid negative time if system clock skews, though mathematically power works fine
    if delta_hours < 0:
        delta_hours = 0
    
    return initial_intensity * (DECAY_RATE ** delta_hours)


def sniff_file(path: str, min_intensity: float = 0.1) -> Union[Dict[str, Any], None]:
    """Reads pheromone from a single file.

    Args:
        path: Path to the file.
        min_intensity: Filtering threshold.

    Returns:
        A dictionary containing the signal data if found and valid, else None.
    """
    try:
        data = storage.read_metadata(path)
        
        if not data:
            return None
        
        current_intensity = calculate_intensity(
            data.get("initial_intensity", 1.0),
            data.get("created_at", time.time())
        )

        if current_intensity < min_intensity:
            return None

        result = {
            "path": path,
            "signal": data.get("signal"),
            "message": data.get("message"),
            "current_intensity": round(current_intensity, 4),
            "created_at": data.get("created_at"),
            "author": data.get("author", "unknown")
        }
        return result

    except Exception as e:
        # Permission denied or other issues
        print(f"Warning: Could not sniff '{path}': {e}", file=sys.stderr)
        return None


def explore(target_path: str, min_intensity: float) -> List[Dict[str, Any]]:
    """Recursively explores a path for pheromones.

    Args:
        target_path: The directory or file to explore.
        min_intensity: The minimum intensity threshold.

    Returns:
        A list of found pheromones.
    """
    results = []
    
    if os.path.isfile(target_path):
        res = sniff_file(target_path, min_intensity)
        if res:
            results.append(res)
    elif os.path.isdir(target_path):
        for root, _, files in os.walk(target_path):
            for file in files:
                full_path = os.path.join(root, file)
                res = sniff_file(full_path, min_intensity)
                if res:
                    results.append(res)
    else:
        print(f"Error: Path '{target_path}' not found.", file=sys.stderr)
        sys.exit(1)
        
    return results


def main() -> None:
    """Main entry point for the sniff script."""
    parser = argparse.ArgumentParser(description="Sniff digital pheromones on files.")
    parser.add_argument("path", help="Target file or directory path")
    parser.add_argument("--min-intensity", type=float, default=0.1, help="Minimum intensity threshold (default: 0.1)")

    args = parser.parse_args()

    try:
        detections = explore(args.path, args.min_intensity)
        print(json.dumps(detections, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
