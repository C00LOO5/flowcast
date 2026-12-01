# Phase 02 audit remediation verification

## Scope and historical evidence

The owner accepted the independent audit's request-changes recommendation. The complete audit in 003-phase02-independent-audit.md and the original 002-phase02-verification.md are preserved. Phase 02 remains open pending current Ubuntu execution and independent review of these corrections.

The audit file's SHA-256 is 9f900b112dba11e5caf2ff4aa00c9b8eabe2d6671d6d746381ffa6621d6e3cca. It was an existing untracked user file when remediation began and is preserved in that state.

## Finding-by-finding status

| Finding | Remediation and evidence | Status |
|---|---|---|
| 1 · Source-column shadowing | Reject unsupported, reserved and case-colliding source names. Project the supported source contract before computed flags. Test both demonstrated names and exact negative-row identity/hour values. Check conservation through local grids. | Implemented and tested |
| 2 · Financial precision | Scan all twelve sources, preserve shortest decimal representations at their required scale, and compare exact residuals. Every component has below/equal/above-cent, null and nonfinite tests. | Implemented and quantified |
| 3 · Output verification | Verify effective policies, complete inventories, hashes, source-derived row audits and grids, schemas and values, including UTC mappings and masks. Reject corrupted temporary artifacts even after replacement hashes are supplied. | Implemented and tested |
| 4 · Publication and Ubuntu | Exclusive destination reservation and completion manifest replace the racy directory rename. Export, rename and competing-destination tests pass on Windows. | Implementation addressed. Ubuntu outstanding. |
| 5 · Discovery/schema contracts | Calendar-valid candidate periods, deterministic malformed-file failure and ignored valid out-of-scope months. Eligibility-only schema is pickup time/ID. Baseline quality uses its own dependencies and skips R3. | Implemented and tested |
| 6 · UTC order/timezone | Sort UTC output by timestamp_utc and zone_id. Require America/New_York. November corrected baseline has zero backward UTC steps. | Implemented and checked |
| 7 · Quality indicators | Add missing/special/unknown drop-offs and include omitted metadata. Isolated missing-field tests preserve baseline eligibility. | Implemented and tested |
| 8 · Volume diagnostics | Preserve diagnostic-only behavior and record the auditor's overnight-confounding evidence in technical debt. | Accepted debt |
| 9 · Provenance/evidence | Record effective policies, revision, dirty state and audit hashes. Preserve historical reports and distinguish invariant checks from repeated execution. | Implemented. New evidence recorded here. |
| 10 · Performance/leakage | Retain profiling as future work and document prediction-time availability and training-only fitting requirements. | Accepted debt |

## Financial precision evidence

A distinct-value scan across all twelve source files took 0.791 seconds. Finite values had at most two decimal places for all ten components and no distinct subcent values. Distinct counts were 21,921 fare, 165 extra, 79 tax, 8,178 tip, 4,434 toll, six improvement surcharge, 45,344 total, six congestion surcharge, eight airport fee and seven CBD fee values. The maximum integer part had six digits.

ADR 012 defines exact decimal interpretation through shortest round-trip text and dynamically preserves supported subcent precision. It reserves arithmetic range in DECIMAL(38, scale) and rejects unsupported precision. It uses no epsilon and leaves raw values unchanged.

Across the corrected year, total_amount balance flags changed from true to false in 20 groups. Counts by month were January two, February three, March three, April six, May four and June two. Every affected group was already rejected under other R3 conditions. Accepted identities and target values therefore remained unchanged.

## Automated and corruption verification

The final Windows suite passed 189 tests in 25.20 seconds with 95.23% combined coverage. Ruff lint and formatting passed. The 83 remediation tests also passed separately in 22.46 seconds after the verifier schema/coverage checks.

Tests cover source-column rejection, exact excluded record identity, zone-hour values, each monetary component at residuals 0.009/0.01/0.011, null/nonfinite rejection, all policy selections, reduced baseline schemas, missing metadata, invalid calendar candidates, source timezone, export failure, competing destinations, and rename failure.

