# Phase 02 storage cleanup

**Status** Scopes A and B completed with explicit owner approval on 2026-12-01. All 36 approved paths were removed; none were skipped. Scope C was deferred and Git objects/temporary garbage remain untouched. The original assessment and proposed inventories below are retained as the approval record. This document and the AGENTS.md policy are the only files intended for the authorized documentation commit/push to main.

## Measurement basis

Workspace contents total **12,380,591,593 bytes (11807.05 MiB)**, or 12.381 GB. This includes ignored data, the environment and .git. Counts are 23,553 regular files. Recursive enumeration skipped 985 symbolic links/junctions to avoid counting the same pytest fixtures repeatedly or following external paths. No enumeration errors occurred. Sizes are logical file lengths, excluding directory entries and filesystem metadata. Allocated/free-space recovery can differ because of allocation, sparse files, compression or shared hardlinks. External user-profile caches were outside this assessment.

| Major directory or group | Bytes | MiB |
|---|---:|---:|
| `E:/github_projects/flowcast/notebooks` | 8,841,348,461 | 8431.77 |
| `E:/github_projects/flowcast/.git` | 1,917,148,281 | 1828.34 |
| `E:/github_projects/flowcast/data` | 1,098,322,555 | 1047.44 |
| `E:/github_projects/flowcast/.venv` | 522,200,332 | 498.01 |
| Root files | 706,269 | 0.67 |
| `E:/github_projects/flowcast/tests` | 268,242 | 0.26 |
| `E:/github_projects/flowcast/htmlcov` | 234,112 | 0.22 |
| `E:/github_projects/flowcast/docs` | 157,616 | 0.15 |
| `E:/github_projects/flowcast/src` | 126,557 | 0.12 |
| `E:/github_projects/flowcast/scripts` | 53,734 | 0.05 |
| `E:/github_projects/flowcast/.pytest_cache` | 19,321 | 0.02 |
| `E:/github_projects/flowcast/.ruff_cache` | 5,166 | 0.00 |
| `E:/github_projects/flowcast/.github` | 947 | 0.00 |

Data subtotals are 829,985,630 bytes (791.54 MiB) raw, 235,176,084 bytes (224.28 MiB) processed and 33,160,841 bytes (31.62 MiB) temporary/test data. The twelve raw Parquet files account for 829,973,299 bytes and the required zone lookup for 12,331 bytes.

## Retained assets

Preserve source, tests, scripts, notebooks/01_data_exploration.ipynb, all docs, ADRs, research/audit/remediation/verification reports, development logs, technical debt, uv.lock, pyproject.toml and the existing .venv (522,200,332 bytes (498.01 MiB)). Preserve every raw file and the complete accepted publication `E:/github_projects/flowcast/data/processed/phase02-remediation-2025-v1` (73,685,487 bytes (70.27 MiB)). Final acceptance reports 006 and 007 cite this publication. It contains both policy variants, audits and provenance for Phase 03.

Also retain generated EDA evidence at these exact paths. Keeping these small outputs avoids discarding the evidence behind the research findings.

| Retained path | Bytes | Purpose |
|---|---:|---|
| `E:/github_projects/flowcast/data/processed/batch_profiling` | 4,184,704 | Both historical batch runs, monthly reports, combined reports and zone-hour exploration. |
| `E:/github_projects/flowcast/data/processed/profiling` | 27,699 | Initial January descriptive profiling. |
| `E:/github_projects/flowcast/data/processed/reversal_analysis` | 168,504 | Historical reversal investigation. |
| `E:/github_projects/flowcast/data/processed/sensitivity_analysis` | 19,158 | Historical cleaning sensitivity results. |
| `E:/github_projects/flowcast/data/tmp/remediation-comparison.json` | 8,424 | Original per-month comparison and measured execution metadata. |
| `E:/github_projects/flowcast/data/tmp/.coverage-phase02-final-verification-20261201` | 94,208 | Independent final verification coverage evidence. |
| `E:/github_projects/flowcast/data/tmp/.coverage-phase02-independent-audit-20261201` | 86,016 | Independent audit coverage evidence. |
| `E:/github_projects/flowcast/data/tmp/.coverage-phase02-reaudit-20261201` | 94,208 | Independent re-audit coverage evidence. |

