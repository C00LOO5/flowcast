# ADR 008: Zone-Hour Aggregation and Missing Observation Strategy

**Status:** Accepted
**Date:** 2026-12-01

## Context

FlowCast forecasts recorded taxi pickups at hourly and geographical resolutions.

Exploratory aggregation of the eligible 2025 dataset produced:

- 48,619,345 eligible trip records.
- 263 mapped geographical zones.
- 8,759 valid local hourly labels.
- 1,415,012 observed zone-hour combinations.
- 2,303,617 possible local zone-hour combinations.
- 888,605 unobserved combinations (38.5743%).
- Three mapped zones without recorded pickups.

Aggregation preserved the total eligible record count and produced unique zone-hour keys.

## Alternatives Considered

- Retain only observed zone-hour combinations.
- Construct a complete grid and replace every missing observation with zero.
- Construct a complete grid with coverage-aware zero filling and explicit unavailable-target indicators.

## Decision

Construct a complete zone-hour grid using mapped geographical identifiers and the appropriate temporal calendar.

For intervals with adequate source-data coverage, the absence of an eligible pickup record will be represented as zero recorded pickups.

Intervals with unavailable source data or unresolved temporal ambiguity will retain missing targets rather than being assigned zero.

Preserve all mapped zones in the analytical dataset, including zones without recorded activity.

Determine modelling eligibility using training-period information rather than activity measured across the complete evaluation period.

## Rationale

Retaining only observed combinations introduces selection bias by omitting periods without recorded pickups.

A complete grid supports consistent lag features, rolling statistics, forecasting horizons and spatial comparisons.

Distinguishing zero recorded activity from unavailable observations prevents artificial demand values from entering training and evaluation.

## Validation Requirements

- Aggregated pickup counts must equal eligible source record counts.
- Zone-hour keys must be unique.
- Grid dimensions must match the geographical and temporal scope.
- Pickup counts must be nonnegative integers when available.
- Unavailable targets must remain distinguishable from zero counts.
- Daylight saving transitions must follow ADR 007.

## Consequences

- The modelling dataset contains substantial zero-valued observations.
- Percentage-based evaluation metrics require careful handling.
- Source coverage indicators and missing-target masks are required.
- Sparse zones may require different forecasting approaches.
- Modelling eligibility must be determined without evaluation-period leakage.

## Limitations

The presence of monthly source files does not independently establish complete reporting coverage for every zone and hour.

Zero recorded pickups do not necessarily imply zero actual passenger demand.

## Reconsideration

Revisit this strategy if source coverage information, geographical definitions or forecasting objectives change.
