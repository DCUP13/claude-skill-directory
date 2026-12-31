#!/usr/bin/env python3
"""Read-only descriptive rates, included-cost economics and aggregate capacity.

Python 3.10+, standard library only; this file runs independently of other PM
helpers. Decimal inputs become exact rational values for calculations, including
period conversion and break-even boundaries. Decimal strings round only display.
"""
import argparse
from collections import deque
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import stat
import sys


INPUT_LIMIT = 1024 * 1024
OUTPUT_LIMIT = 8 * 1024 * 1024
MAX_ITEMS = 1000
MAX_SCENARIOS = 100
PRECISION = {"significant_digits": 50, "rounding": "ROUND_HALF_EVEN",
             "arithmetic": "Exact rational calculations after Decimal input validation; only displayed decimal strings are rounded."}
DECIMAL_PATTERN = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, required, optional=(), label="request"):
    require(isinstance(value, dict), f"{label} must be an object")
    require(set(required) <= value.keys(), f"{label} is missing required fields")
    require(value.keys() <= set(required) | set(optional), f"{label} contains unknown fields")


def text(value, label):
    require(isinstance(value, str) and bool(value.strip()) and len(value) <= 128,
            f"{label} must be a nonempty string of at most 128 characters")
    value.encode("utf-8")
    return value


def sequence(value, label, maximum=MAX_ITEMS, nonempty=False):
    require(isinstance(value, list) and len(value) <= maximum,
            f"{label} must be a list with at most {maximum} items")
    require(not nonempty or bool(value), f"{label} must not be empty")
    return value


def unique_ids(values, label):
    sequence(values, label)
    for value in values:
        text(value, label + " id")
    require(len(values) == len(set(values)), f"{label} has duplicate ids")


def decimal_input(value, label):
    require(type(value) is int or isinstance(value, str),
            f"{label} must be an integer or decimal string, not a float or boolean")
    raw = str(value)
    require(len(raw) <= 128 and DECIMAL_PATTERN.fullmatch(raw) is not None,
            f"{label} is not a bounded decimal")
    exponent = raw.lower().partition("e")[2]
    require(not exponent or -50 <= int(exponent) <= 50,
            f"{label} exponent is outside -50..50")
    number = Decimal(raw)
    require(number.is_finite() and number >= 0, f"{label} must be finite and nonnegative")
    digits = number.as_tuple()
    require(len(digits.digits) <= 50 and -50 <= digits.exponent <= 50 and number.adjusted() <= 50,
            f"{label} exceeds 50 coefficient digits or the supported exponent range -50..50")
    return Fraction(number)