The earlier batch run `E:/github_projects/flowcast/data/processed/batch_profiling/2025/20261130_233620` is 533,286 bytes and the later `E:/github_projects/flowcast/data/processed/batch_profiling/2025/20261130_233654` is 3,651,418 bytes. Both remain retained, including their logs. No new reachability analysis or deletion of valid Git objects is proposed.

## A. Routine cleanup candidates

Approval must cover each listed path. Close the associated notebook kernel/DuckDB connection and confirm no spill writer is active before removing notebooks/.tmp. File timestamps indicate the spill payload was last modified on 2026-12-01 around 15:56 Europe/Berlin; current process ownership was not established. Staleness and filenames alone are insufficient to establish inactivity.

| Exact removal path | Bytes | Reason and retained record | Regeneration |
|---|---:|---|---|
| `E:/github_projects/flowcast/notebooks/.tmp` | 8,841,068,544 | Eight DuckDB spill payloads and a zero-byte owner marker. Notebook, raw inputs, EDA reports and scripts remain retained. Conditional on kernel/connection closure. | R1 |
| `E:/github_projects/flowcast/data/tmp/phase02-final-verification-pytest-20261201` | 3,231,403 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/phase02-final-verification-pytest-cache` | 19,319 | Regenerable pytest cache. Historical results remain in committed reports. | R2 |
| `E:/github_projects/flowcast/data/tmp/phase02-independent-audit-coverage-20261201` | 463,088 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/phase02-independent-audit-pytest-20261201` | 463,061 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/phase02-independent-audit-pytest-cache` | 8,275 | Regenerable pytest cache. Historical results remain in committed reports. | R2 |
| `E:/github_projects/flowcast/data/tmp/phase02-reaudit-pytest-20261201` | 1,988,178 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/phase02-reaudit-pytest-cache` | 16,767 | Regenerable pytest cache. Historical results remain in committed reports. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-09987c7c-9729-44a7-9b43-a4bb0b5cd84e` | 3,151,697 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-1bb5ce87-c5ff-4d46-9e25-869c22328631` | 1,988,968 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-26d2bfca-2b2d-4fc2-bb3e-e2ad3d5364c3` | 1,162,727 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-314a6a3e-8aa9-4ca0-957f-a8f5bf35b9ee` | 444,907 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-51f515c2-3fed-435b-a2c9-8ee0977cff7a` | 1,988,952 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-6f2950fe-a50e-446e-8667-948737861508` | 1,562,804 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-7c1ae15a-0aad-4911-902a-407818128d04` | 1,526,878 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-8cce4679-87de-40b8-9f4d-a4243c514f98` | 462,070 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-bd904e2d-9eeb-4d19-82b2-a03b952d1765` | 3,231,505 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-bf94e1ec-590c-40b9-a30e-19c27dccb0eb` | 3,231,494 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-c821e402-39b7-4720-b5f1-5e59e8321f6e` | 1,593,963 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-d3e56f2b-c32e-4a19-90d5-ac09531d5369` | 1,583,581 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-ebb14ac6-e750-4123-8953-d2a796341451` | 1,988,918 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/data/tmp/pytest-fa3841cf-3176-4f96-aeda-5be1fa06cc43` | 2,769,430 | Obsolete synthetic/test/corruption outputs. Raw inputs are synthetic or copies. Tests and audit reports remain retained. | R2 |
| `E:/github_projects/flowcast/.pytest_cache` | 19,321 | Regenerable test cache. Committed verification records remain retained. | R2 |
| `E:/github_projects/flowcast/.ruff_cache` | 5,166 | Regenerable lint cache. | R3 |
| `E:/github_projects/flowcast/htmlcov` | 234,112 | Older generated HTML coverage. Current recorded results and named independent coverage databases remain retained. | R4 |
| `E:/github_projects/flowcast/.coverage` | 94,208 | Regenerable local coverage database. Named independent databases and reports remain retained. | R4 |
| `E:/github_projects/flowcast/flowcast_2025_reports.zip` | 97,841 | All 15 files were compared byte-for-byte with retained batch-profiling files at 20261130_233654 and matched, including execution.log. | R5 |
| `E:/github_projects/flowcast/scripts/__pycache__` | 18,365 | Project bytecode cache. Source files remain retained. Environment bytecode is excluded from removal. | R6 |
| `E:/github_projects/flowcast/src/flowcast/__pycache__` | 25,241 | Project bytecode cache. Source files remain retained. Environment bytecode is excluded from removal. | R6 |
| `E:/github_projects/flowcast/src/flowcast/preprocessing/__pycache__` | 47,723 | Project bytecode cache. Source files remain retained. Environment bytecode is excluded from removal. | R6 |
| `E:/github_projects/flowcast/tests/__pycache__` | 90,439 | Project bytecode cache. Source files remain retained. Environment bytecode is excluded from removal. | R6 |
| `E:/github_projects/flowcast/tests/preprocessing/__pycache__` | 112,935 | Project bytecode cache. Source files remain retained. Environment bytecode is excluded from removal. | R6 |

