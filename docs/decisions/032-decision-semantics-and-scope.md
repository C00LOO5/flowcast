# ADR 032: Independent hourly capacity allocation and exact marginal optimization

**Date:** 2026-12-06. **Status:** Owner-approved abstraction/constraints; M07.1 records
the exact-algorithm proof for owner acceptance. Only Checkpoint A documentation authorized.

## Context

Accepted FlowCast forecasts recorded fulfilled pickups. Available data does not establish
latent demand, available fleet supply, driver behavior or repositioning travel times.
Phase07 needs a meaningful constrained decision problem without invented physical realism.

## Decision

Use independent hourly integer service-capacity allocation for all263 mapped zones,
including Newark. Capacity is exogenously renewed; one unit serves at most one historical
pickup proxy. Begin every epoch from saved model-version B01 Hamilton reference b.
Use C=floor(0.75*M+0.5), R=floor(0.25*C), lambda=0.10 with exact rounding/input contracts
in the [optimization specification](../decision-optimization-specification.md).

Maximize sum(s)-lambda*sum(a)/2 with integer x, conservation, s<=d/x and absolute deviation
budget2R. Recompute actual A=sum(abs(x-b))/2 and realized service/utility independently.
Choose maximum exact primary F, minimum actual A, then fixed zone-ID marginal-stream ties.
The specification proves ordered recipient gains/donor losses with strictly positive
net exchanges attain a global upper bound and never reverse or overlap donor/recipient
zones. This exactness is limited to the approved concave separable objective/constraints.
Canonical arithmetic uses exact binary-rational forecast values and decimal-rational
scenario parameters. Keep SciPy MILP as an independent numerical reference.

## Alternatives

Spatial transportation/minimum-cost flow would need explicit synthetic movement graph,
costs and delays. Rolling horizon would additionally need resource availability dynamics
and intermediate forecast trajectories. A generic greedy claim without proof could fail
under other constraints. Treating pickup counts as vehicle requirements is unsupported.

## Rationale

The smallest abstraction supports constrained optimization and controlled forecasting/
quantile comparisons. A proof-backed specialized algorithm gives deterministic canonical
allocations and avoids thousands of redundant MILP solves. Physical claims remain bounded.

## Consequences

P04 marginal exchange and P06 ML03 optimization become logical aliases; the reduced
physical matrix needs owner approval before final experiments. Independent enumeration,
MILP/LP and numerical/tie verification remain mandatory later. No runtime implementation
or solver experiment is authorized now. Scenario expansion requires an explicit contract.

## Limitations

No vehicle, routing, travel delay, passenger carryover, latent demand or causal operational
benefit. Geographical shapes are display artifacts, not movement feasibility. Mathematical
proof is not implementation correctness or measured resource feasibility. Exact arithmetic
cost and all future implementation gates remain unmeasured/pending.
