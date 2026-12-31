#!/usr/bin/env python3
"""Local evidence-linked decision history. Python 3.10+, standard library only.

Freshness describes selected content, never the correctness or approval of a
decision. Workflow authorization and source artifacts are never written here.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import sys
import tempfile

# Reading linked journals must not create files in an installed skill directory.
sys.dont_write_bytecode = True

FILE_LIMIT = 1024 * 1024
VALUE_LIMIT = 64 * 1024
REGISTRY_LIMIT = 16 * 1024 * 1024
REGISTRY = "decisions.json"
LOCK = ".pm-decisions.lock"
EXPERIMENT_RESERVED = {"experiments.json", ".pm-experiments.lock"}
RESERVED = {REGISTRY, LOCK, "state.json", "integrity.json"} | EXPERIMENT_RESERVED
TEXT_FIELDS = {"title", "choice", "rationale"}
LIST_FIELDS = {"alternatives", "assumptions", "revisit_when", "affects"}
OPTIONAL_FIELDS = {"owner", "expected_outcome", "change_reason"}
EXPERIMENT_REF_FIELDS = {"experiment_id", "revision", "plan_digest", "evaluation_digest"}
EVIDENCE_FIELDS = {"id", "path", "claim"}
EVIDENCE_OPTIONAL = {"pointer", "source_url", "observed_at"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, required, optional, label):
    require(isinstance(value, dict), f"{label} must be an object")
    require(required <= value.keys(), f"{label} is missing required fields")
    require(value.keys() <= required | optional, f"{label} contains unknown fields")


def nonempty(value, label):
    require(isinstance(value, str) and bool(value.strip()), f"{label} must be a nonempty string")
    value.encode("utf-8")  # Reject unpaired Unicode surrogates before storing them.


def slug(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value),
            "decision id must be a lowercase slug")


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def finite_float(text):
    number = float(text)
    require(math.isfinite(number), "non-finite JSON numbers are not supported")
    return number


def invalid_constant(text):
    raise ValueError(f"non-finite JSON number: {text}")


def parse_json(text):
    return json.loads(text, object_pairs_hook=object_pairs, parse_float=finite_float,
                      parse_constant=invalid_constant)


def read_file(path, limit, no_symlink=False):
    if no_symlink:
        require(not path.is_symlink(), f"registry must not be a symlink: {path}")
    require(stat.S_ISREG(path.stat().st_mode), f"not a regular file: {path}")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    if no_symlink:
        flags |= getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags), "rb") as source:
        require(stat.S_ISREG(os.fstat(source.fileno()).st_mode), f"not a regular file: {path}")
        data = source.read(limit + 1)
    require(len(data) <= limit, f"file exceeds {limit} bytes: {path}")
    return data.decode("utf-8")


def source_path(path, historical=False):
    nonempty(path, "evidence path")
    portable = path.replace("\\", "/")
    parts = portable.split("/")
    require(not PureWindowsPath(path).drive and not portable.startswith("/")
            and all(part not in ("", ".", "..") for part in parts)
            and ":" not in path and "\x00" not in path,
            "evidence path must be a confined relative path without traversal")
    # 0.7 histories may cite a source whose name only became reserved in 0.8.
    # Retain those snapshots; current capture still rejects the reserved source.
    prohibited = RESERVED - EXPERIMENT_RESERVED if historical else RESERVED
    require(parts[-1].lower().rstrip(" .") not in prohibited,
            "workflow registries cannot be evidence sources")
    return Path(*parts)


def pointer_tokens(pointer):
    require(isinstance(pointer, str), "pointer must be a string")
    pointer.encode("utf-8")
    require(pointer == "" or pointer.startswith("/"), "JSON Pointer must be empty or start with /")
    require(re.search(r"~(?:[^01]|$)", pointer) is None, "malformed JSON Pointer escape")
    return [] if pointer == "" else [part.replace("~1", "/").replace("~0", "~")
                                     for part in pointer[1:].split("/")]


def select(value, pointer):
    for token in pointer_tokens(pointer):
        if isinstance(value, dict):
            require(token in value, f"JSON Pointer selected value is missing: {pointer}")
            value = value[token]
        elif isinstance(value, list):
            require(re.fullmatch(r"0|[1-9][0-9]*", token) is not None,
                    f"invalid JSON Pointer array index: {pointer}")
            require(len(token) <= 20 and int(token) < len(value),
                    f"JSON Pointer array index is missing: {pointer}")
            value = value[int(token)]
        else:
            raise ValueError(f"JSON Pointer selected value is missing: {pointer}")
    return value


def snapshot_bytes(value, has_pointer):
    if has_pointer:
        text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    else:
        nonempty(value, "whole-file snapshot")
        text = value
    data = text.encode("utf-8")
    require(len(data) <= VALUE_LIMIT, f"evidence snapshot exceeds {VALUE_LIMIT} bytes")
    return data


def digest(value, has_pointer):
    return hashlib.sha256(snapshot_bytes(value, has_pointer)).hexdigest()


def validate_evidence(evidence, stored=False):
    require(isinstance(evidence, list) and bool(evidence), "evidence must be a nonempty list")
    ids = set()
    for item in evidence:
        required = EVIDENCE_FIELDS | ({"value", "sha256"} if stored else set())
        fields(item, required, EVIDENCE_OPTIONAL, "evidence item")
        for name in EVIDENCE_FIELDS | ({"source_url", "observed_at"} & item.keys()):
            nonempty(item[name], "evidence " + name)
        require(item["id"] not in ids, "duplicate evidence id")
        ids.add(item["id"])
        source_path(item["path"], historical=stored)
        if "pointer" in item:
            pointer_tokens(item["pointer"])
        if stored:
            require(isinstance(item["sha256"], str) and
                    re.fullmatch(r"[0-9a-f]{64}", item["sha256"]) is not None,
                    "invalid snapshot SHA-256")
            require(digest(item["value"], "pointer" in item) == item["sha256"],
                    "snapshot SHA-256 does not match stored value")


def validate_content(value, stored=False):
    required = TEXT_FIELDS | LIST_FIELDS | {"evidence"}
    required |= {"revision", "recorded_at"} if stored else {"id"}
    fields(value, required, OPTIONAL_FIELDS | {"experiment_refs"}, "decision revision" if stored else "request")
    for name in TEXT_FIELDS | (OPTIONAL_FIELDS & value.keys()):
        nonempty(value[name], name)
    for name in LIST_FIELDS:
        require(isinstance(value[name], list), f"{name} must be a list")
        for item in value[name]:
            nonempty(item, name + " item")
        if name in {"alternatives", "revisit_when"}:
            require(bool(value[name]), f"{name} must not be empty")
    validate_evidence(value["evidence"], stored)
    if "experiment_refs" in value:
        validate_experiment_refs(value["experiment_refs"], stored)
    if stored:
        require(type(value["revision"]) is int and value["revision"] > 0, "invalid revision number")
        nonempty(value["recorded_at"], "recorded_at")
        timestamp = datetime.fromisoformat(value["recorded_at"].replace("Z", "+00:00"))
        require(timestamp.tzinfo is not None, "recorded_at must include a timezone")
        if value["revision"] > 1:
            require("change_reason" in value, "subsequent revisions require change_reason")
    else:
        slug(value["id"])


def validate_experiment_refs(refs, stored=False):
    require(isinstance(refs, list) and 1 <= len(refs) <= 64,
            "experiment_refs must contain 1..64 exact result references")
    ids = set()
    for ref in refs:
        fields(ref, EXPERIMENT_REF_FIELDS | ({"evaluation"} if stored else set()), set(), "experiment reference")
        slug(ref["experiment_id"])
        require(ref["experiment_id"] not in ids, "duplicate experiment reference")
        ids.add(ref["experiment_id"])
        require(type(ref["revision"]) is int and ref["revision"] > 0, "invalid experiment revision")
        for key in ("plan_digest", "evaluation_digest"):
            require(isinstance(ref[key], str) and re.fullmatch(r"[0-9a-f]{64}", ref[key]) is not None,
                    "invalid experiment " + key)
        if stored:
            require(isinstance(ref["evaluation"], dict), "experiment evaluation must be an object")
            evaluation = ref["evaluation"]
            for key in ("experiment_id", "revision", "plan_digest"):
                require(type(evaluation.get(key)) is type(ref[key]) and evaluation.get(key) == ref[key],
                        "experiment reference identity differs from evaluated " + key)
            for key, allowed in (("freshness", {"fresh", "needs_review", "unavailable"}),
                                 ("data_status", {"valid", "invalid_data", "incomplete"}),
                                 ("threshold_status", {"met", "not_met", "harm", "not_evaluable"}),
                                 ("inference_status", {"descriptive_only", "inconclusive"})):
                require(isinstance(evaluation.get(key), str) and evaluation[key] in allowed,
                        "invalid stored experiment " + key)
            require(digest(ref["evaluation"], True) == ref["evaluation_digest"],
                    "experiment evaluation digest does not match stored snapshot")


def experiment_snapshot(root, experiment_id):
    # Lazy import keeps old portable decision use independent of the new helper.
    from pm_experiments import decision_snapshot
    snapshot = decision_snapshot(root, experiment_id)
    value = dict(snapshot["reference"], evaluation=snapshot["evaluation"])
    validate_experiment_refs([value], stored=True)
    return value


def capture_experiment_refs(root, refs):
    snapshots = []
    for ref in refs:
        current = experiment_snapshot(root, ref["experiment_id"])
        require(all(current[key] == ref[key] for key in EXPERIMENT_REF_FIELDS),
                f"experiment reference changed: {ref['experiment_id']}; review the latest result")
        snapshots.append(current)
    return snapshots


def load_registry(root):
    path = root / REGISTRY
    require(not path.is_symlink(), "registry must not be a symlink")
    if not path.exists():
        return {"schema_version": 1, "decisions": []}
    data = parse_json(read_file(path, REGISTRY_LIMIT, no_symlink=True))
    fields(data, {"schema_version", "decisions"}, set(), "registry")
    require(type(data["schema_version"]) is int and data["schema_version"] == 1, "unsupported schema_version")
    require(isinstance(data["decisions"], list), "decisions must be a list")
    ids = set()
    for decision in data["decisions"]:
        fields(decision, {"id", "revisions"}, set(), "stored decision")
        slug(decision["id"])
        require(decision["id"] not in ids, "duplicate decision id")
        ids.add(decision["id"])
        require(isinstance(decision["revisions"], list) and bool(decision["revisions"]),
                "revisions must be a nonempty list")
        for number, revision in enumerate(decision["revisions"], 1):
            validate_content(revision, stored=True)
            require(revision["revision"] == number, "revision sequence must start at 1 without gaps")
    return data


def resolve_path(path):
    try:
        return path.resolve(strict=True)
    except RuntimeError as exc:
        # Python 3.10-3.12 report symlink loops as RuntimeError, not OSError.
        raise ValueError(f"cannot resolve path: {exc}") from None


def capture(root, item):
    path = resolve_path(root / source_path(item["path"]))
    require(path.is_relative_to(root), "evidence path escapes feature directory")
    require(path.name.lower().rstrip(" .") not in RESERVED, "workflow registries cannot be evidence sources")
    for name in RESERVED:
        registry = root / name
        require(not registry.exists() or not path.samefile(registry),
                "workflow registry aliases cannot be evidence sources")
    text = read_file(path, FILE_LIMIT)
    value = select(parse_json(text), item["pointer"]) if "pointer" in item else text
    return {"value": value, "sha256": digest(value, "pointer" in item)}


@contextmanager
def writer_lock(root):
    path = root / LOCK
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"decision writer lock exists: {path}; inspect it before manually removing a stale lock") from None
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as lock:
            lock.write(str(os.getpid()) + "\n")
        yield
    finally:
        path.unlink()


def atomic_write(root, data):
    content = (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    require(len(content) <= REGISTRY_LIMIT, f"registry exceeds {REGISTRY_LIMIT} bytes")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", prefix=".pm-decisions-", suffix=".tmp", dir=root,
                                         delete=False) as output:
            temporary = Path(output.name)
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        require(not (root / REGISTRY).is_symlink(), "registry must not be a symlink")
        os.replace(temporary, root / REGISTRY)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def record(root, request_path, expected):
    require(expected >= 0, "expected revision must be nonnegative")
    request = parse_json(read_file(Path(request_path), FILE_LIMIT))
    validate_content(request)
    with writer_lock(root):
        data = load_registry(root)
        decision = next((d for d in data["decisions"] if d["id"] == request["id"]), None)
        actual = len(decision["revisions"]) if decision else 0
        require(actual == expected, f"revision conflict: expected {expected}, current {actual}")
        if actual:
            require("change_reason" in request, "subsequent revisions require change_reason")
        revision = {key: value for key, value in request.items() if key != "id"}
        revision.update(revision=actual + 1, recorded_at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"))
        revision["evidence"] = [dict(item, **capture(root, item)) for item in request["evidence"]]
        if "experiment_refs" in request:
            revision["experiment_refs"] = capture_experiment_refs(root, request["experiment_refs"])
        if decision is None:
            decision = {"id": request["id"], "revisions": []}
            data["decisions"].append(decision)
        decision["revisions"].append(revision)
        atomic_write(root, data)
    return {"status": "recorded", "id": request["id"], "revision": actual + 1}


def status(root):
    data = load_registry(root)
    reports = []
    for decision in data["decisions"]:
        latest = decision["revisions"][-1]
        report = dict(latest, id=decision["id"], evidence=[], freshness="fresh")
        for item in latest["evidence"]:
            evidence = {key: value for key, value in item.items() if key not in {"value", "sha256"}}
            evidence["recorded"] = {"value": item["value"], "sha256": item["sha256"]}
            try:
                evidence["current"] = capture(root, item)
                changed = evidence["current"]["sha256"] != item["sha256"]
                evidence.update(freshness="needs_review" if changed else "fresh",
                                reason="selected evidence changed" if changed else "selected evidence unchanged")
            except (OSError, ValueError, RecursionError) as exc:
                evidence.update(current=None, freshness="unavailable", reason=str(exc))
            if evidence["freshness"] == "unavailable" or (evidence["freshness"] == "needs_review" and report["freshness"] == "fresh"):
                report["freshness"] = evidence["freshness"]
            report["evidence"].append(evidence)
        if "experiment_refs" in latest:
            report["experiment_refs"] = []
            for ref in latest["experiment_refs"]:
                item = {"experiment_id": ref["experiment_id"], "recorded": ref}
                try:
                    item["current"] = experiment_snapshot(root, ref["experiment_id"])
                    changed = any(item["current"][key] != ref[key] for key in EXPERIMENT_REF_FIELDS)
                    item.update(freshness="needs_review" if changed else "fresh",
                                reason="experiment result or sources changed" if changed else "exact experiment result unchanged")
                    source_freshness = item["current"]["evaluation"].get("freshness", "fresh")
                    if source_freshness in {"unavailable", "needs_review"}:
                        item.update(freshness=source_freshness,
                                    reason="experiment source evidence is " + source_freshness)
                except (OSError, ValueError, RecursionError, ImportError) as exc:
                    item.update(current=None, freshness="unavailable", reason=str(exc))
                if item["freshness"] == "unavailable" or (item["freshness"] == "needs_review" and report["freshness"] == "fresh"):
                    report["freshness"] = item["freshness"]
                report["experiment_refs"].append(item)
        reports.append(report)
    return {"status": "recorded" if (root / REGISTRY).exists() else "unrecorded", "decisions": reports}


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def main():
    parser = JsonArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True, parser_class=JsonArgumentParser)
    for name in ("record", "status", "show"):
        command = commands.add_parser(name)
        command.add_argument("feature_dir")
        if name == "record":
            command.add_argument("--input", required=True)
            command.add_argument("--expect-revision", required=True, type=int)
        if name == "show":
            command.add_argument("id")
    try:
        args = parser.parse_args()
        root = resolve_path(Path(args.feature_dir))
        require(root.is_dir(), "feature directory must be an existing directory")
        if args.command == "record":
            result = record(root, args.input, args.expect_revision)
        elif args.command == "status":
            result = status(root)
        else:
            slug(args.id)
            result = next((d for d in load_registry(root)["decisions"] if d["id"] == args.id), None)
            require(result is not None, f"unknown decision id: {args.id}")
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        return 0
    except (OSError, ValueError, RecursionError, OverflowError, ImportError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
