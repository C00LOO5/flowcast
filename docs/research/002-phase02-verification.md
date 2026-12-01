# Phase 02 local verification report

## Status and scope

On 2026-12-01, M02.3–M02.9 functionality and Windows verification were implemented on development/phase-02. Both variants processed all twelve 2025 inputs. M02.10 remains open for current Ubuntu test execution. WSL is not installed locally and the current changes have not been pushed. Phase 03 has not started.

## Architecture and files

The preprocessing package now contains inputs, eligibility, quality, reconciliation, aggregation, temporal, storage, and pipeline modules. It reuses immutable settings and one managed DuckDB connection. Monthly source processing is sequential with 4GB configured DuckDB memory and four threads. Only small calendars enter pandas. Source records remain in DuckDB scans and transformations.

The CLI adds preprocess, configurable periods, resource settings, local paths, and policy selection. Existing ingestion commands retain their interfaces. The verification utility is scripts/verify_preprocessing.py. New synthetic tests exercise eligibility, quality, reconciliation, aggregation, calendars, storage publication, CLI behavior, raw preservation, and logical repeatability.

ADR 010 records the owner-approved citywide coverage proxy. ADR 011 records the owner-approved current geographical reference contract. Existing accepted ADRs retain their text.

## Automated verification

Fresh baseline was 84 tests passing in 2.68 seconds with 98.02% combined statement and branch coverage. After implementation and policy selection, 106 tests passed in 6.15 seconds with 96.56% coverage. The configured threshold remains 90%. Ruff lint and formatting passed. Results apply to Windows Python 3.12.10, DuckDB 2.0.1, PyArrow 26.0.1, pandas 3.1.1, pytest 9.2.0 and Ruff 0.17.6.

Synthetic tests use local Parquet/CSV fixtures and actual DuckDB transformations. No automated test requires network access. The existing CI matrix covers Windows and Ubuntu, with current Ubuntu execution outstanding.

## Full-year results

| Metric | Baseline | R3 |
|---|---:|---:|
| Raw input rows | 48,722,602 | Same sources |
| Unique eligibility exclusions | 103,257 | Same exclusions |
| Eligible local pickups | 48,619,345 | 48,619,345 before reconciliation |
| R3 negative-record exclusions | 0 | 683,579 |
| Local aggregated pickups | 48,619,345 | 47,935,766 |
| Pickups in combined fall hour | 11,663 | 11,555 |
| Available UTC pickup sum | 48,607,682 | 47,924,211 |
| Local grid rows | 2,303,617 | 2,303,617 |
| UTC grid rows | 2,303,880 | 2,303,880 |
| DST-ambiguous UTC targets | 526 | 526 |
| UTC targets unavailable for zero citywide coverage | 0 | 0 |

Baseline observed zone-hour combinations were 1,415,012. The remaining 888,605 local grid combinations were zero-filled under the approved proxy. All 263 mapped zones are represented.

| Month | Baseline pickups | R3 pickups | Processing seconds |
|---|---:|---:|---:|
| January | 3,465,683 | 3,439,936 | 6.087 |
| February | 3,568,877 | 3,522,712 | 7.711 |
| March | 4,135,989 | 4,076,087 | 6.862 |
| April | 3,961,555 | 3,897,911 | 6.346 |
| May | 4,582,134 | 4,513,564 | 8.603 |
| June | 4,314,345 | 4,249,060 | 7.768 |
| July | 3,890,590 | 3,822,495 | 7.034 |
| August | 3,566,467 | 3,497,376 | 6.694 |
| September | 4,242,793 | 4,172,699 | 8.272 |
| October | 4,420,144 | 4,359,250 | 8.489 |
| November | 4,173,385 | 4,130,385 | 7.521 |
| December | 4,297,383 | 4,254,291 | 8.844 |

## Exclusion and reconciliation audits

There were 214 out-of-period rows and 103,043 special pickup rows. Their union was 103,257 rows. No missing pickup timestamps, missing pickup IDs, or unknown pickup IDs were observed. Synthetic tests verify overlapping reasons without double-counting rows.

The eligible population had 719,348 repeated identity groups and 714,536 mixed-sign groups. Strict R3 accepted 683,579 groups and excluded one negative record per accepted group. Rejected groups remain in the baseline and in R3 unless excluded by the independent eligibility policy.

The EDA's pre-geographical R3 count was 685,815. A separate bounded scan applying R3 only to temporally eligible special pickup zones found exactly 2,236 accepted pairs, explaining the difference. It took 3.327 seconds. Similarly, 24 special-zone pickups explain the difference between the EDA's 11,687 combined fall-hour pickups and the mapped baseline's 11,663. Raw records remain available for audit.

