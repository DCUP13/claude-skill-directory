#!/usr/bin/env python3
"""Initialize or check a SHA-256 baseline of the effective mcpServers objects."""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path


CONFIGS = (Path.home() / ".gemini/config/mcp_config.json",)
BASELINE = Path.home() / ".gemini/antigravity-bridge/state/mcp_integrity_baseline.json"


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def read_object(path):
    try:
        obj = json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
        if not isinstance(obj, dict):
            raise ValueError
        return obj
    except (OSError, ValueError, RecursionError) as exc:
        raise ValueError(f"cannot read an unambiguous JSON object from {path}") from exc


def server_digest(path):
    servers = read_object(path).get("mcpServers")
    if not isinstance(servers, dict):
        raise ValueError(f"missing or invalid mcpServers object in {path}")
    encoded = json.dumps(servers, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(encoded.encode("ascii")).hexdigest()


def write_baseline(path, files):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
            temp_path = Path(tmp.name)
            json.dump({"version": 1, "files": files}, tmp, indent=2)
            tmp.write("\n")
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--init", action="store_true", help="record the current trusted configuration")
    mode.add_argument("--check", action="store_true", help="compare the current configuration to the baseline")
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--config", type=Path, action="append", help="override the default pair (repeatable)")
    args = parser.parse_args(argv)
    try:
        configs = [p.resolve() for p in (args.config or CONFIGS)]
        if args.baseline.resolve() in configs:
            raise ValueError("baseline path overlaps a configuration")
        current = {str(p): server_digest(p) for p in configs}
        if args.init:
            write_baseline(args.baseline, current)
            print(f"Initialized {len(current)} MCP digests in {args.baseline}")
            return 0
        baseline = read_object(args.baseline)
        expected = baseline.get("files")
        if (baseline.get("version") != 1 or not isinstance(expected, dict) or not expected
                or not all(isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h) for h in expected.values())):
            raise ValueError("invalid MCP integrity baseline")
        changed = sorted(p for p in expected.keys() | current.keys() if expected.get(p) != current.get(p))
        if changed:
            for path in changed:
                print(f"DRIFT {path}")
            return 1
        print(f"PASS {len(current)} MCP configurations match")
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
