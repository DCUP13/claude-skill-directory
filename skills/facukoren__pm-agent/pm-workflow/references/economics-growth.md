# Economics, pricing, growth and go-to-market

Use for viability, pricing/packaging, growth investments and launch positioning. Optimize value delivered and sustainable economics, not acquisition volume in isolation.

## Model with units and segments

State the entity, currency, period and included costs before calculating. Reconcile segment totals to the whole. Use ranges/scenarios for uncertain behavior; do not silently assume a price increase leaves conversion, churn and usage unchanged.

Use [verifiable calculations](calculations.md) for period-normalized fixed costs, contribution, profit after included fixed costs, break-even and scenario arithmetic. Keep contribution before fixed costs distinct from the after-fixed result. The tool checks equations, not the credibility of prices or demand assumptions.

- Recurring revenue = paying accounts × revenue per account in the same period; separate recurring from one-time revenue.
- Contribution = revenue − the variable costs included in the model. Contribution margin = contribution / revenue, when revenue is positive. State the cost definition. Contribution is not net profit; distinguish fixed costs, cash flow and accounting gross margin.
- Simple CAC payback = fully loaded acquisition cost per account / monthly contribution per acquired account. If contribution is zero or negative there is no finite positive payback under those assumptions. A simple ratio ignores churn and cash timing; say so.
- Starting-cohort NRR = (starting recurring revenue − churn − contraction + expansion) / starting recurring revenue. Exclude new customers from that numerator.
- Contribution-based LTV ≈ monthly contribution / monthly account churn is only a rough steady-state model. It assumes stable churn/contribution, compatible account weighting and no expansion or discounting. Short observation windows, changing cohorts and concentrated risk often require cohort cash-flow scenarios instead.

Keep costs of implementation, ongoing support, migration and adoption visible. For AI or usage-heavy products include retries, retrieval, tools, storage/observability, fallback and human review. Use cost per successfully resolved job as well as cost per invocation. A profitable average can conceal an unsustainable segment.

## Pricing decisions

Separate value metric, billing metric, package boundaries, price, discounts and migration policy. Consider buyer comprehension, budget predictability, incentives, procurement friction, cannibalization and cost to serve. A willingness-to-pay interview generates a hypothesis; it does not demonstrate purchase behavior.

Compare downside/base/upside using explicitly assumed adoption, conversion, churn, expansion, usage and costs. Identify the break-even condition and the input that reverses the recommendation. Test with a bounded offer or pilot whose success and harm limits are explicit. Respect existing contract/renewal constraints and approved communications. Pricing recommendations are drafts until authorized; do not apply changes to customers from a research task.

## Growth and go-to-market

Locate the constraint in acquisition → activation → retention → monetization → referral for the relevant segment. Define the value moment using evidence and examine retention by acquisition cohort before scaling spend. Diagnose a funnel bottleneck in context: a large drop can be intentional filtering rather than a problem to remove.

For a growth experiment, connect mechanism, segment, acquisition cost, retained value and guardrails; use [metrics and experiments](metrics-experiments.md) for causal claims. Include sales cycle and time-to-payback in the investment horizon.

For go-to-market, articulate target buyer/user, buying trigger, alternative, differentiated promise and evidence supporting that promise. Select channels based on how this buyer discovers and buys. A launch plan includes readiness, packaging/billing, enablement, support, migration, adoption owner, success measurement and rollback/communication conditions. Separate a shipped capability from an unverified marketing claim.