Routine subtotal is **8,874,691,880 bytes (8463.57 MiB)**. The protected files directly under data/tmp are excluded. Do not remove the data/tmp parent wholesale. Managed data/tmp/flowcast-* spill directories were absent from the measured snapshot.

The notebook spill directory contains these exact children. This detail is included within the parent subtotal and must not be added again.

| Spill file | Bytes |
|---|---:|
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_owner` | 0 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_DEFAULT-0.tmp` | 1,048,576,000 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_DEFAULT-1.tmp` | 2,097,152,000 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_DEFAULT-2.tmp` | 3,790,864,384 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_S128K-0.tmp` | 524,288,000 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_S32K-0.tmp` | 49,184,768 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_S64K-2.tmp` | 1,048,576,000 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_S64K-3.tmp` | 163,577,856 |
| `E:/github_projects/flowcast/notebooks/.tmp/duckdb_temp_14608_0_storage_S96K-0.tmp` | 118,849,536 |

## B. Superseded and duplicate publications, conditional on evidence retention

These four publication directories total **157,090,532 bytes (149.81 MiB)**. The final v1 publication remains protected. The v2 manifests declare the same 108 artifact hashes as v1; reports 004 and 005 record independently checked byte equality. Reports 002–007 and the final data are retained.

Before removing any of these directories, copy the following original records unchanged to the proposed ignored retention directory `E:/github_projects/flowcast/data/processed/phase02-retained-evidence`. The approved copy was completed and all source/copy hashes verified before any publication deletion; see execution results below.

- Copy phase02-2025/manifest.json (63,853 bytes) and its twelve audit/YYYY-MM/reconciliation.parquet files (7,951,268 bytes combined). These retain original counts, hashes, timings and the 20 rejected-group component flags discussed in reports 004–006.
- Copy phase02-remediation-2025-v2/manifest.json (76,989 bytes). This preserves the second run's original provenance, timings and 108 hashes after identical artifact bytes are deduplicated against retained v1.
- Copy phase02-smoke/manifest.json (10,787 bytes) and phase02-remediation-smoke-v1/manifest.json (12,003 bytes). These preserve the original smoke execution metadata and hashes.
- Preserve relative run/month paths inside the evidence directory. Keep all existing documentation and Git revisions so historical methods remain inspectable.

The evidence copy costs **8,114,900 bytes (7.74 MiB)**. Net publication savings are **148,975,632 bytes (142.07 MiB)**. The historical per-run timing/provenance values are preserved records and cannot be regenerated exactly by executing current code.

| Exact removal path | Bytes | Reason and retained record | Regeneration |
|---|---:|---|---|
| `E:/github_projects/flowcast/data/processed/phase02-2025` | 72,936,981 | Superseded original annual output. Preserve its manifest and original reconciliation audits first. Accepted targets and raw inputs remain in v1/raw. | R7 |
| `E:/github_projects/flowcast/data/processed/phase02-remediation-2025-v2` | 73,685,490 | Duplicate reproducibility payload. Preserve its manifest first; v1 retains the identical data/audit bytes substantiated by historical reports. | R7 |
| `E:/github_projects/flowcast/data/processed/phase02-smoke` | 5,206,843 | Superseded January smoke output. Preserve manifest first; January data and historical methods remain available. | R7 |
| `E:/github_projects/flowcast/data/processed/phase02-remediation-smoke-v1` | 5,261,218 | Redundant corrected January smoke. Preserve manifest first; accepted January partitions remain in annual v1. | R7 |

## C. Optional Git temporary garbage, separate approval

Git count-objects -v identifies exactly three garbage files (size-garbage 713,760 KiB). Together they occupy **730,890,240 bytes (697.03 MiB)**. They are separate from valid loose objects, packs, references and reflogs, all of which remain protected. The full .git size is 1,917,148,281 bytes (1828.34 MiB). No recoverable-space claim is made for its remaining valid-object storage. No history rewriting, forced pruning or manual deletion of valid object names is proposed.

