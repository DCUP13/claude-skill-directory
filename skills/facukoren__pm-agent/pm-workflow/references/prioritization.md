# Prioritization, roadmaps and capacity

Use for choosing investments, ordering work, backlog cuts and roadmaps. A ranking supports a decision; it is not proof of value or permission to commit resources.

## Establish a comparable decision

Name the objective, segment, planning horizon, actual capacity and unit of effort. Separate fixed obligations, deadlines, technical dependencies and severe downside from discretionary ranking. Verify a claimed contractual obligation against the available evidence; record its minimum scope, owner and consequence. Do not encode obligations as enormous numeric scores.

For each realistic option capture the outcome, evidence, impact/effort range, uncertainty, dependencies, cost of delay, ongoing operating cost and displaced work. Include not doing it or reducing scope. Missing inputs remain unknown. Compare alternatives on the same population, period and units.

Use the lightest method that resolves the decision:

- Dependencies, risk, value and explicit tradeoffs often suffice for sequencing one feature.
- RICE can compare opportunities when reach, impact, confidence and effort have credible definitions and sources. Confidence is a calibrated judgment about evidence, not a decorative percentage. Define scales and normalization before computing.
- Cost of delay helps when a deadline changes value; distinguish recoverable deferral from permanently lost value.
- Assumption mapping helps decide what to learn first; consider impact if false, evidence, reversibility and cost of learning.
- MoSCoW communicates scope. MUST means a necessary condition for the selected release/outcome, not an arbitrary percentage of all requirements.

Do not compute precision from invented inputs or combine ordinal scales as though their distances were measured. Running several frameworks over the same assumptions does not provide independent confirmation.

## Sensitivity and feasible sequencing

Vary the weakest material input through a plausible range and show whether the inclusion decision changes. If two options switch order, report the fragile ranking and the information that would resolve it. If the order is stable, avoid unnecessary analysis.

Build a capacity-feasible sequence: effort per person/role, availability, dependencies, review windows, integration and contingency. Calendar duration and engineer-weeks are different. Do not assume a task can be divided across people without coordination cost or technical confirmation. Reserve capacity according to uncertainty and failure cost, not a universal percentage.

Use [verifiable calculations](calculations.md) to check transitive prerequisites, shared dependencies and aggregate capacity without double counting. It does not check a calendar or choose priorities. For stopping or retiring an initiative, [retain obligations and outcome history](experiment-loop.md) before reclaiming its capacity.

Place risk-reducing work early where it informs subsequent commitment. Product, adoption, commercial and operational unknowns matter as well as technical risk. A compliance deadline or incident can take precedence over exploratory work. A new urgent item must displace, shrink or defer another item, or come with approved extra capacity.

## Roadmap contract

Distinguish an outcome roadmap from release commitments. For each meaningful bet record the problem/segment, intended behavior and metric, evidence, confidence, owner, rough capacity, dependencies, learning milestone and review condition. Use Now/Next/Later or dates as the decision requires. Label forecast, target and external commitment distinctly; do not turn an uncertain estimate into a promise.

Cut MVP around the smallest useful end-to-end outcome with necessary reliability and measurement. For greenfield implementation, establish a walking skeleton before dependent features. Include adoption/support work and a postlaunch review; shipping a feature does not prove the outcome. Communicate exclusions and consequences to affected teams in the requested draft format.
