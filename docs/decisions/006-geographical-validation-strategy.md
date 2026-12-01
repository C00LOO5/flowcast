# ADR 006: Geographical Validation Strategy

**Status:** Accepted
**Date:** 2026-12-01

## Context

FlowCast uses taxi-zone identifiers to construct spatially aggregated pickup forecasting targets.

The 2025 dataset contains 48,722,602 raw records. Geographical validation against the NYC TLC taxi zone lookup identified:

- 265 unique location identifiers.
- 263 regular mapped location identifiers.
- Two special location codes (264 and 265).
- 103,043 records with special pickup locations.
- 268,614 records with mapped pickup locations but special drop-off locations.
- No missing or unrecognized pickup or drop-off identifiers.

## Alternatives Considered

- Retain all recognized location identifiers as forecasting zones.
- Require both pickup and drop-off locations to be mapped.
- Require a mapped pickup location while retaining special drop-off locations.

## Decision

Require a recognized, mapped pickup location for inclusion in the primary zone-level forecasting target.

Exclude location IDs 264 (Unknown) and 265 (Outside of NYC) from the zone-level forecasting target while preserving their records in the raw dataset and quality reports.

Retain records with mapped pickup locations and special drop-off locations.

Quarantine records with missing or unrecognized pickup identifiers.

Retain Newark Airport (LocationID 1) as a recognized location within the analytical scope.

## Rationale

Pickup forecasting requires a geographically identifiable origin but does not require a geographically identifiable destination.

Requiring both locations to be mapped would unnecessarily exclude 268,614 additional records.

The selected strategy preserves approximately 99.79% of raw observations before other preprocessing rules are applied.

## Consequences

- Special location codes will not become independent geographical forecasting zones.
- Excluded records remain available for auditing.
- Drop-off quality indicators should be retained for downstream analysis.
- The forecasting scope includes recognized TLC locations outside NYC, such as Newark Airport.
- Lookup validation must prevent duplicate identifiers from multiplying records during joins.

## Limitations

The current investigation validates location identifiers against the taxi zone lookup. It does not independently verify polygon geometries, spatial boundaries or the accuracy of individual trip locations.

## Reconsideration

Revisit this strategy if FlowCast expands to origin-destination forecasting, introduces alternative geographical boundaries or receives improved location information.
