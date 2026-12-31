#!/usr/bin/env python3
"""Record and inspect PM artifact integrity (Python 3.10+, stdlib).

Exit 0: JSON report, including stale/invalid phases. Exit 2: JSON error on stderr.
Uses integrity.json only; never reads or modifies upstream state.json approvals.
Certifies artifact integrity only, not human approval or authorization to proceed.
The sidecar is not a concurrent-writer database.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import sys
import tempfile


STATUSES = {"draft", "complete", "blocked"}
VERDICTS = {None, "PASS", "BLOCKED", "PASS_WITH_CORRECTIONS"}
NAME = re.compile(r"[a-z][a-z0-9_-]{0,79}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
SIDECAR = "integrity.json"
RESERVED = {SIDECAR, "state.json"}


class StateError(ValueError):
    """Invalid input or unsafe state; never silently repair it."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def record_hash(record):
    return digest(json.dumps(record, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=True).encode("utf-8"))


def file_path(root, relative):
    """Validate portable relative paths before reading; resolve symlinks too."""
    if (not isinstance(relative, str) or not relative or "\\" in relative
            or ":" in relative or any(ord(c) < 32 for c in relative)
            or PureWindowsPath(relative).drive or Path(relative).is_absolute()
            or any(p in {"", ".", ".."} for p in relative.split("/"))):
        raise StateError("unsafe relative path: " + repr(relative))
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or path == root:
        raise StateError("path escapes feature directory: " + relative)
    if path.name.casefold() in RESERVED or Path(relative).name.casefold() in RESERVED:
        raise StateError("integrity.json and state.json cannot be inputs or outputs")
    return path


def read_file(root, relative, nonempty=False):
    path = file_path(root, relative)
    if not path.is_file():
        raise StateError("missing or non-file artifact: " + relative)
    data = path.read_bytes()
    if nonempty and not data.strip():
        raise StateError("empty output: " + relative)
    return digest(data)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise StateError("duplicate JSON key: " + key)
        result[key] = value
    return result


def check_cycles(phases):
    active, done = set(), set()

    def visit(name):
        if name in active:
            raise StateError("dependency cycle at phase: " + name)
        if name in done or name not in phases:
            return
        active.add(name)
        for dependency in phases[name]["dependencies"]:
            visit(dependency)
        active.remove(name)
        done.add(name)

    for name in phases:
        visit(name)


