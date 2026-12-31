#!/usr/bin/env python3
"""Script to cleanse (remove) digital pheromones from files.

This script removes the 'user.pheropath' extended attribute. It supports removing
attributes from a single file, or pruning weak/expired pheromones from a directory.
"""

import argparse
import json
import os
import sys
import time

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

DECAY_RATE = 0.95

def calculate_intensity(initial_intensity: float, created_at: float) -> float:
    """Calculates current intensity."""
    delta_seconds = time.time() - created_at
    delta_hours = delta_seconds / 3600.0
    if delta_hours < 0: delta_hours = 0
    return initial_intensity * (DECAY_RATE ** delta_hours)

def cleanse_file(path: str, force: bool = False, prune_threshold: float = -1.0) -> bool:
    """Removes pheromone from a file based on criteria.

    Args:
        path: Path to the file.
        force: If True, remove regardless of intensity.
        prune_threshold: If >= 0, remove only if current intensity < threshold.

    Returns:
        True if removed, False otherwise.
    """
    try:
        # Check if metadata exists
        data = storage.read_metadata(path)
        if not data:
            return False  # Nothing to remove

        should_remove = False
        
        if force:
            should_remove = True
        elif prune_threshold >= 0:
            current_intensity = calculate_intensity(
                data.get("initial_intensity", 1.0),
                data.get("created_at", time.time())
            )
            if current_intensity < prune_threshold:
                should_remove = True
        
        if should_remove:
            if storage.remove_metadata(path):
                print(f"🧹 Cleansed: {path}")
                return True
            
        return False

    except Exception as e:
        print(f"Error cleansing '{path}': {e}", file=sys.stderr)
        return False

def cleanse_recursive(target_path: str, force: bool, prune_threshold: float) -> None:
    """Recursively cleanses a directory."""
    if os.path.isfile(target_path):
        cleanse_file(target_path, force, prune_threshold)
    elif os.path.isdir(target_path):
        for root, _, files in os.walk(target_path):
            for file in files:
                full_path = os.path.join(root, file)
                cleanse_file(full_path, force, prune_threshold)
    else:
        print(f"Error: Path '{target_path}' not found.", file=sys.stderr)
        sys.exit(1)

def main() -> None:
    """Main entry for cleanse script."""
    parser = argparse.ArgumentParser(description="Cleanse digital pheromones.")
    parser.add_argument("path", help="Target file or directory path")
    parser.add_argument("--all", action="store_true", help="Force remove all pheromones in target")
    parser.add_argument("--prune", type=float, help="Remove pheromones with intensity below this value")

    args = parser.parse_args()

    if not args.all and args.prune is None:
        # Default behavior: If pointing to a single file, remove it (force-like behavior for single file?)
        # Or should we require a flag?
        # User defined: "remove specific file's pheromone OR remove directory under X intensity"
        # Let's assume if no flags and it's a file, remove it. If directory, warn? 
        # To be safe, let's treat no-flags as "remove specific file" (force=True for that file).
        if os.path.isfile(args.path):
            cleanse_file(args.path, force=True)
        else:
             print("Error: For directories, specify --all or --prune.", file=sys.stderr)
             sys.exit(1)
    else:
        threshold = -1.0
        if args.prune is not None:
            threshold = args.prune
        
        cleanse_recursive(args.path, args.all, threshold)

if __name__ == "__main__":
    main()
