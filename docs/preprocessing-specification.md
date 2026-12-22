# FlowCast preprocessing specification

Version 0.3, implemented and verified on Windows and Ubuntu. Scope: NYC Yellow Taxi trip records, 2025.

[ADR 010](architecture-decisions.md#adr-010) sets the citywide-positive coverage rule: a local hour counts as observed when it contains at least one eligible unreconciled pickup anywhere in the city. During an observed hour, any mapped zone with zero eligible pickups gets a count of `0`. Hours with zero eligible citywide pickups stay unavailable. Both the baseline and `R3` policies share this mask. Hourly volumes and gaps are still reported, because this proxy can't prove every vendor reported completely.

## 1. Goal

Turn raw monthly trip Parquet files into reproducible, validated zone-hour pickup datasets for time-series forecasting. Recorded pickups measure fulfilled trips only, not total passenger demand.

## 2. Inputs

- Monthly NYC TLC Yellow Taxi Parquet files.
- Official taxi-zone lookup table (`taxi_zone_lookup.csv`).
- Source reporting period parsed from each filename.

Raw files are never modified.

## 3. Processing stages

### 3.1 Input validation

Verify each file is readable, nonempty, and has the required columns and data types. Verify that taxi-zone IDs are unique and complete.

### 3.2 Temporal eligibility

Require a non-null pickup timestamp that falls within the file's reporting month. Record out-of-period rows in quality reports and keep the original local timestamps intact.

### 3.3 Geographical eligibility

Require a recognized, mapped pickup location ID. Exclude special pickup IDs `264` and `265`, and quarantine missing or unrecognized pickup IDs. Keep mapped pickups whose drop-off is a special code, and keep Newark Airport (ID `1`) as a mapped zone.

### 3.4 Quality indicators

Flag and count missing nonessential metadata, negative and zero durations, negative and zero distances, negative financial amounts, exact duplicates, and candidate transaction reversals. None of these flags drops a row unless a specific reconciliation policy requires it.

### 3.5 Transaction reconciliation

The pipeline produces two dataset variants: the primary unreconciled baseline and the experimental `R3` reconciled variant. `R3` follows ADR 005 and keeps separate exclusion reasons and candidate group counts.

### 3.6 Hourly aggregation

Aggregate eligible rows by pickup location and local pickup hour, then check row conservation and key uniqueness.

### 3.7 Analytical grid

Build the full grid of mapped zones and valid local hour labels. Missing eligible pickups become `0` only when the hour passes the coverage rule; otherwise the target stays null.

### 3.8 Modeling time axis

Build a regular UTC hourly calendar spanning the local reporting period, with local calendar labels derived in `America/New_York`. Keep the combined autumn DST hour for local analysis, mark both of its corresponding UTC targets unavailable, and never fabricate a nonexistent spring `02:00` local hour.

## 4. Logical output schema

Section 8 gives the physical Parquet representation for these fields.

| Field | Description |
|---|---|
| `timestamp_utc` | UTC hourly interval start |
| `timestamp_local` | Matching local timestamp label |
| `zone_id` | Mapped taxi zone ID |
| `pickup_count` | Recorded pickup count (nullable) |
| `target_available` | Whether the target can be used |
| `dst_ambiguous` | Autumn DST ambiguity flag |
| `source_coverage_available` | Source coverage flag |
| `reconciliation_policy` | Applied reconciliation policy |

## 5. Validation rules

- Raw datasets stay untouched.
- Exclusion counts plus eligible rows equal input row counts.
- Aggregation preserves eligible row counts, with unique zone-hour keys.
- Available pickup counts are nonnegative integers; unavailable targets stay null instead of becoming zero.
- Grid dimensions match the temporal and geographical scope.
- Repeated runs on identical inputs and settings produce logically equivalent outputs.

## 6. Expected 2025 baseline dimensions

- Mapped zones: 263
- Valid local hourly labels: 8,759 (local analytical grid: 2,303,617 rows)
- UTC elapsed-hour intervals: 8,760 (UTC modeling grid: 2,303,880 rows)
- DST-ambiguous UTC zone-hour targets: 526

Source coverage gaps can add more unavailable targets on top of the DST hours.

## 7. Related ADRs

- [ADR 002](architecture-decisions.md#adr-002): forecasting target definition
- [ADR 003](architecture-decisions.md#adr-003): raw data ingestion
- [ADR 004](architecture-decisions.md#adr-004): objective-aware cleaning
- [ADR 005](architecture-decisions.md#adr-005): transaction reconciliation
- [ADR 006](architecture-decisions.md#adr-006): geographical validation
- [ADR 007](architecture-decisions.md#adr-007): temporal representation
- [ADR 008](architecture-decisions.md#adr-008): zone-hour aggregation

## 8. Physical outputs

Each immutable destination holds `baseline/YYYY-MM/local.parquet` and `utc.parquet`, matching `R3` partitions when requested, `audit/YYYY-MM` reports, and a final `manifest.json`. The CLI can write both policies or just one; coverage always comes from baseline eligibility.

Local Parquet stores `timestamp_local` (timezone-naive microseconds), `zone_id` (int), nullable `pickup_count` (`int64`), Booleans `target_available`, `dst_ambiguous`, and `source_coverage_available`, and string `reconciliation_policy`. UTC Parquet adds `timestamp_utc` (UTC microseconds). Ambiguous local autumn counts remain available under the coverage proxy, while their two UTC rows stay null with `target_available = false`.

The manifest records source and reference SHA-256 hashes, paths, period exclusions, quality and reconciliation totals, runtime settings, package versions, grid hashes, and timings. Audit files record zero-based `file_row_number` for per-record flags and exclusions, overlapping exclusion combinations, `R3` group outcomes, and citywide hourly coverage counts. Exact-duplicate indicators mark every affected raw row inside a source month. Negative fare serves as a broad reversal signal; `R3` group outcomes apply the full accepted rule.

Preflight enforces the ADR 011 reference ID set and stage-specific schemas. The CLI currently supports all ten financial fields from the 2025–2026 schema; older TLC schemas may need a separately validated contract. Hourly volume diagnostics flag observed hours below 0.1× or above 5× the monthly median, purely as a screening note without removing data. Missing monthly sources fail preflight.

## 9. Verification and limits

The original verification report covers one full-year run and invariant checks on saved outputs; repeated-run evidence in that report applied to synthetic inputs and January only. Later corrected annual repeatability, focused independent review, and hosted Windows/Ubuntu CI completed Phase 02 acceptance (see the development log). Earlier reports keep their original scope.

Coverage remains a proxy with unknown partial reporting. Preprocessing rejects eligible observations landing in nonexistent spring local hours; none occurred in the verified 2025 run.

## 10. Input and publication contracts

`R3` follows ADR 012's monetary range and rejects non-pair groups before doing any decimal arithmetic. `R3` vendor IDs must be finite positive whole numbers; passenger counts and payment codes must be finite nonnegative whole numbers (zero is allowed). Distance must be finite for `R3` matching; finite negative or zero distance flags an anomaly without dropping an otherwise eligible baseline pickup. Invalid matching fields leave eligible baseline pickups intact.

Optional `RatecodeID` must have an Arrow integer type when present, and optional `store_and_fwd_flag` accepts Arrow `string` or `large_string`. Duplicate column errors name case-insensitive collisions explicitly.

Git provenance comes from the actual FlowCast checkout; if Git metadata is unavailable, revision and dirty state are recorded as null rather than inferred from an unrelated working directory.

The verifier enforces manifest version 1, the ADR 010 coverage-policy ID, `America/New_York` timezone, citywide summaries and diagnostics, exact CSV headers and types, baseline-only audit schema, the full file inventory (including nested manifests), and physical UTC ordering. Acceptance checks supply expected periods, output policies, and reference contract explicitly (`--expected-year 2025 --expected-policies baseline r3`, plus `--expected-months` for intentional subsets). Shared reconstruction checks publication consistency alongside fixed expected counts and arithmetic controls. See the [original audit](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/003-phase02-independent-audit.md) and [final verification](research/007-phase02-final-verification.md).

Eligibility checks require only pickup timestamp and pickup ID. Quality/baseline processing adds vendor, drop-off timestamp and ID, distance, passenger count, payment type, fare, and total. `R3` adds all ten financial fields. `RatecodeID`, `store_and_fwd_flag`, and the remaining financial fields are optional for baseline quality processing; missing optional fields appear as null and trigger missing-metadata flags. Baseline-only runs skip `R3`. `SOURCE_COLUMNS` declares all 20 supported source fields; unsupported names (including case variants and reserved internal names) fail preflight, and transforms project only supported fields plus source row identity.

All candidate trip filenames must be canonical and encode a valid calendar month. Malformed candidates fail deterministically even outside the requested period, while valid out-of-scope months are ignored. Missing requested files fail with period and path context.

Metadata flags check passenger count, vendor, payment type, rate code, store-and-forward flag, drop-off timestamp, distance, and every financial component; nulls in any of them set `missing_metadata`. Separate missing, special, and unknown drop-off flags preserve pickup eligibility.

UTC Parquet is sorted by `(timestamp_utc, zone_id)`. Downstream consumers must still sort explicitly before building lags or rolling windows. Current calendar logic assumes `America/New_York` rules across years.

Publication reserves each destination via exclusive `mkdir` and writes `manifest.json` last (it does not atomically rename a finished directory). Consumers must check for `manifest.json` as the completion marker. If a rename fails, an incomplete directory without a manifest stays behind for inspection. Existing destinations are never overwritten; retries require a fresh directory.

Manifests record effective output policies, Git revision and dirty state, and hashes for grid and audit outputs. Logical comparisons ignore wall-clock timings and volatile execution metadata. Same-hour coverage is label/audit metadata unless prediction-time availability is established, and retrospective reconciliation (`R3`) shouldn't be treated as available at forecast time. Any zone eligibility or diagnostic thresholds must be fitted on training data only.