Isolated synthetic outputs were corrupted through altered UTC counts, deleted keys, inconsistent availability masks, incorrect hashes and inconsistent manifest counts. Every case was rejected. Count/key/mask corruption tests also updated both stored hashes, forcing source-derived comparisons to detect the error. Original raw and published historical artifacts were preserved.

The verifier reconstructs expected data from raw inputs and compares complete multisets in both directions. It does not derive reported totals solely from the manifest. Reconstruction shares production transformation functions. Semantic independence is supplied by explicit regression fixtures and remains subject to independent re-audit.

## Corrected annual publication

The corrected destination is data/processed/phase02-remediation-2025-v1. The first corrected run took 179.164 seconds and occupied 73,685,487 bytes, with four DuckDB threads and a configured 4GB limit. Peak process memory was not measured.

| Metric | Baseline | R3 |
|---|---:|---:|
| Raw inputs | 48,722,602 | Same |
| Eligibility exclusions | 103,257 | Same |
| Local pickups | 48,619,345 | 47,935,766 |
| R3 negative-record exclusions | 0 | 683,579 |
| Local grid rows | 2,303,617 | 2,303,617 |
| UTC grid rows | 2,303,880 | 2,303,880 |
| Unavailable ambiguous UTC targets | 526 | 526 |

Source-derived verification completed successfully across all twelve corrected months. It checked the source/reference identities, all 108 stored artifact hashes, complete grids and values, availability, ambiguity, exclusion identities, quality rows, and reconciliation outcomes. Its runtime was not measured separately.

The recorded first-run revision is 5010be2 with dirty state true. The corrections were then checkpointed at b6cd977. Subsequent verifier checks validate source-period inventories, stored schemas and coverage CSVs, with bounded synthetic tests recorded above.

## Differences from historical outputs

Comparison with data/processed/phase02-2025 took 9.685 seconds. All 48 target partitions matched logically in both directions. Per-month baseline and R3 totals matched. Excluded source identities and all eight pre-existing quality flags matched in every month. Accepted R3 identities remained unchanged.

Physical UTC ordering changed as intended. Twenty rejected-group financial component flags changed as described above. Quality artifacts now add three drop-off columns. Across all raw records, 324,266 have special drop-offs, zero have missing drop-offs and zero have unknown drop-offs. Historical eligible special-drop-off counts have a different denominator.

Both source and reference hashes match the historical manifest. The prior annual and January artifacts remain preserved.

## Reproducibility and remaining acceptance

Historical evidence covers repeated synthetic execution, January byte equality, and one prior annual run with invariant verification. Remediation adds corrected source reconstruction and two corrected annual publications. The second destination is data/processed/phase02-remediation-2025-v2 and its run took 179.924 seconds. All 108 artifacts matched byte-for-byte against the first corrected run after recomputing their hashes. All twelve monthly metadata dictionaries matched after excluding timings. Comparison took 0.849 seconds and also checked annual coverage CSV counts against local grid sums. Volatile execution times and code revision/dirty-state provenance were excluded from logical equivalence.

The second run records b6cd977 and dirty state true, including the preserved untracked audit and documentation work. Source-reconstruction verification was performed on the first corrected publication. Equal actual artifact bytes extend that evidence to the repeat. Later schema and coverage checks passed synthetic regression tests, with annual coverage CSV counts additionally checked against published local grids.

Ubuntu execution is still required. Publication uses an exclusive destination reservation and completion marker, with possible incomplete reserved output after failure. The coverage proxy cannot establish vendor/zone completeness. Volume diagnostics retain their known overnight confounding. Performance profiling remains deferred.

## Reproduction

Use a new destination for each execution.

```powershell
.venv/Scripts/python.exe -c "from flowcast.cli import main; raise SystemExit(main())" preprocess --year 2025 --destination data/processed/remediation-reproduction
.venv/Scripts/python.exe scripts/verify_preprocessing.py data/processed/remediation-reproduction
$testRun = Join-Path 'data/tmp' ('pytest-' + [guid]::NewGuid())
.venv/Scripts/python.exe -m pytest --basetemp $testRun --cov --cov-report=term-missing
.venv/Scripts/ruff.exe check .
.venv/Scripts/ruff.exe format --check .
```
