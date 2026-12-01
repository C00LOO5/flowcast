# ADR 014: Temporal forecasting protocol and baseline registry

**Status:** Accepted owner methodology; concrete M03.1 protocol pending milestone review.
**Date:** 2026-12-01

## Context

Recorded hourly counts support retrospective zone forecasting but do not establish timely operational availability. DST ambiguity, missing targets and validation-based choices require explicit information boundaries.

## Decision

Use origin as the latest completed hourly interval label, issuance at its completion, and targets at origin plus 1, 3, 6 or 24 elapsed UTC hours. Horizon 1 is primary. Assume timely historical observations, disclose monthly publication limitations and prior full-year EDA exposure.

Assign samples by target timestamp to local January-August training, September-October validation and November-December test, using converted UTC boundaries. Rolling observations may update history/state only after completion. Training-fitted means remain fixed; validation selects configuration; test targets never fit parameters or select models. Restrict validation/test origins to at least split-start minus one hour so training fits/validation choices exist by issuance. Report first `h-1` target-hour exclusions per split/horizon explicitly.

Implement B00 zero, B01 zone mean, B02 latest available persistence, B03 exact 24h seasonal naive, B04 exact 168h seasonal naive, B05 zone/local weekday-hour mean and B06 SES. Persistence searches backward to dataset start and records age. SES starts at the first available training value and holds state on missing hours. Select one global alpha from `{0.1, 0.3, 0.5, 0.7, 0.9, 1.0}` by primary baseline-input validation MAE, ties choosing the smaller alpha. No final parameter refit in the initial benchmark. Replay test state causally with frozen alpha.

Preserve missing UTC rows and never impute unavailable observations as zero. Expected missing native history falls back to training weekday/hour mean, then training zone mean, then explicit unavailability. B05 tries B01 only; B01 terminates without recursion. Unexpected failures remain failures. Record native/final availability and fallback identity. The [specification](../forecasting-specification.md) defines exact formulas and boundary semantics.

## Alternatives

Random splits; assignment by origin; UTC lags treated as local calendar matching; future-informed filling; refitting on evaluation labels; per-zone/broad parameter searches; and silent recursive fallbacks.

## Rationale

The protocol separates observation updates from learning and preserves elapsed-time horizons. Boundary exclusions prevent fitted statistics or validation-selected parameters from being used before availability. Simple deterministic baselines establish interpretable comparisons.

## Consequences

The first 0, 2, 5 and 23 target hours of validation/test are structurally excluded at the respective horizons. History/state can change during evaluation while learned parameters remain fixed. Sparse and constant zones stay represented. Final refitting needs a separately approved frozen protocol.

## Limitations

Timely observations are assumed, coverage is a proxy, and ambiguous fall targets cannot be recovered. The year provides limited seasonal history; test months were included in prior EDA. Selected validation scores are not unbiased final estimates.
