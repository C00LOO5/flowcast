# FlowCast — Preprocessing Specification

**Version:** 0.2

The owner-approved operational source coverage rule is recorded in ADR 010. Use at least one eligible unreconciled citywide pickup in an existing local hour as the initial observation proxy. Zero-fill absent mapped zone-hours only within observed hours. Preserve unavailable targets for hours with no eligible citywide pickups. Share the mask across baseline and R3. This proxy does not establish independently verified completeness. Report hourly volumes and suspicious gaps for review.
**Status:** Implemented locally. Cross-platform final acceptance pending.
**Scope:** NYC Yellow Taxi trip records, 2025

## 1. Objective

Transform raw monthly trip records into reproducible, validated zone-hour pickup datasets suitable for time-series forecasting.

Recorded pickups are a proxy for fulfilled taxi demand, not total passenger demand.

## 2. Input Data

- Monthly NYC TLC Yellow Taxi Parquet datasets.
- Official taxi zone lookup.
- Source reporting period derived from dataset filenames.

Raw datasets must remain unchanged.

## 3. Processing Stages

### 3.1 Input Validation

Validate file readability, required columns, data types and nonempty datasets.

Validate uniqueness and completeness of taxi zone identifiers.

### 3.2 Temporal Eligibility

- Require a non-null pickup timestamp.
- Require the pickup timestamp to belong to its source reporting month.
- Record out-of-period observations in quality reports.
- Preserve original local timestamps.

### 3.3 Geographical Eligibility

- Require a recognized, mapped pickup location.
- Exclude special pickup identifiers 264 and 265.
- Quarantine missing or unrecognized pickup identifiers.
- Retain mapped pickups with special drop-off locations.
- Retain Newark Airport as a mapped location.

### 3.4 Record-Level Quality Indicators

Identify and report:

- Missing nonessential metadata.
- Negative and zero trip durations.
- Negative and zero trip distances.
- Negative financial amounts.
- Exact duplicate records.
- Candidate transaction reversals.

These indicators must not automatically trigger exclusion unless required by an explicit preprocessing policy.

### 3.5 Transaction Reconciliation

Support two dataset variants:

- Unreconciled baseline.
- R3 reconciled experimental variant.

Apply reconciliation according to ADR 005. Preserve exclusion reasons and candidate counts.

### 3.6 Hourly Aggregation

Aggregate eligible records by pickup location and local pickup hour.

Validate record conservation and uniqueness of aggregation keys.

### 3.7 Analytical Grid

Construct the complete grid of mapped zones and valid local hourly labels.

Represent absent eligible pickups as zero recorded pickups when source coverage is considered adequate.

Preserve unavailable observations as missing targets.

### 3.8 Modelling Time Axis

Construct a regular UTC hourly calendar covering the local reporting period.

Derive local calendar features using America/New_York.

Preserve the combined autumn DST hour for local analysis but mark its two corresponding UTC targets as unavailable.

Do not create a nonexistent spring local hour.

## 4. Output Schema

The initial aggregated dataset should contain:

| Field | Description |
|---|---|
| timestamp_utc | UTC hourly interval |
| timestamp_local | Corresponding local timestamp |
| zone_id | Mapped taxi zone identifier |
| pickup_count | Recorded pickup count, nullable |
| target_available | Whether the target can be used |
| dst_ambiguous | Autumn DST ambiguity indicator |
| source_coverage_available | Source coverage indicator |
| reconciliation_policy | Applied reconciliation policy |

The exact physical schema may evolve during implementation.

## 5. Validation Requirements

- Raw datasets remain unchanged.
- Exclusion counts reconcile with input counts.
- Aggregation preserves eligible record counts.
- Zone-hour keys are unique.
- Available pickup counts are nonnegative integers.
- Grid dimensions match temporal and geographical scope.
- Unavailable targets remain distinguishable from zero counts.
- Repeated executions produce equivalent results for identical inputs and configurations.

## 6. Expected Baseline Dimensions

For the 2025 dataset:

- Mapped zones: 263.
- Valid local hourly labels: 8,759.
- Local analytical grid: 2,303,617 rows.
- UTC elapsed-hour intervals: 8,760.
- UTC modelling grid: 2,303,880 rows.
- DST-ambiguous UTC zone-hour targets: 526.

Additional unavailable targets may arise from source coverage issues.

## 7. Related Decisions

- ADR 002: Forecasting Target Definition
- ADR 003: Raw Data Ingestion Strategy
- ADR 004: Objective-Aware Data Cleaning
- ADR 005: Transaction Reconciliation Strategy
- ADR 006: Geographical Validation Strategy
- ADR 007: Temporal Representation Strategy
- ADR 008: Zone-Hour Aggregation Strategy

## 8. Implemented physical outputs

Each immutable destination contains baseline/YYYY-MM/local.parquet and utc.parquet, corresponding R3 partitions, audit/YYYY-MM reports, and manifest.json. The CLI can select both policies or either policy. Coverage always uses baseline eligibility.

Local Parquet contains timestamp_local as timezone-naive microsecond timestamp, zone_id as integer, nullable pickup_count as int64, Boolean target_available, dst_ambiguous and source_coverage_available, and string reconciliation_policy. UTC Parquet adds timestamp_utc as a UTC microsecond timestamp. Local ambiguous counts remain available under the coverage proxy. Corresponding UTC counts are null with target_available false.

The manifest records source and reference SHA-256 hashes, paths, period-specific exclusions, quality and reconciliation totals, runtime settings, package versions, output grid hashes, and timings. Audit files retain zero-based source file_row_number for per-record quality flags and exclusions, overlapping exclusion combinations, repeated identity-group R3 decisions, and local citywide hourly coverage counts. Exact-duplicate indicators count all affected raw rows within a source month. Negative fare is a broad reversal signal. R3 group outcomes apply the full accepted rule.

Preflight requires the supported reference ID set under ADR 011 and stage-specific schemas. The current CLI supports all ten financial fields from the studied schema. Older source schemas may need a separately validated contract.

Hourly volume diagnostics flag counts below one tenth or above five times the monthly median among observed hours. This broad screening heuristic does not remove data. Existing hours without eligible pickups remain unavailable. Missing monthly sources fail preflight.

## 9. Remaining acceptance and limitations

Windows tests, synthetic repeat runs, a real January repeat, and the full 2025 execution are documented in the development log. Ubuntu execution for the current implementation remains outstanding. Full-year logical reproduction was checked against known invariants, with repeat execution bounded to January and synthetic inputs. Raw hashes were verified after execution.

Coverage remains an operational proxy with unknown partial reporting. The general calendar rejects eligible observations in nonexistent local hours pending owner disposition. No such observations occurred in the verified 2025 run.
