# ADR 004: Objective-Aware Data Cleaning

**Status:** Accepted
**Date:** 2026-12-01

## Context

Exploratory analysis of the 2025 NYC Yellow Taxi dataset revealed systematic missingness, financial anomalies, zero-duration records and other irregularities.

The data quality sensitivity experiment demonstrated that conventional strict cleaning could remove approximately 27.48% of baseline records, with unequal effects across geographical zones, hours and months.

## Alternatives Considered

- Remove all records containing missing or anomalous attributes.
- Retain all records without quality assessment.
- Apply objective-specific validation and retain quality indicators.

## Decision

Adopt objective-aware preprocessing.

Records will not be excluded solely because nonessential attributes are missing or anomalous. Exclusion rules must be justified by their relevance to the forecasting target and supported by empirical analysis.

Raw data will remain unchanged. Quality indicators and exclusion reasons should be preserved during preprocessing.

## Rationale

Aggressive cleaning can introduce systematic selection bias and distort the spatial and temporal distribution of recorded pickups.

Attributes required for pickup forecasting differ from those required for fare prediction or trip-duration modelling.

## Consequences

- Some anomalous records may remain in analytical datasets.
- Quality indicators and explicit preprocessing policies are necessary.
- Financial reversals, geographical validity and temporal ambiguity require separate investigation.
- Different downstream tasks may require different cleaning policies.

## Reconsideration

Revisit individual cleaning rules when stronger evidence, external validation or forecasting experiments demonstrate that alternative policies produce more reliable targets.