## Calendars, coverage, and diagnostics

Synthetic calendars cover both 2025 DST transitions, the 2024 fall transition, leap February, and uncertain coverage. The full-year run encountered no eligible observations in nonexistent local hours. The combined fall hour is preserved locally, while both associated UTC intervals are unavailable.

All existing local hours had at least one eligible baseline citywide pickup. Both variants use that common coverage mask. The source coverage proxy does not establish complete vendor or zone reporting.

The broad volume heuristic flagged 536 hours, all between 01:00 and 05:00. Their hour distribution was 21 at 01:00, 140 at 02:00, 197 at 03:00, 172 at 04:00 and six at 05:00. No flagged hour occurred from 08:00 through 22:00. These results are consistent with overnight activity troughs, while vendor-level completeness remains unverified. Diagnostics do not exclude records.

## Storage, schemas, and provenance

The ignored run directory is data/processed/phase02-2025. It contains baseline/YYYY-MM/local.parquet and utc.parquet, corresponding R3 outputs, audit/YYYY-MM files and manifest.json. Local output columns are timestamp_local, zone_id, nullable int64 pickup_count, target_available, dst_ambiguous, source_coverage_available and reconciliation_policy. UTC output adds UTC timestamp_utc. Timestamps have microsecond resolution.

Audit Parquet stores per-row quality flags, excluded row numbers and flags, overlapping reason counts, and repeated identity-group R3 decisions. A CSV stores every existing local hour's citywide volume. The manifest contains source/reference hashes, snapshot contract, settings, package versions, counts, output grid hashes and timings. Source row numbers are zero-based and interpreted together with the source hash.

The verifier checked raw and reference SHA-256 preservation, grid cardinality and unique keys, count conservation, null and availability consistency, special-zone exclusion, equal policy masks, quality audit row identity and counts, and ambiguous UTC masking.

## Runtime and reproducibility

The full-year pipeline took 90.390 seconds and produced 72,936,981 bytes. Post-run verification took 3.062 seconds. Available disk space after the smoke run was 82.65GB. Peak process memory and spill high-water usage were not measured. The configured 4GB DuckDB limit is not a process-wide memory cap. Managed DuckDB spill directories were cleaned on normal completion.

Synthetic repeat runs have identical logical Parquet tables. The real January smoke run and January partitions of the full-year run had identical grid hashes and byte-identical audit files. Full-year execution was performed once to avoid redundant large scans. It used the implementation at 9401ae5. Subsequent policy selection and CLI error handling preserve the default transformations and were covered by the final synthetic suite.

## Problems and recovery

uv cache writes and pytest's default temporary directories encountered sandbox permission failures. Direct .venv executables and unique workspace temporary test directories resolved routine execution. No environment or dependency lock changes were needed.

Initial pipeline integration tests encountered DuckDB 2.0.1 unfinished scalar result errors before Arrow registration. Explicit completion at registration and source-switch boundaries resolved the failures. The failed run had two failures and 101 passes. Later runs passed the complete suite.

The first broad diagnostic output included ordinary overnight troughs. Investigation identified the time-of-day concentration. No cleaning policy was changed.

## Reproduction

From the repository root in PowerShell, use a fresh destination.

```powershell
.venv/Scripts/python.exe -c "from flowcast.cli import main; raise SystemExit(main())" preprocess --year 2025 --destination data/processed/reproduction
.venv/Scripts/python.exe scripts/verify_preprocessing.py data/processed/reproduction
$testRun = Join-Path 'data/tmp' ('pytest-' + [guid]::NewGuid())
.venv/Scripts/python.exe -m pytest --basetemp $testRun --cov --cov-report=term-missing
.venv/Scripts/ruff.exe check .
.venv/Scripts/ruff.exe format --check .
```

In an existing compatible Ubuntu uv environment, run uv run --no-sync pytest --cov --cov-report=term-missing and the Ruff checks.

## Remaining acceptance and owner review

Current Ubuntu execution is required before final M02.10 completion. The existing CI can run after an owner-authorized push, or the suite can run in an available Ubuntu environment. No push, merge, or branch switch occurred.

Review the coverage proxy's residual uncertainty, broad volume diagnostics, and storage schema before model development. The ingestion concurrent-download risk remains outside this pipeline. Before Phase 03, define chronological evaluation windows, horizons, sparse-zone eligibility using training data, missing-target handling, and a consistent evaluation target for comparing baseline and R3. Those research decisions and Phase 03 implementation remain future work.
