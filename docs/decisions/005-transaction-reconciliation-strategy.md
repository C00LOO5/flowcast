# ADR 005: Transaction Reconciliation Strategy

**Status:** Accepted
**Date:** 2026-12-01

## Context

Exploratory analysis of the 2025 NYC Yellow Taxi dataset identified 713,124 candidate financial reversal pairs.

Further validation produced the following results:

| Policy | Candidate pairs |
|---|---:|
| R0: Fare and total cancellation | 713,124 |
| R1: Complete financial cancellation | 689,650 |
| R2: R1 with matching passenger count | 689,649 |
| R3: R2 with matching payment type | 685,815 |

Financial component validation identified 23,452 CBD congestion fee discrepancies, each with a net value of $0.75. These discrepancies were concentrated in January 2025.

The source dataset does not provide explicit transaction reversal linkage or unique trip identifiers.

## Alternatives Considered

- Retain all records as independent pickup observations.
- Exclude all negative-fare records.
- Reconcile candidates using the original matching criteria.
- Reconcile candidates using strict financial and metadata validation.

## Decision

Maintain an unreconciled primary forecasting baseline and implement R3 as a configurable experimental reconciliation policy.

An R3 candidate group must:

- Belong to the same source reporting period.
- Share vendor ID, pickup timestamp, drop-off timestamp, pickup location, drop-off location and recorded trip distance.
- Contain exactly two records with opposite fare signs.
- Have non-null values for all ten validated financial fields.
- Exhibit cancellation of each financial field within an absolute tolerance of $0.01, exclusive.
- Have identical, non-null passenger counts.
- Have identical, non-null payment types.

For the reconciled variant, retain the positive-fare record and exclude the corresponding negative-fare record from pickup aggregation.

Preserve unmatched and rejected candidates, together with relevant quality indicators.

Do not modify raw records or correct anomalous financial values.

## Rationale

Strict matching reduces the risk of incorrectly combining unrelated observations.

Maintaining both forecasting variants allows the effect of transaction reconciliation to be evaluated empirically without assuming that financial cancellation proves physical trip occurrence.

## Consequences

- Separate unreconciled and reconciled datasets must be reproducible.
- Reconciliation decisions require traceable exclusion reasons.
- Candidate counts must be recalculated after applying geographical eligibility rules.
- Forecasting comparisons must use a consistent evaluation target.
- Financial discrepancies will remain documented rather than artificially corrected.

## Limitations

Exact matching may miss corrections involving changed attributes.

Cross-file reversals are not detected.

Even strictly validated pairs do not establish whether the underlying physical journey occurred.

The cause of the systematic CBD congestion fee discrepancy remains unverified.

## Reconsideration

Revisit this strategy if reliable transaction identifiers, authoritative reporting documentation or independent trip-level validation becomes available.
