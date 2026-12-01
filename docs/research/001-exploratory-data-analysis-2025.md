# Exploratory Data Analysis — NYC Yellow Taxi, 2025

## Objective

Investigate the suitability of NYC TLC trip records for zone-level hourly pickup forecasting and establish evidence-based preprocessing policies.

## Methodology

Monthly Parquet datasets were examined using DuckDB, pandas and exploratory Python notebooks.

The investigation covered dataset structure, missingness, temporal integrity, geographical integrity, transaction reconciliation and spatial aggregation.

## Dataset Overview

| Metric | Value |
|---|---:|
| Reporting period | January–December 2025 |
| Monthly datasets | 12 |
| Raw records | 48,722,602 |
| Mapped taxi zones | 263 |
| Temporally eligible records | 48,722,388 |
| Geographically and temporally eligible records | 48,619,345 |

## Key Findings

### Systematic Data Quality Issues

Missing metadata and anomalous trip attributes do not necessarily invalidate a recorded pickup.

Preprocessing should therefore be determined by the forecasting objective rather than indiscriminate removal of anomalous records.

### Transaction Reconciliation

The initial investigation identified 713,124 candidate reversal pairs.

Strict financial and metadata validation retained 685,815 candidates.

A systematic CBD congestion fee discrepancy of $0.75 was identified in 23,452 pairs, predominantly in January.

Financial cancellation does not independently establish physical trip occurrence. Reconciliation will therefore be evaluated as an experimental preprocessing variant.

### Geographical Integrity

All observed pickup and drop-off identifiers were recognized by the taxi zone lookup.

103,043 records contained special pickup location codes.

An additional 268,614 records had mapped pickup locations but special drop-off locations. These records remain useful for pickup forecasting.

### Temporal Integrity

214 records contained pickup timestamps outside their source reporting periods.

The spring daylight saving transition produced one nonexistent local hourly label.

The ambiguous autumn hour contained 11,687 recorded pickups. The two physical hours cannot be reliably reconstructed from the available timezone-naive timestamps.

A regular UTC modelling representation with explicit missing-target handling was selected.

### Zone-Hour Aggregation

| Metric | Value |
|---|---:|
| Eligible records | 48,619,345 |
| Aggregated pickup count | 48,619,345 |
| Observed zone-hour combinations | 1,415,012 |
| Complete local grid | 2,303,617 |
| Unobserved combinations | 888,605 |
| Sparsity | 38.5743% |
| Aggregation count discrepancy | 0 |

Aggregation preserved the eligible record count and produced unique zone-hour keys.

Three mapped zones had no recorded pickups during the eligible reporting period.

The substantial variation in activity across zones motivates coverage-aware zero filling and evaluation metrics suitable for sparse count data.

## Implications for Forecasting

- Preserve an unreconciled baseline.
- Evaluate conservative reconciliation separately.
- Avoid leakage from future trip attributes.
- Distinguish zero recorded activity from unavailable targets.
- Use chronological evaluation.
- Determine zone eligibility using training-period information.
- Avoid relying exclusively on percentage-based error metrics.

## Limitations

The dataset measures recorded trips rather than total passenger demand.

Source reporting completeness cannot be independently established for every zone-hour combination.

Financial reversal candidates lack confirmed transaction linkage.

Timezone-naive timestamps prevent reliable autumn DST disambiguation.

The investigation covers one reporting year and does not establish generalization across years.

## Reproducibility

Supporting analysis is available in:

- `notebooks/01_data_exploration.ipynb`
- `scripts/profile_data.py`
- `scripts/batch_profile.py`
- `scripts/analyze_sensitivity.py`
- `scripts/analyze_reversals.py`

Methodological decisions are documented in `docs/decisions/`.

The initial implementation requirements are defined in `docs/preprocessing-specification.md`.