Only after confirming no Git operation is active, rerun git count-objects -v and confirm these exact paths are still reported as garbage with the measured sizes. If the inventory differs, stop and request a revised approval. No Git deletion is authorized by this plan.

| Exact optional removal path | Bytes | Reason | Regeneration |
|---|---:|---|---|
| `E:/github_projects/flowcast/.git/objects/6e/tmp_obj_TeFhpn` | 253,386,752 | Git-reported temporary garbage. Retain the valid object database and history. | None required for disposable temporary writes |
| `E:/github_projects/flowcast/.git/objects/85/tmp_obj_HjccDO` | 138,641,408 | Git-reported temporary garbage. Retain the valid object database and history. | None required for disposable temporary writes |
| `E:/github_projects/flowcast/.git/objects/a3/tmp_obj_YoOvhc` | 338,862,080 | Git-reported temporary garbage. Retain the valid object database and history. | None required for disposable temporary writes |

## Regeneration recipes

These commands are documentation only and were not executed during this assessment. Run from E:/github_projects/flowcast in the existing environment. Replace <unique-id> with a fresh identifier. They create new outputs; they do not recover historical execution times.

- **R1** Rerun the relevant cells of notebooks/01_data_exploration.ipynb from preserved raw inputs only if needed. DuckDB creates spill files as required. There is no reason to recreate spills solely to restore their disk usage.
- **R2** Run .venv/Scripts/pytest.exe --basetemp data/tmp/cleanup-regeneration-<unique-id> --cov --cov-report=term-missing. Tests recreate synthetic fixtures and isolated corruption cases. Existing tests and reports preserve the test intent.
- **R3** Run .venv/Scripts/ruff.exe check . and .venv/Scripts/ruff.exe format --check . to regenerate the lint cache as needed.
- **R4** Run .venv/Scripts/pytest.exe --basetemp data/tmp/coverage-regeneration-<unique-id> --cov --cov-report=html --cov-report=term-missing to regenerate current coverage and HTML. Preserve named historical databases listed above.
- **R5** If a duplicate ZIP is needed later, use Compress-Archive -Path 'data/processed/batch_profiling/2025/20261130_233654/*.csv','data/processed/batch_profiling/2025/20261130_233654/execution.log' -DestinationPath flowcast_2025_reports.zip. The retained root CSVs and log correspond to the 15 compared archive members. File contents are preserved; container byte identity is not promised.
- **R6** Normal Python imports and test execution regenerate bytecode caches.
- **R7** Accepted logical outputs can be regenerated into a fresh destination with .venv/Scripts/python.exe -c "from flowcast.cli import main; raise SystemExit(main())" preprocess --year 2025 --destination data/processed/cleanup-regenerated-<unique-id>, adding --months 1 for a January-only run. Verify using scripts/verify_preprocessing.py with --expected-year 2025 --expected-policies baseline r3, adding --expected-months 1 for January. Historical faulty audit flags and original run metadata are recovered from the retained evidence copy, rather than overwritten with current computation. The preserved Git history records earlier implementations.

## Proposed approval and estimated net savings

| Approval scope | Estimated logical bytes recovered | GB | GiB |
|---|---:|---:|---:|
| A · Routine candidates, subject to idle checks | 8,874,691,880 | 8.875 | 8.265 |
| B · Publications after evidence copy | 148,975,632 | 0.149 | 0.139 |
| C · Git-reported temporary garbage | 730,890,240 | 0.731 | 0.681 |
| A + B | 9,023,667,512 | 9.024 | 8.404 |
| A + B + C | 9,754,557,752 | 9.755 | 9.085 |

Totals are non-overlapping and subtract the retained evidence copy. The initial total predates the small policy/plan additions. Real recovered filesystem space must be measured after any approved deletion. The plan retains the environment, raw/reference data, final v1 publication, historical documents, EDA outputs and valid Git history. It makes no claim that live spill files are safe to delete now.

Owner approval was granted for the exact A and B paths and execution is recorded below. Scope C remains deferred. Any additional cleanup requires a new exact-path proposal and owner approval. Generated evidence remains ignored and is excluded from the documentation commit.


## Approved execution results ? 2026-12-01

