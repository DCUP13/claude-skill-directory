#!/usr/bin/env python3
"""Immutable local experiment plans, observations and descriptive threshold checks.

This helper never assigns exposure, establishes causal inference, validates demand,
or changes workflow authorization. Python 3.10+, standard library only.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.dont_write_bytecode = True
import pm_decisions as memory


REGISTRY = "experiments.json"
LOCK = ".pm-experiments.lock"
TEMPLATE_LIMIT = 16 * 1024
REPORT_LIMIT = 48 * 1024
require = memory.require
fields = memory.fields
nonempty = memory.nonempty
KINDS = {"customer_observation", "operational_observation", "simulation"}
PLAN_TEXT = {"title", "hypothesis", "mechanism", "owner", "population", "eligibility", "exclusions",
             "measurement_unit", "assignment_unit", "stopping_rule"}
PLAN_FIELDS = PLAN_TEXT | {"id", "decision_ref", "evidence_kind", "design", "arms", "allocation", "window",
                          "metrics", "minimum_observations", "inference_method", "decision_rule", "limitations", "evidence"}
METRIC_TEXT = {"definition", "definition_version", "unit", "numerator_definition", "aggregation", "population"}
METRIC_FIELDS = METRIC_TEXT | {"id", "role", "type", "window", "direction", "target_arm", "comparator", "threshold"}
OBS_FIELDS = {"id", "plan_digest", "evidence_kind", "observed_through", "collection_window", "population",
              "measurement_unit", "assignment_unit", "complete", "instrumentation", "samples", "cells", "evidence"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def timestamp(value):
    nonempty(value, "timestamp")
    require("T" in value, "timestamp must include a time and timezone")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(result.tzinfo is not None and result.utcoffset() is not None, "timestamp must include a timezone")
    return result


def window(value, mature=False):
    fields(value, {"start", "end"} | ({"mature_after"} if mature else set()), set(), "window")
    require(timestamp(value["start"]) < timestamp(value["end"]), "window start must precede end")
    if mature:
        require(timestamp(value["mature_after"]) >= timestamp(value["end"]), "maturity cannot precede window end")


def integer(value, label, nullable=False, positive=False):
    if nullable and value is None:
        return
    require(type(value) is int and 0 <= value <= 10**30, f"{label} must be a nonnegative integer no larger than 10^30")
    if positive:
        require(value > 0, f"{label} must be positive")


def decimal(value, label):
    require(isinstance(value, str) and len(value) <= 128 and re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value),
            f"{label} must be a nonnegative finite decimal string without exponent")
    return Decimal(value)


def texts(value, label, allow_empty=True):
    require(isinstance(value, list) and (allow_empty or bool(value)), f"{label} must be a list")
    for item in value:
        nonempty(item, label)


def sha(value, label):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value), f"invalid {label} digest")


def identifier(value):
    memory.slug(value)
    require(len(value) <= 64, "identifiers must be at most 64 characters")


def short_text(value, label, limit=128):
    nonempty(value, label)
    require(len(value) <= limit, f"{label} exceeds {limit} characters")


def evidence(items, stored=False):
    memory.validate_evidence(items, stored)
    require(len(items) <= 8, "at most eight evidence sources per plan or observation")
    for item in items:
        short_text(item["id"], "evidence id", 64)
        short_text(item["path"], "evidence path", 256)
        path = memory.source_path(item["path"])
        require(path.name.lower().rstrip(" .") not in {REGISTRY, LOCK}, "experiment registries cannot be evidence")


def capture(root, item):
    path = memory.resolve_path(root / memory.source_path(item["path"]))
    for name in (REGISTRY, LOCK):
        reserved = root / name
        require(not reserved.exists() or not path.samefile(reserved), "experiment registry aliases cannot be evidence")
    return memory.capture(root, item)


def validate_plan(plan, stored=False):
    fields(plan, PLAN_FIELDS, {"supersedes", "supersession_reason"}, "plan")
    identifier(plan["id"])
    for key in PLAN_TEXT:
        nonempty(plan[key], key)
    fields(plan["decision_ref"], {"id", "revision"}, set(), "decision_ref")
    identifier(plan["decision_ref"]["id"])
    integer(plan["decision_ref"]["revision"], "decision revision", positive=True)
    require(plan["evidence_kind"] in KINDS, "unsupported evidence_kind")
    require(plan["design"] in {"single_arm", "observational_comparison", "randomized_comparison"}, "unsupported design")
    texts(plan["arms"], "arms", False)
    require(len(plan["arms"]) <= 8, "at most eight arms supported")
    for arm in plan["arms"]:
        identifier(arm)
    require(len(set(plan["arms"])) == len(plan["arms"]), "arms must be distinct")
    require(len(plan["arms"]) == 1 if plan["design"] == "single_arm" else len(plan["arms"]) >= 2,
            "arm cardinality must match design")
    fields(plan["allocation"], set(plan["arms"]), set(), "allocation")
    allocations = [decimal(value, "allocation") for value in plan["allocation"].values()]
    require(all(value > 0 for value in allocations) and sum(Fraction(value) for value in allocations) == 1, "allocation fractions must be positive and sum to one")
    fields(plan["minimum_observations"], set(plan["arms"]), set(), "minimum_observations")
    for value in plan["minimum_observations"].values():
        integer(value, "minimum observations", positive=True)
    window(plan["window"], True)
    require(plan["inference_method"] == "descriptive_only", "only descriptive_only inference is supported")
    fields(plan["decision_rule"], {"met", "not_met", "harm", "inconclusive"}, set(), "decision_rule")
    for value in plan["decision_rule"].values():
        nonempty(value, "decision rule action")
    texts(plan["limitations"], "limitations")
    require(isinstance(plan["metrics"], list) and bool(plan["metrics"]), "metrics must be nonempty")
    require(len(plan["metrics"]) <= 16 and len(plan["metrics"]) * len(plan["arms"]) <= 64,
            "at most sixteen metrics and sixty-four arm x metric cells supported")
    ids = set()
    for metric in plan["metrics"]:
        require(isinstance(metric, dict), "metric must be an object")
        fields(metric, METRIC_FIELDS | ({"denominator_definition"} if metric.get("type") == "rate" else set()), set(), "metric")
        identifier(metric["id"])
        require(metric["id"] not in ids, "duplicate metric id")
        ids.add(metric["id"])
        require(metric["type"] in {"rate", "count"}, "only rate/count metrics supported")
        for key in METRIC_TEXT | ({"denominator_definition"} if metric["type"] == "rate" else set()):
            nonempty(metric[key], key)
        short_text(metric["unit"], "unit")
        short_text(metric["definition_version"], "definition_version")
        require(metric["type"] != "rate" or metric["unit"] == "fraction",
                "rate unit must be fraction; percent and other scales are unsupported")
        require(metric["role"] in {"primary", "guardrail"}, "invalid metric role")
        require(metric["direction"] in {"higher", "lower"}, "invalid metric direction")
        require(metric["target_arm"] in plan["arms"], "unknown target arm")
        require(metric["comparator"] in {"gte", "lte"}, "invalid comparator")
        require(metric["comparator"] == ("gte" if metric["direction"] == "higher" else "lte"), "direction/comparator mismatch")
        threshold = decimal(metric["threshold"], "threshold")
        require(metric["type"] != "rate" or threshold <= 1, "rate threshold is a fraction from zero to one")
        window(metric["window"])
        require(metric["population"] == plan["population"], "metric population must match plan")
        require(all(timestamp(metric["window"][key]) == timestamp(plan["window"][key]) for key in ("start", "end")),
                "metric window must match plan")
    require(sum(metric["role"] == "primary" for metric in plan["metrics"]) == 1, "exactly one primary metric required")
    require(("supersedes" in plan) == ("supersession_reason" in plan), "supersession requires both id and reason")
    if "supersedes" in plan:
        identifier(plan["supersedes"])
        require(plan["supersedes"] != plan["id"], "cannot supersede oneself")
        nonempty(plan["supersession_reason"], "supersession_reason")
    evidence(plan["evidence"], stored)
    require(len(canonical(collection_template(plan))) <= TEMPLATE_LIMIT,
            "collection template exceeds 16 KiB; reduce arms, metrics or identity text")


def validate_observation(obs, plan, plan_digest, previous, stored=False):
    fields(obs, OBS_FIELDS, {"supersedes_observation_id", "correction_reason"}, "observation")
    identifier(obs["id"])
    require(obs["id"] not in {item["id"] for item in previous}, "duplicate observation id")
    sha(obs["plan_digest"], "plan")
    require(obs["plan_digest"] == plan_digest, "observation must reference frozen plan digest")
    require(obs["evidence_kind"] in KINDS, "unsupported evidence_kind")
    timestamp(obs["observed_through"])
    window(obs["collection_window"])
    for key in ("population", "measurement_unit", "assignment_unit"):
        nonempty(obs[key], key)
    require(type(obs["complete"]) is bool, "complete must be boolean")
    fields(obs["instrumentation"], {"valid", "missingness", "exclusions", "notes"}, set(), "instrumentation")
    require(type(obs["instrumentation"]["valid"]) is bool, "instrumentation valid must be boolean")
    for key in ("missingness", "exclusions", "notes"):
        nonempty(obs["instrumentation"][key], key)
    fields(obs["samples"], set(plan["arms"]), set(), "samples")
    for value in obs["samples"].values():
        integer(value, "samples", nullable=True)
    require(isinstance(obs["cells"], list), "cells must be a list")
    metrics = {metric["id"]:metric for metric in plan["metrics"]}
    expected = {(arm, metric) for arm in plan["arms"] for metric in metrics}
    seen = set()
    for cell in obs["cells"]:
        require(isinstance(cell, dict), "cell must be an object")
        require(isinstance(cell.get("metric_id"), str) and cell["metric_id"] in metrics, "unknown cell metric")
        metric = metrics[cell["metric_id"]]
        fields(cell, {"arm", "metric_id", "unit", "definition_version"} | ({"numerator", "denominator"} if metric["type"] == "rate" else {"count"}), set(), "cell")
        require(isinstance(cell["arm"], str) and cell["arm"] in plan["arms"], "unknown cell arm")
        pair = (cell["arm"], cell["metric_id"])
        require(pair not in seen, "duplicate cell")
        seen.add(pair)
        short_text(cell["unit"], "cell unit")
        short_text(cell["definition_version"], "cell definition_version")
        if metric["type"] == "rate":
            integer(cell["numerator"], "numerator", nullable=True)
            integer(cell["denominator"], "denominator", nullable=True)
            if cell["numerator"] is not None and cell["denominator"] is not None:
                require(cell["numerator"] <= cell["denominator"], "numerator cannot exceed denominator")
        else:
            integer(cell["count"], "count", nullable=True)
    require(seen == expected, "all arm x metric cells are required, including missing values")
    require(("supersedes_observation_id" in obs) == ("correction_reason" in obs), "correction requires both id and reason")
    if "supersedes_observation_id" in obs:
        require(obs["supersedes_observation_id"] in {item["id"] for item in previous}, "correction must reference a previous observation")
        nonempty(obs["correction_reason"], "correction_reason")
    elif previous:
        require(timestamp(obs["observed_through"]) >= max(timestamp(item["observed_through"]) for item in previous),
                "cumulative observations cannot regress; corrections require an explicit reference and reason")
        known = {}
        for earlier in previous:
            for key, value in counters(earlier).items():
                if value is not None:
                    known[key] = value
        for key, value in counters(obs).items():
            require(value is None or key not in known or value >= known[key],
                    f"cumulative counter {key} decreased; supply a correction reference and reason")
    evidence(obs["evidence"], stored)


def counters(obs):
    result = {("samples", arm):value for arm, value in obs["samples"].items()}
    for cell in obs["cells"]:
        for field in ("numerator", "denominator", "count"):
            if field in cell:
                result[(cell["arm"], cell["metric_id"], field)] = cell[field]
    return result


def validate_closure(closure, observations):
    fields(closure, {"disposition", "reason", "latest_observation_id", "outstanding_obligations", "followup", "rollback"}, set(), "closure")
    require(closure["disposition"] in {"completed", "stopped_for_harm", "abandoned", "retired"}, "invalid disposition")
    for key in ("reason", "followup", "rollback"):
        nonempty(closure[key], key)
    texts(closure["outstanding_obligations"], "outstanding_obligations")
    require(closure["latest_observation_id"] == (observations[-1]["id"] if observations else None), "closure must name latest observation or null when absent")
    require(closure["disposition"] != "completed" or bool(observations), "completion requires an observation")


def validate_registry(data):
    fields(data, {"schema_version", "experiments"}, set(), "experiment registry")
    require(type(data["schema_version"]) is int and data["schema_version"] == 1, "unsupported schema_version")
    require(isinstance(data["experiments"], list), "experiments must be a list")
    ids = set()
    for experiment in data["experiments"]:
        fields(experiment, {"id", "events"}, set(), "experiment")
        identifier(experiment["id"])
        require(experiment["id"] not in ids, "duplicate experiment id")
        require(isinstance(experiment["events"], list) and bool(experiment["events"]), "events must be nonempty")
        plan = None
        observations = []
        closed = False
        last_timestamp = None
        for revision, event in enumerate(experiment["events"], 1):
            fields(event, {"revision", "recorded_at", "type", "payload", "sha256"}, set(), "event")
            integer(event["revision"], "event revision", positive=True)
            require(event["revision"] == revision, "event revisions must be sequential")
            at = timestamp(event["recorded_at"])
            require(last_timestamp is None or at >= last_timestamp, "event timestamps cannot regress")
            last_timestamp = at
            sha(event["sha256"], "event")
            require(digest({key:value for key, value in event.items() if key != "sha256"}) == event["sha256"], "event SHA-256 mismatch")
            require(not closed, "closed experiment cannot accept events")
            if revision == 1:
                require(event["type"] == "registered", "first event must register the plan")
                plan = event["payload"]
                validate_plan(plan, stored=True)
                require(plan["id"] == experiment["id"], "plan id must match experiment id")
                require("supersedes" not in plan or plan["supersedes"] in ids, "superseded experiment must already exist")
            elif event["type"] == "observed":
                validate_observation(event["payload"], plan, digest(plan), observations, stored=True)
                require(timestamp(event["payload"]["observed_through"]) <= at,
                        "observed-through cannot be later than the local recording timestamp")
                observations.append(event["payload"])
            elif event["type"] == "closed":
                validate_closure(event["payload"], observations)
                closed = True
            else:
                raise ValueError("unknown event type or attempt to revise immutable plan")
        ids.add(experiment["id"])


def load_registry(root):
    """Read/validate only; never resolves decision references or writes state."""
    root = Path(root)
    path = root / REGISTRY
    require(not path.is_symlink(), "experiment registry must not be a symlink")
    if not path.exists():
        return {"schema_version":1, "experiments":[]}
    data = memory.parse_json(memory.read_file(path, memory.REGISTRY_LIMIT, no_symlink=True))
    try:
        validate_registry(data)
    except TypeError as exc:
        raise ValueError(f"invalid experiment registry field type: {exc}") from None
    return data


def find(data, experiment_id):
    memory.slug(experiment_id)
    result = next((item for item in data["experiments"] if item["id"] == experiment_id), None)
    require(result is not None, f"unknown experiment id: {experiment_id}")
    return result


def observations(experiment):
    return [event["payload"] for event in experiment["events"] if event["type"] == "observed"]


def check_sources(root, plan, obs):
    reports = []
    overall = "fresh"
    for origin, items in [("plan", plan["evidence"])] + ([("observation", obs["evidence"])] if obs else []):
        for item in items:
            report = {"origin":origin, "id":item["id"], "path":item["path"], "recorded_sha256":item["sha256"]}
            try:
                current = capture(root, item)
                state = "fresh" if current["sha256"] == item["sha256"] else "needs_review"
                report.update(freshness=state, current_sha256=current["sha256"])
            except (OSError, ValueError, RecursionError) as exc:
                state = "unavailable"
                report.update(freshness=state, current_sha256=None, reason=str(exc))
            if state == "unavailable" or (state == "needs_review" and overall == "fresh"):
                overall = state
            reports.append(report)
    return overall, reports


def evaluate_record(root, experiment):
    plan = experiment["events"][0]["payload"]
    all_obs = observations(experiment)
    obs = all_obs[-1] if all_obs else None
    freshness, sources = check_sources(root, plan, obs)
    report = {"experiment_id":experiment["id"], "revision":len(experiment["events"]), "plan_digest":digest(plan),
              "data_status":"incomplete", "threshold_status":"not_evaluable", "inference_status":"inconclusive",
              "review_required":True, "evidence_kind":plan["evidence_kind"], "design":plan["design"],
              "observed_evidence_kind":obs["evidence_kind"] if obs else None,
              "decision_ref":plan["decision_ref"], "latest_observation_id":obs["id"] if obs else None,
              "observation_ids":[item["id"] for item in all_obs], "corrections":[{"id":item["id"], "supersedes":item["supersedes_observation_id"], "reason":item["correction_reason"]} for item in all_obs if "supersedes_observation_id" in item],
              "freshness":freshness, "sources":sources, "harm_observed":False, "metrics":[], "reasons":[],
              "causal_claim_supported":False, "customer_validation_established":False,
              "registration_timing":"retrospective" if timestamp(experiment["events"][0]["recorded_at"]) >= timestamp(plan["window"]["start"]) else "preregistered_local",
              "closure":experiment["events"][-1]["payload"] if experiment["events"][-1]["type"] == "closed" else None}
    invalid = []
    incomplete = []
    if obs is None:
        incomplete.append("No observations recorded")
    else:
        for key in ("evidence_kind", "population", "measurement_unit", "assignment_unit"):
            if obs[key] != plan[key]:
                invalid.append(f"Observation {key} differs from plan")
        if timestamp(obs["collection_window"]["start"]) != timestamp(plan["window"]["start"]):
            invalid.append("Collection start differs from registered window")
        end = timestamp(obs["collection_window"]["end"])
        planned_end = timestamp(plan["window"]["end"])
        if end > planned_end:
            invalid.append("Collection extends beyond registered window")
        elif end < planned_end:
            incomplete.append("Registered collection window not complete")
        if timestamp(obs["observed_through"]) < end:
            invalid.append("Observed-through precedes collection end")
        if timestamp(obs["observed_through"]) < timestamp(plan["window"]["mature_after"]):
            incomplete.append("Observation maturity not reached")
        if not obs["complete"]:
            incomplete.append("Observation explicitly incomplete")
        if not obs["instrumentation"]["valid"]:
            invalid.append("Instrumentation declared invalid")
        for arm, sample in obs["samples"].items():
            if sample is None or sample < plan["minimum_observations"][arm]:
                incomplete.append(f"Arm {arm}: minimum observations not reached or sample unknown")
        specs = {metric["id"]:metric for metric in plan["metrics"]}
        for cell in obs["cells"]:
            metric = specs[cell["metric_id"]]
            comparable = cell["unit"] == metric["unit"] and cell["definition_version"] == metric["definition_version"]
            if not comparable:
                invalid.append(f"{cell['arm']}/{cell['metric_id']}: unit or definition version differs")
            value = None
            if metric["type"] == "rate":
                if cell["numerator"] is None or cell["denominator"] is None or cell["denominator"] == 0:
                    incomplete.append(f"{cell['arm']}/{cell['metric_id']}: missing values or zero denominator")
                else:
                    with localcontext() as context:
                        context.prec = 40
                        value = Decimal(cell["numerator"]) / Decimal(cell["denominator"])
                    if cell["denominator"] < plan["minimum_observations"][cell["arm"]]:
                        incomplete.append(f"{cell['arm']}/{cell['metric_id']}: rate denominator below minimum")
            elif cell["count"] is None:
                incomplete.append(f"{cell['arm']}/{cell['metric_id']}: missing count")
            else:
                value = Decimal(cell["count"])
            target = cell["arm"] == metric["target_arm"]
            met = None
            if value is not None and comparable and target:
                # Compare rates by exact cross multiplication; displayed quotients may be rounded.
                threshold = Fraction(decimal(metric["threshold"], "threshold"))
                lhs = Fraction(cell["numerator"]) if metric["type"] == "rate" else Fraction(value)
                rhs = threshold * cell["denominator"] if metric["type"] == "rate" else threshold
                met = lhs >= rhs if metric["comparator"] == "gte" else lhs <= rhs
                if metric["role"] == "guardrail" and not met:
                    report["harm_observed"] = True
            report["metrics"].append({"raw":cell, "role":metric["role"], "target":target, "value":str(value) if value is not None else None,
                                      "threshold":metric["threshold"], "comparator":metric["comparator"], "threshold_met":met})
    if freshness != "fresh":
        incomplete.append("Linked evidence changed or is unavailable; inspect stored and current sources")
    report["reasons"] = invalid + incomplete
    report["data_status"] = "invalid_data" if invalid else "incomplete" if incomplete else "valid"
    if report["data_status"] == "valid":
        report["inference_status"] = "descriptive_only"
        report["threshold_status"] = "harm" if report["harm_observed"] else "met" if all(item["threshold_met"] for item in report["metrics"] if item["target"]) else "not_met"
    action = report["threshold_status"] if report["threshold_status"] != "not_evaluable" else "inconclusive"
    report["suggested_next_action"] = plan["decision_rule"]["harm" if report["harm_observed"] else action]
    report["limitations"] = plan["limitations"] + ["Threshold arithmetic is descriptive, not causal inference, customer validation or authorization.",
                                                "Registration timing is local history, not independent proof of preregistration."]
    return report


def evaluate(root, experiment_id):
    root = memory.resolve_path(Path(root))
    return evaluate_record(root, find(load_registry(root), experiment_id))


def decision_snapshot(root, experiment_id):
    """A reference and evaluation from one journal load and one source assessment."""
    root = memory.resolve_path(Path(root))
    report = evaluate_record(root, find(load_registry(root), experiment_id))
    # Match the decision helper's bounded canonical snapshot contract.
    evaluation_digest = memory.digest(report, True)
    ref = {"experiment_id":experiment_id, "revision":report["revision"], "plan_digest":report["plan_digest"],
           "evaluation_digest":evaluation_digest}
    return {"reference":ref, "evaluation":report}


def reference(root, experiment_id):
    return decision_snapshot(root, experiment_id)["reference"]


def collection_template(plan):
    cells = []
    for arm in plan["arms"]:
        for metric in plan["metrics"]:
            cell = {"arm":arm, "metric_id":metric["id"], "unit":metric["unit"], "definition_version":metric["definition_version"]}
            cell.update({"numerator":None, "denominator":None} if metric["type"] == "rate" else {"count":None})
            cells.append(cell)
    return {"id":"replace-observation-id", "plan_digest":digest(plan), "evidence_kind":plan["evidence_kind"],
            "observed_through":plan["window"]["end"], "collection_window":{key:plan["window"][key] for key in ("start", "end")},
            "population":plan["population"], "measurement_unit":plan["measurement_unit"], "assignment_unit":plan["assignment_unit"],
            "complete":False, "instrumentation":{"valid":False, "missingness":"unknown", "exclusions":"unknown", "notes":"Replace with collection checks"},
            "samples":{arm:None for arm in plan["arms"]}, "cells":cells, "evidence":[]}


def template(root, experiment_id):
    experiment = find(load_registry(root), experiment_id)
    return collection_template(experiment["events"][0]["payload"])


@contextmanager
def writer_lock(root):
    path = root / LOCK
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"experiment writer lock exists: {path}; inspect before manually removing a stale lock") from None
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as lock:
            lock.write(str(os.getpid()) + "\n")
        yield
    finally:
        path.unlink()


def atomic_write(root, data):
    content = (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    require(len(content) <= memory.REGISTRY_LIMIT, "experiment registry exceeds size limit")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", prefix=".pm-experiments-", suffix=".tmp", dir=root, delete=False) as output:
            temporary = Path(output.name)
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        require(not (root / REGISTRY).is_symlink(), "experiment registry must not be a symlink")
        os.replace(temporary, root / REGISTRY)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def write_event(root, command, experiment_id, request_path, expected):
    integer(expected, "expected revision")
    request = memory.parse_json(memory.read_file(Path(request_path), memory.FILE_LIMIT))
    with writer_lock(root):
        data = load_registry(root)
        if command == "register":
            validate_plan(request)
            experiment_id = request["id"]
            require(expected == 0, "registration requires expected revision zero; plans are immutable")
            require(not any(item["id"] == experiment_id for item in data["experiments"]), "experiment already registered; plans are immutable")
            decision = next((item for item in memory.load_registry(root)["decisions"] if item["id"] == request["decision_ref"]["id"]), None)
            require(decision is not None and len(decision["revisions"]) >= request["decision_ref"]["revision"], "referenced decision revision does not exist")
            require("supersedes" not in request or any(item["id"] == request["supersedes"] for item in data["experiments"]), "superseded experiment does not exist")
            experiment = {"id":experiment_id, "events":[]}
            data["experiments"].append(experiment)
        else:
            experiment = find(data, experiment_id)
            require(len(experiment["events"]) == expected, f"revision conflict: expected {expected}, current {len(experiment['events'])}")
            require(experiment["events"][-1]["type"] != "closed", "experiment is closed")
            plan = experiment["events"][0]["payload"]
            if command == "observe":
                validate_observation(request, plan, digest(plan), observations(experiment))
            else:
                validate_closure(request, observations(experiment))
        if command != "close":
            request["evidence"] = [dict(item, **capture(root, item)) for item in request["evidence"]]
        event = {"revision":expected + 1, "recorded_at":datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                 "type":{"register":"registered", "observe":"observed", "close":"closed"}[command], "payload":request}
        event["sha256"] = digest(event)
        experiment["events"].append(event)
        validate_registry(data)
        require(len(canonical(evaluate_record(root, experiment))) <= REPORT_LIMIT,
                "evaluation exceeds 48 KiB; reduce contract/source metadata or use a new experiment for further history")
        atomic_write(root, data)
    return {"status":"recorded", "experiment_id":experiment_id, "revision":expected + 1, "plan_digest":digest(experiment["events"][0]["payload"])}


def main():
    parser = memory.JsonArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True, parser_class=memory.JsonArgumentParser)
    for name in ("register", "template", "observe", "evaluate", "reference", "status", "show", "close"):
        command = commands.add_parser(name)
        command.add_argument("feature_dir")
        if name not in {"register", "status"}:
            command.add_argument("id")
        if name in {"register", "observe", "close"}:
            command.add_argument("--input", required=True)
            command.add_argument("--expect-revision", required=True, type=int)
    try:
        args = parser.parse_args()
        root = memory.resolve_path(Path(args.feature_dir))
        require(root.is_dir(), "feature directory must be an existing directory")
        if args.command in {"register", "observe", "close"}:
            result = write_event(root, args.command, getattr(args, "id", None), args.input, args.expect_revision)
        elif args.command == "template":
            result = template(root, args.id)
        elif args.command == "evaluate":
            result = evaluate(root, args.id)
        elif args.command == "reference":
            result = reference(root, args.id)
        elif args.command == "show":
            result = find(load_registry(root), args.id)
        else:
            data = load_registry(root)
            result = {"status":"recorded" if (root / REGISTRY).exists() else "unrecorded",
                      "experiments":[evaluate_record(root, experiment) for experiment in data["experiments"]]}
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        return 0
    except (OSError, ValueError, RecursionError, OverflowError, TypeError) as exc:
        print(json.dumps({"error":str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