def display(value):
    if value is None:
        return None
    with localcontext() as context:
        context.prec = PRECISION["significant_digits"]
        context.rounding = ROUND_HALF_EVEN
        result = Decimal(value.numerator) / Decimal(value.denominator)
        rendered = format(result, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return "0" if rendered in {"-0", ""} else rendered


def report_base(calculation, request, interpretation, equations):
    return {"calculation": calculation, "inputs": request, "interpretation": interpretation,
            "precision": PRECISION, "equations": equations}


def counts(value, label):
    fields(value, {"numerator", "denominator"}, label=label)
    numerator, denominator = value["numerator"], value["denominator"]
    require(type(numerator) is int and type(denominator) is int,
            f"{label} counts must be integers, not booleans or decimal strings")
    require(0 <= numerator <= denominator and denominator > 0,
            f"{label} requires 0 <= numerator <= denominator and denominator > 0")
    return Fraction(numerator, denominator)


def rates(request):
    fields(request, {"baseline", "candidate"})
    baseline, candidate = counts(request["baseline"], "baseline"), counts(request["candidate"], "candidate")
    result = report_base("rates", request,
                         "Descriptive comparison of the supplied counts only; no causal effect or statistical significance is established.",
                         {"rate": "numerator / denominator",
                          "difference_percentage_points": "100 * (candidate_rate - baseline_rate)",
                          "relative_change": "(candidate_rate - baseline_rate) / baseline_rate"})
    result.update(baseline=dict(request["baseline"], rate=display(baseline)),
                  candidate=dict(request["candidate"], rate=display(candidate)),
                  difference_percentage_points=display(100 * (candidate - baseline)),
                  relative_change=display((candidate - baseline) / baseline) if baseline else None,
                  relative_change_reason=None if baseline else "Baseline rate is zero; relative change is undefined.",
                  units={"rate": "ratio", "relative_change": "ratio", "difference_percentage_points": "percentage points"})
    return result


def period(value):
    require(value in ("month", "year"), "period must be month or year")
    return value


def economic_result(id, assumptions, fixed):
    volume, price, variable_unit, multiplier = (assumptions[key] for key in
                                               ("volume", "unit_price", "variable_cost_per_unit", "fixed_cost_multiplier"))
    revenue = volume * price
    variable = volume * variable_unit
    contribution = revenue - variable
    included_fixed = fixed * multiplier
    profit = contribution - included_fixed
    unit_contribution = price - variable_unit
    if unit_contribution <= 0:
        break_even = None
        if unit_contribution == 0 and included_fixed == 0:
            break_reason = "Unit contribution and included fixed costs are zero; every volume breaks even on these costs, so no unique threshold exists."
        else:
            break_reason = "Unit contribution is nonpositive; no positive volume covers the included fixed costs with a positive surplus."
    else:
        threshold = included_fixed / unit_contribution
        break_even = Fraction(-(-threshold.numerator // threshold.denominator))
        break_reason = "No included fixed costs; zero volume covers these costs." if included_fixed == 0 else None
    no_revenue = "Revenue is zero; a revenue-based margin is undefined." if revenue == 0 else None
    return {"id": id, "assumptions": {key: display(value) for key, value in assumptions.items()},
            "revenue": display(revenue), "variable_cost": display(variable),
            "contribution": display(contribution), "included_fixed_costs": display(included_fixed),
            "profit_after_included_fixed_costs": display(profit),
            "contribution_margin": display(contribution / revenue) if revenue else None,
            "contribution_margin_reason": no_revenue,
            "margin_after_included_fixed_costs": display(profit / revenue) if revenue else None,
            "margin_after_included_fixed_costs_reason": no_revenue,
            "break_even_volume": display(break_even), "break_even_volume_reason": break_reason}


def economics(request):
    numeric_fields = {"volume", "unit_price", "variable_cost_per_unit"}
    fields(request, numeric_fields | {"currency", "period", "fixed_costs", "scenarios"})
    currency, basis = text(request["currency"], "currency"), period(request["period"])
    assumptions = {key: decimal_input(request[key], key) for key in sorted(numeric_fields)}
    assumptions["fixed_cost_multiplier"] = Fraction(1)
    normalized, fixed, ids = [], Fraction(0), set()
    for cost in sequence(request["fixed_costs"], "fixed_costs"):
        fields(cost, {"id", "amount", "period"}, label="fixed cost")
        id = text(cost["id"], "fixed cost id")
        require(id not in ids, "duplicate fixed cost id")
        ids.add(id)
        amount, source_period = decimal_input(cost["amount"], "fixed cost amount"), period(cost["period"])
        converted = amount if source_period == basis else amount * (Fraction(12) if basis == "year" else Fraction(1, 12))
        fixed += converted
        normalized.append({"id": id, "source_amount": display(amount), "source_period": source_period,
                           "normalized_amount": display(converted), "normalized_period": basis})
    scenarios, ids = [], {"baseline"}
    for scenario in sequence(request["scenarios"], "scenarios", MAX_SCENARIOS):
        fields(scenario, {"id"}, numeric_fields | {"fixed_cost_multiplier"}, label="scenario")
        id = text(scenario["id"], "scenario id")
        require(id not in ids, "duplicate or reserved scenario id")
        ids.add(id)
        inherited = dict(assumptions)
        for key in scenario.keys() - {"id"}:
            inherited[key] = decimal_input(scenario[key], "scenario " + key)
        scenarios.append(economic_result(id, inherited, fixed))
    result = report_base("economics", request,
                         "Conditional arithmetic using only supplied assumptions and included costs; these are not verified market prices, a forecast, or a net-profit claim.",
                         {"revenue": "volume * unit_price", "variable_cost": "volume * variable_cost_per_unit",
                          "contribution": "revenue - variable_cost",
                          "included_fixed_costs": "sum(normalized_fixed_costs) * fixed_cost_multiplier",
                          "profit_after_included_fixed_costs": "contribution - included_fixed_costs",
                          "contribution_margin": "contribution / revenue",
                          "margin_after_included_fixed_costs": "profit_after_included_fixed_costs / revenue",
                          "break_even_volume": "ceil(included_fixed_costs / (unit_price - variable_cost_per_unit))",
                          "period_conversion": "annual fixed cost / 12 for month basis; monthly fixed cost * 12 for year basis"})
    result.update(units={"currency": currency, "period": basis, "volume": "units per " + basis,
                         "monetary_results": currency + " per " + basis, "unit_price_and_variable_cost": currency + " per unit",
                         "margins": "ratio", "break_even_volume": "whole units per " + basis},
                  normalized_fixed_costs=normalized, baseline=economic_result("baseline", assumptions, fixed), scenarios=scenarios)
    return result


def capacity(request):
    fields(request, {"unit", "capacity", "tasks", "requested"})
    unit, available = text(request["unit"], "unit"), decimal_input(request["capacity"], "capacity")
    tasks, efforts = {}, {}
    for task in sequence(request["tasks"], "tasks"):
        fields(task, {"id", "effort", "depends_on"}, label="task")
        id = text(task["id"], "task id")
        require(id not in tasks, "duplicate task id")
        unique_ids(task["depends_on"], "dependencies")
        tasks[id] = task
        efforts[id] = decimal_input(task["effort"], "task effort")
    requested = sequence(request["requested"], "requested", nonempty=True)
    unique_ids(requested, "requested")
    require(all(id in tasks for id in requested), "requested task is unknown")
    remaining = {id: len(task["depends_on"]) for id, task in tasks.items()}
    dependents = {id: [] for id in tasks}
    for id, task in tasks.items():
        for dependency in task["depends_on"]:
            require(dependency in tasks, "task dependency is unknown")
            dependents[dependency].append(id)
    # Validate the entire graph, including tasks outside the requested closure.
    ready, visited = deque(id for id, count in remaining.items() if count == 0), 0
    while ready:
        visited += 1
        for dependent in dependents[ready.popleft()]:
            remaining[dependent] -= 1
            if remaining[dependent] == 0:
                ready.append(dependent)
    require(visited == len(tasks), "task dependency graph contains a cycle")
    included, pending = set(), list(requested)
    while pending:
        id = pending.pop()
        if id not in included:
            included.add(id)
            pending.extend(tasks[id]["depends_on"])
    total = sum((efforts[id] for id in included), Fraction(0))
    requested_ids = set(requested)
    result = report_base("capacity", request,
                         "Aggregate effort versus supplied capacity in one unit; this is not calendar scheduling, resource compatibility, or a priority score.",
                         {"total_effort": "sum(effort of unique requested tasks and their transitive dependencies)",
                          "shortfall": "max(total_effort - capacity, 0)", "feasible": "total_effort <= capacity"})
    result.update(unit=unit, capacity=display(available), requested=requested,
                  required_dependencies=[id for id in tasks if id in included and id not in requested_ids],
                  included=[dict(tasks[id], effort=display(efforts[id])) for id in tasks if id in included],
                  total_effort=display(total), feasible=total <= available, shortfall=display(max(total - available, Fraction(0))))
    return result


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def parse_integer(raw):
    require(len(raw.lstrip("-")) <= 50, "integer input exceeds 50 digits")
    return int(raw)


def reject_number(raw):
    raise ValueError("JSON floating-point and non-finite numbers are not supported; use finite decimal strings")


def read_request(path):
    require(stat.S_ISREG(path.stat().st_mode), "input must be a regular file")
    with path.open("rb") as source:
        require(stat.S_ISREG(os.fstat(source.fileno()).st_mode), "input must be a regular file")
        content = source.read(INPUT_LIMIT + 1)
    require(len(content) <= INPUT_LIMIT, "input exceeds 1 MiB")
    return json.loads(content.decode("utf-8"), object_pairs_hook=object_pairs,
                      parse_int=parse_integer, parse_float=reject_number, parse_constant=reject_number)


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def main():
    parser = JsonArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("rates", "economics", "capacity"))
    parser.add_argument("--input", required=True)
    try:
        args = parser.parse_args()
        result = {"rates": rates, "economics": economics, "capacity": capacity}[args.command](read_request(Path(args.input)))
        output = json.dumps(result, ensure_ascii=True, allow_nan=False)
        require(len(output.encode("utf-8")) <= OUTPUT_LIMIT, "report exceeds 8 MiB")
        print(output)
        return 0
    except (OSError, ValueError, RecursionError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