The canonical dataset for subsequent forecasting phases is **`E:/github_projects/flowcast/data/processed/phase02-remediation-2025-v1`**. Preserve this complete annual publication, including both baseline and experimental R3 variants, audits and its original manifest. Cleanup did not change its contents or forecasting semantics. Phase 03 has not started.

| Measurement | Logical bytes | Decimal GB |
|---|---:|---:|
| Workspace before cleanup | 12,380,624,112 | 12.381 |
| Workspace after cleanup | 3,356,985,058 | 3.357 |
| Net measured storage savings | 9,023,639,054 | 9.024 |
| Gross approved files removed | 9,031,782,412 | 9.032 |
| Historical evidence retained by copying | 8,114,900 | 0.008115 |
| New ignored execution record | 28,458 | 0.000028 |

These are measured regular-file lengths, including ignored files, .venv and .git, without following symbolic links/junctions. The before checkpoint includes the already drafted policy/plan and excludes the new evidence retention directory. The after checkpoint was taken after evidence retention and integrity checks, before this final documentation update and the new Git commit. Documentation and Git bookkeeping subsequently add a small amount of storage. Physical free-space change was not independently measured. The net saving equals gross removals less the retained evidence and execution record; the latter explains the difference from the original estimate.

### Activity and path safety

- The CIM process query was unavailable in the sandbox. The supported Get-Process fallback found no Python, Jupyter, DuckDB or ipykernel processes and no original spill owner PID 14608. All nine spill files passed exclusive read-open checks. These checks were repeated immediately before deletion; no associated live process or open-file conflict was found.
- All 36 deletion roots were resolved inside E:/github_projects/flowcast, with linked ancestors rejected and .git explicitly protected. Recursive deletion handled reparse points as links without traversing their targets. Only the exact A/B roots were removed; no additional paths were selected.
- Removed categories: notebook DuckDB spills; the listed obsolete synthetic/corruption test directories and test caches; project bytecode/lint caches; stale local coverage/HTML; the verified duplicate report ZIP; and four superseded/duplicate publications.
- Skipped approved paths: **none**. Deferred scope C: **all three Git temporary garbage files**, totaling 730,890,240 bytes, remain untouched. No Git history rewrite, garbage collection or pruning was performed.

### Retained evidence and integrity

- Retained 16 original files under `E:/github_projects/flowcast/data/processed/phase02-retained-evidence`: four run manifests and the twelve original phase02-2025 monthly reconciliation audits, preserving relative run/month paths. All copied files matched SHA-256 values calculated from their sources before deletion and were checked again afterward.
- Verified all **108 canonical artifact hashes** against its existing manifest before and after cleanup. All **12 raw source hashes** and the **reference lookup hash** matched the canonical manifest. The canonical manifest itself retained its pre-cleanup hash. Together with the 16 evidence-copy checks, the final pass comprised **138 SHA-256 checks**.
- At the cleanup checkpoint, all **19,314 protected regular files** retained their original sizes and modification timestamps. This covered source, tests, historical documentation, the environment, lockfiles, EDA evidence, protected temporary evidence and Git metadata. Raw/canonical content preservation also has the explicit hash checks above. Only the authorized cleanup documentation was edited subsequently.
- Initial evidence preparation stopped before deletion because the historical original manifest predates artifact_hashes. Preparation was retried using source/copy SHA-256 verification for the original reconciliation files. No deletion occurred before all copies passed. Existing canonical artifact hashes remained the authority for canonical integrity; no historical hashes were invented.
- The ignored local record `E:/github_projects/flowcast/data/processed/phase02-retained-evidence/cleanup-execution.json` retains exact removed paths, source/copy hashes, canonical/raw/reference hashes, preparation details, inventory checkpoint digest and verification outcomes. Keep this record with the retained evidence. It is not part of the Git commit.

### Verification and repository scope

Executed bounded file inventory, process/open-file checks, SHA-256 verification, unchanged-file metadata comparisons, exact-path cleanup and Git hygiene checks. No annual preprocessing, source reconstruction, technical audit, dependency changes or implementation changes were performed. Automated tests were not rerun for this storage/documentation task. Git diff whitespace checking passed, and tracked-file checks found no data, environment, generated Parquet/ZIP or coverage files selected for tracking. The documentation commit is limited to AGENTS.md and this plan; no retained evidence or generated datasets are staged.

Phase 02 remains accepted. The preserved canonical annual dataset and evidence are ready for a separately authorized Phase 03 task.
