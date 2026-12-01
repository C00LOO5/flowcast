# ADR 002: Forecasting Target Definition

**Status:** Accepted
**Date:** 2026-12-01

## Context

FlowCast aims to forecast urban taxi activity using publicly available NYC TLC trip records. The dataset contains recorded trips but does not directly capture unsuccessful ride requests, waiting passengers or unmet demand.

## Alternatives Considered

- Forecast total passenger demand.
- Forecast citywide recorded trip counts.
- Forecast hourly recorded pickup counts for individual taxi zones.

## Decision

Use hourly recorded pickup counts at the taxi-zone level as the primary forecasting target.

Recorded pickups will be treated as a proxy for fulfilled taxi demand, rather than a direct measurement of total passenger demand.

## Rationale

Zone-level forecasting supports spatial analysis, localized forecasting and future fleet allocation experiments. Hourly aggregation provides useful temporal resolution without requiring individual trip prediction.

## Consequences

- Unmet passenger demand cannot be directly estimated from the current dataset.
- Reporting anomalies may affect the forecasting target.
- Fleet allocation experiments must be described as simulations.
- Forecasting features must respect information availability at prediction time.

## Reconsideration

Revisit this decision if reliable ride-request, vehicle availability or unmet-demand data becomes available.