def load_state(root):
    path = root / SIDECAR
    if path.is_symlink():
        raise StateError("integrity.json must not be a symlink")
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if (not isinstance(data, dict) or set(data) != {"schema_version", "phases"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or not isinstance(data["phases"], dict)):
        raise StateError("unsupported or malformed integrity schema")
    fields = {"status", "inputs", "outputs", "dependencies", "verdict", "note"}
    for name, record in data["phases"].items():
        if (not NAME.fullmatch(name) or not isinstance(record, dict)
                or set(record) != fields or record["status"] not in STATUSES
                or record["verdict"] not in VERDICTS or not isinstance(record["note"], str)):
            raise StateError("malformed phase record: " + name)
        for field in ("inputs", "outputs", "dependencies"):
            values = record[field]
            if not isinstance(values, dict):
                raise StateError("malformed snapshot map: " + name + "." + field)
            for key, value in values.items():
                if not isinstance(value, str) or not SHA.fullmatch(value):
                    raise StateError("invalid SHA256 snapshot: " + name)
                if field == "dependencies":
                    if not NAME.fullmatch(key):
                        raise StateError("invalid dependency name: " + key)
                else:
                    file_path(root, key)
        if not record["outputs"]:
            raise StateError("phase record has no outputs: " + name)
    check_cycles(data["phases"])
    return data


def completion_errors(name, record):
    errors = []
    if record["verdict"] in {"BLOCKED", "PASS_WITH_CORRECTIONS"}:
        errors.append("non-PASS verdict cannot complete a phase")
    if name in {"review", "validation"}:
        if record["verdict"] != "PASS":
            errors.append(name + " requires verdict PASS")
        if "prd.md" not in record["inputs"]:
            errors.append(name + " requires prd.md as an input")
    if (name in {"delivery", "implementation"} or name.startswith("implementation-")):
        if not {"review", "validation"}.intersection(record["dependencies"]):
            errors.append("delivery/implementation requires dependency review or validation")
    return errors


def report(root, state):
    if state is None:
        return {"schema_version": 1, "status": "unverified", "phases": {}}
    phases, assessed = state["phases"], {}

    def assess(name):
        if name in assessed:
            return assessed[name]
        record = phases[name]
        invalid, stale = [], []
        if record["status"] == "complete":
            invalid.extend(completion_errors(name, record))
        for field in ("inputs", "outputs"):
            for relative, expected in record[field].items():
                try:
                    actual = read_file(root, relative,
                                       field == "outputs" and record["status"] == "complete")
                    if actual != expected:
                        stale.append(field + " content changed: " + relative)
                except (OSError, ValueError) as exc:
                    invalid.append(str(exc))
        for dependency, expected in record["dependencies"].items():
            if dependency not in phases:
                invalid.append("missing dependency record: " + dependency)
                continue
            result = assess(dependency)
            if result["status"] != "complete":
                stale.append("dependency " + dependency + " is " + result["status"])
            if record_hash(phases[dependency]) != expected:
                stale.append("dependency record changed: " + dependency)
        status = "invalid" if invalid else "stale" if stale else record["status"]
        assessed[name] = {"status": status, "recorded_status": record["status"],
                          "reasons": invalid + stale}
        return assessed[name]

    for name in phases:
        assess(name)
    return {"schema_version": 1, "status": "ok", "phases": assessed}


def save_atomic(root, state):
    """Write a same-directory temp, flush it, then replace; clean up on failure."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root,
                                         prefix=".pm-integrity-", suffix=".tmp", delete=False) as stream:
            temporary = stream.name
            json.dump(state, stream, indent=2, sort_keys=True, ensure_ascii=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, root / SIDECAR)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)


def record_phase(root, state, args):
    if not NAME.fullmatch(args.phase):
        raise StateError("phase must be a lowercase identifier (letters, digits, _ or -)")
    state = state or {"schema_version": 1, "phases": {}}
    phases = state["phases"]
    record = {"status": args.status,
              "inputs": {p: read_file(root, p) for p in args.input},
              "outputs": {p: read_file(root, p, args.status == "complete") for p in args.output},
              "dependencies": {}, "verdict": args.verdict, "note": args.note}
    current = report(root, state)
    for dependency in args.depends:
        if dependency not in phases:
            raise StateError("unknown dependency: " + dependency)
        if args.status == "complete" and current["phases"][dependency]["status"] != "complete":
            raise StateError("dependency is not complete and fresh: " + dependency)
        record["dependencies"][dependency] = record_hash(phases[dependency])
    if args.status == "complete":
        errors = completion_errors(args.phase, record)
        if errors:
            raise StateError("; ".join(errors))
    phases[args.phase] = record
    check_cycles(phases)
    result = report(root, state)
    if args.status == "complete" and result["phases"][args.phase]["status"] != "complete":
        raise StateError("phase cannot complete: " + "; ".join(result["phases"][args.phase]["reasons"]))
    save_atomic(root, state)
    return result


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise StateError(message)


def main(argv=None):
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    status = commands.add_parser("status", help="read-only state and freshness report")
    status.add_argument("feature_dir")
    record = commands.add_parser("record", help="record an artifact-backed phase")
    record.add_argument("feature_dir")
    record.add_argument("phase")
    record.add_argument("--status", required=True, choices=sorted(STATUSES))
    record.add_argument("--output", required=True, action="append")
    record.add_argument("--input", action="append", default=[])
    record.add_argument("--depends", action="append", default=[])
    record.add_argument("--verdict", choices=sorted(VERDICTS - {None}))
    record.add_argument("--note", default="")
    try:
        args = parser.parse_args(argv)
        root = Path(args.feature_dir).resolve(strict=True)
        if not root.is_dir():
            raise StateError("feature directory must already exist")
        state = load_state(root)
        result = report(root, state) if args.command == "status" else record_phase(root, state, args)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
