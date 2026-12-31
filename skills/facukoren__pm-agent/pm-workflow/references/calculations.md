# Verifiable calculations

Use the standard-library [numeric helper](../scripts/pm_numbers.py) for material rates, unit economics or capacity calculations when Python is available. For a small request, compute inline or use a temporary input; do not create a product workflow just to calculate a ratio. Always check the supplied units, scope and missing costs before interpreting a correct equation.

```text
python <skill-dir>/scripts/pm_numbers.py rates --input rates.json
python <skill-dir>/scripts/pm_numbers.py economics --input economics.json
python <skill-dir>/scripts/pm_numbers.py capacity --input capacity.json
```

All commands read inputs and print JSON. They never write project files. Invalid inputs exit 2 with a JSON error. A successful calculation establishes arithmetic under supplied assumptions, not evidence quality or permission to act.

## Rates

```json
{"baseline":{"numerator":26,"denominator":100},"candidate":{"numerator":30,"denominator":100}}
```

The result includes both raw counts, rates as ratios, `difference_percentage_points: "4"` and `relative_change: "0.153846…"` (approximately 15.38%). Relative change is null with an explanation for a zero baseline. Counts are nonnegative integers, denominators positive, numerators no greater than denominators. The helper performs no significance test or causal inference. Different populations, repeated entities or invalid instrumentation remain a PM/data-validity problem.

## Economics and scenarios

```json
{
  "currency":"USD", "period":"month", "volume":"120",
  "unit_price":"100", "variable_cost_per_unit":"20",
  "fixed_costs":[{"id":"operations","amount":"132000","period":"year"}],
  "scenarios":[{"id":"lower-volume","volume":"90"}]
}
```

Here annual price 1,200 per account has **already been converted** to monthly unit price 100; `period` defines the volume and unit-price basis. Only fixed-cost periods are automatically converted. Do not enter an annual price into a monthly model without conversion. Cash collections and accrual revenue are different; this helper does not model deferred revenue or cash timing.

The baseline yields monthly revenue 12,000, variable costs 2,400, contribution 9,600 (80%), included fixed costs 11,000, profit after those fixed costs −1,400 and break-even volume 138 whole units. Contribution is before fixed costs. The after-fixed result is not company net profit. Zero revenue makes margins undefined; nonpositive unit contribution has no positive profitable break-even threshold.

Required fields are those in the example; empty fixed-cost/scenario lists are allowed. Each named scenario inherits baseline inputs and may change `volume`, `unit_price`, `variable_cost_per_unit` or `fixed_cost_multiplier`. Outputs expose the inherited assumptions and normalized fixed costs. Supply plausible downside/base/upside assumptions and identify where a recommendation reverses; no demand curve is inferred from a price edit.

Numeric inputs are integers or decimal strings, never JSON floats or booleans. Calculations use exact rational values after bounded Decimal validation; output decimal strings display up to 50 significant digits, round-half-even. This avoids a period-conversion rounding error changing a whole-unit break-even threshold. Currency is a label, not an exchange-rate conversion. All costs must already use the same currency.

## Capacity and dependencies

```json
{
  "unit":"engineer-weeks", "capacity":"6",
  "tasks":[
    {"id":"shared","effort":"1","depends_on":[]},
    {"id":"obligation","effort":"2","depends_on":["shared"]},
    {"id":"pilot","effort":"3","depends_on":["shared"]}
  ],
  "requested":["obligation","pilot"]
}
```

The shared prerequisite counts once: six engineer-weeks, feasible on aggregate capacity. The result distinguishes requested work from required dependencies and reports any shortfall. Unknown IDs, duplicate IDs and cycles anywhere in the supplied graph are errors.

Include contractual/operational minimum scope, integration and review effort in the task list. The tool does not infer obligations from labels, assign resources, parallelize work, estimate dates, reserve contingency or choose priorities. Check actual roles, availability, dependencies and timing before making a calendar commitment. A valid capacity total can still describe an impossible schedule.
