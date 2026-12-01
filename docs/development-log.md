# FlowCast development log

## 2026-12-02 ? M03.9 CLI and immutable forecasting publication

M03.8 committed as `fbe15e7`. Added `forecast` CLI with required frozen configuration and new destination, typed microsecond UTC prediction/evaluation schemas, incremental policy/model/horizon Parquet, native/final support and error columns, pooled/per-zone/macro/coverage/calendar/zone summaries, inspected-result plotting and complete data/code/version/resource provenance. Frozen alpha/model choices, evidence digest, source identity and canonical input identity are checked before scoring. New source modules supply artifact I/O, small paired-policy orchestration and standard-library resource measurement without refactoring preprocessing. Source hashes recorded during validation still match their files; later artifact/orchestration modules do not change frozen model logic.

Synthetic CLI/readback tests verify missing/DST observations, fallback identities, origin/horizon arithmetic, existing-destination rejection, protected canonical paths, selection/source tampering, explicit failure status and incomplete-run retention. A failed model leaves execution-start/prediction evidence without a completion manifest. No canonical test scoring yet. README documents invocation and failure behavior.

Full command used `--basetemp=data/tmp/m039-full-01 -o cache_dir=data/tmp/m039-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m039`: 254 passed in 48.99s, 96.73% coverage. Ruff lint/format passed (96 files). M03.9 locally complete; next is M03.10, one frozen held-out execution, a comprehensive review and targeted verification, report and retention inventory. Hosted CI remains unavailable without separately authorized remote publication; local results will not be represented as hosted results.

## 2026-12-02 ? M03.8 retrospective input sensitivity

M03.7 committed as `467166e`. Added a small paired-policy orchestrator to keep shared scoring targets/scales and explicit cross-policy native/final support. A synthetic all-zero R3 history test verifies the scoring target remains baseline. Reran baseline validation only to establish paired support, without retuning. `.venv/Scripts/python.exe -B scripts/run_forecasting_sensitivity.py data/processed/phase03-validation-v1/frozen-configuration.json data/processed/phase03-sensitivity-validation-v1` took 17.2255509s, Windows lifetime peak working set 560,271,360 bytes. Selected B05 h1 MAE worsened from 4.278308 to 4.400293 under R3 inputs; persistence/daily naive improved modestly. All paired validation keys remain comparable; failures and fallback uses were zero. Full findings and limitations are in report 009. No alpha/model change follows these results.

Full command used `--basetemp=data/tmp/m038-full-01 -o cache_dir=data/tmp/m038-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m038`: 246 passed in 39.42s, 96.88% coverage. Ruff lint/format passed (94 files). M03.8 validation acceptance satisfied; its held-out component waits for M03.10 after M03.9 publication checks. No test scoring yet.

## 2026-12-02 ? M03.7 validation analysis and frozen selection

M03.6 committed as `6a48531`. Added own/common native/fallback-assisted metric and coverage summaries, local weekday/hour errors, geographical zone joins, deterministic validation-only model ranking and actual-result plotting. Executed `.venv/Scripts/python.exe -B scripts/run_forecasting_validation.py data/processed/phase03-validation-v1`: 15.5824623s, Windows lifetime peak working set 356,544,512 bytes. Explicit loading stopped at October; no test targets were scored. Alpha 1.0 and B05 are frozen in configuration digest `60cbff2cfbeaba46e3aa31f42f13856719bb08df0e57a9506189bb5a7b08979b`. B05 h1 MAE 4.278308 versus weekly naive 5.053061 and persistence/SES 5.930819. SES smoothing did not improve validation. All models had complete native/final coverage and no failures/fallbacks on validation. MASE is undefined for training scales in zones 103/104/110, preserved explicitly. Research report 008 records results, counts, timing, lineage, negative finding and interpretation limits. Inspected the generated plot; overlapping SES/persistence lines reflect actual equivalence.

Full command used `--basetemp=data/tmp/m037-full-01 -o cache_dir=data/tmp/m037-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m037`: 245 tests passed in 48.87s with 96.83% coverage. Ruff lint/format passed (89 files). M03.7 locally complete; R3 validation sensitivity next, without retuning. Final held-out scoring remains deferred until M03.10.

## 2026-12-02 ? M03.6 rolling-origin integration

M03.5 committed as `5238e80`. Backtests replay observations only through each origin, fit statistics solely on training, preserve origin/target indices and native/final/fallback/history/failure arrays, and retain unavailable scoring targets. A synthetic exception preserves scheduled rows and records its class. Coverage reports scheduled, boundary, target, native, fallback, final and failed counts with explicit target-available denominators. Tests mutate future observations after a saved origin and verify every earlier model forecast remains unchanged; they also cover all-zone inactive behavior, boundary losses and fall missing rows without temporal compression.

Full command used `--basetemp=data/tmp/m036-full-01 -o cache_dir=data/tmp/m036-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m036`: 244 passed in 41.18s, 96.69% coverage. Ruff lint/format passed (86 files). M03.6 acceptance satisfied locally; M03.7 development/validation analysis and selection freeze next. No test-period model selection or canonical test scoring has occurred.

## 2026-12-02 ? M03.5 SES and representative resource measurement

M03.4 committed as `3c457e3`. Added causal SES with first-available-training initialization, missing-state hold, no evaluation-period late initialization, immutable prediction snapshots and fixed six-alpha global validation selection. Hand calculations and tie/selection/test-period-rejection tests pass. No final model selection has yet been performed. Added standard-library Windows peak/current working-set and Ubuntu peak-RSS measurement, without new dependencies.

`.venv/Scripts/python.exe -B scripts/measure_forecasting.py data/tmp/m035-resource-20261202.json` exercised 16 canonical zones, 5,831 training hours and the first 24 validation hours across six alphas. Model time 0.531011s; total 0.751608s; Windows GetProcessMemoryInfo peak working set 206,110,720 bytes, current 192,233,472 bytes. Peak is process-lifetime resident memory, including imports/loading; it is not total committed memory. Zero spill bytes: no DuckDB spill connection was used. The diagnostic best alpha 0.9 is not a frozen experiment choice and must not substitute for full validation selection.

Full suite with `--basetemp=data/tmp/m035-full-01 -o cache_dir=data/tmp/m035-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m035`, passed 242 tests in 40.05s, 96.50% coverage. Ruff lint/format passed (84 files). Resource evidence precedes expanded workloads. M03.5 locally complete; rolling-origin integration next.

## 2026-12-01 ? M03.4 naive and seasonal baselines

M03.3 committed as `3c6adcc`. Implemented B00-B05, training-only zone/local-calendar means, sequential UTC observation state, unbounded backward persistence with source indices, exact daily/weekly references, native/final separation and direct nonrecursive fallback lookups. Nonfinite/negative model outputs are failures, not fallback candidates. Tests cover gaps, inactive/no-training zones, seasonal values, local calendars across spring DST, future perturbations, immutable previous predictions, invalid updates and terminal fallbacks. Replaced a deprecated pandas DatetimeIndex weekday property after its warning appeared in targeted testing.

Full existing-environment command used `--basetemp=data/tmp/m034-full-01 -o cache_dir=data/tmp/m034-cache-full --cov --cov-report=term -q`, `COVERAGE_FILE=data/tmp/.coverage-m034`: 239 tests passed in 42.84s, 96.71% coverage. Ruff lint/format passed (81 files). No canonical forecasts or test selection performed. M03.4 locally complete; SES and bounded resource measurement follow in M03.5.

## 2026-12-01 ? M03.3 metrics and support safeguards

M03.2 committed as `dfcea02`. Added training-only exact-168h scale calculation, declared common support and pooled/per-zone/macro MAE, RMSE, WAPE, MASE and signed error with explicit undefined reasons and denominators. Tests independently verify known errors, zero-demand/constant zones, empty/failing support, missing seasonal endpoints and exclusion of post-training values. A targeted test exposed list-scale conversion; normalized it to an array before comparison.

Full command used existing Python with `--basetemp=data/tmp/m033-full-02 -o cache_dir=data/tmp/m033-cache-02 --cov --cov-report=term -q` and `COVERAGE_FILE=data/tmp/.coverage-m033`: 236 passed in 50.03s, 96.43% combined coverage. Ruff lint/format passed (79 files). Temporal prediction perturbation tests follow with actual model/backtest code. M03.3 locally complete; M03.4 next.

## 2026-12-01 ? M03.2 canonical loading and temporal protocol

Owner accepted M03.1 (`963ec65`) and authorized autonomous remaining Phase 03 work and local commits. Added immutable settings, explicit policy/month UTC loading with consumed hashes, Arrow schemas, complete key/calendar/mask checks, reference metadata and dense nullable panels. Protocol fixes target splits, horizons and first h-1 boundary exclusions. Direct NumPy declaration uses already locked 2.5.5; `uv lock --check --offline --cache-dir data/tmp/uv-cache` passed with no version changes.

Initial targeted tests caught mixed naive/aware date-range endpoints; corrected to aware endpoints. Full check: `$env:COVERAGE_FILE='data/tmp/.coverage-m032'; .venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/m032-full-02 -o cache_dir=data/tmp/m032-cache-02 --cov --cov-report=term -q` passed 233 tests in 47.25s with 96.13% coverage. Ruff lint and formatting passed. No artificial coverage changes. A bounded canonical January load took 0.064415s, returned 744 by 263 values, 195,672 available targets and 2,152,392 bytes of value/mask arrays. No source reconstruction or Phase 02 writes. M03.2 acceptance satisfied locally; M03.3 next.

## 2026-12-01 · Phase 03 architecture and forecasting specification

The owner accepted read-only onboarding, confirmed no material Phase 02 blocker and authorized M03.1, the `development/phase-03` branch and local commits only. Starting checkout was main at 2808ba6d1a062f0c844704802522ec96a99f7eb1 with a single `.gitignore` addition, `.aider*`, left by the abandoned offline-agent experiment. Removed only that line; `git diff --exit-code -- .gitignore` and `git status --short` then confirmed a clean worktree before branch creation. The sandbox denied Git ref creation; the authorized branch was created through an approved elevated Git invocation. No unrelated changes were present.

Added the Phase 03 plan and forecasting specification, plus ADRs 013-015 covering architecture/input contracts, temporal protocol/baselines, and metrics/support/R3 sensitivity. Updated roadmap and README status. Specified all ten milestones, causal origin semantics, UTC-converted local splits, B00-B06, nonrecursive fallbacks, training-only scaling, support/coverage and prediction/publication schemas. Concrete protocol choices include a small fixed global SES alpha grid selected on validation, no initial final refit, and first `h-1` target-hour exclusions at split boundaries so fitted/selected configurations are available by forecast issuance. These details await owner milestone review.

This is documentation and repository preparation only. No forecasting source code, dependency changes, annual preprocessing, source reconstruction or forecasts were executed. Phase 02 data and historical evidence remain unchanged. Forecasting runtime/memory remain unmeasured; historical Phase 02 results are not new Phase 03 measurements. M03.2 onward awaits owner approval; no push or merge is authorized.

Local verification on Python 3.12.10 passed all 213 existing tests in 48.50 seconds with 95.36% combined statement/branch coverage, above the unchanged 90% gate. Commands were `$env:COVERAGE_FILE = 'data/tmp/.coverage-phase03-m031-20261201'` followed by `.venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/phase03-m031-pytest-20261201 -o cache_dir=data/tmp/phase03-m031-pytest-cache --cov --cov-report=term-missing`; `.venv/Scripts/ruff.exe check --no-cache .`; and `.venv/Scripts/ruff.exe format --check --no-cache .`. Ruff passed with 72 files already formatted. No artificial documentation tests were added. Existing tests generated only ignored regression fixtures/coverage artifacts; these remain subject to normal retention/cleanup approval.

A read-only Python check verified 20 local Markdown links across the eight changed/new documentation files, calculated the four local-to-UTC split boundaries using zoneinfo, and checked the `h-1` boundary-exclusion arithmetic for both evaluation splits and all four horizons. These are specification checks, not execution of future forecasting safeguards. Git whitespace and scope checks passed before the local commit. No hosted CI or remote action was performed.

## 2026-12-01 · Phase 02 final acceptance

The project owner authorized formal closure after targeted independent verification and successful hosted CI. Confirmed that the latest development/phase-02 revision before this documentation change was 5253628f9d26033c1082c2e83597cb3414de19db and that both successful jobs in workflow run 46747470795 report that head SHA. M02.1–M02.10 and Phase 02 are complete.

| Hosted acceptance check | Result | Evidence |
|---|---|---|
| Python 3.12 · windows-latest | Success | [Job 143001096878](https://github.com/C00LOO5/flowcast/actions/runs/46747470795/job/143001096878) |
| Python 3.12 · ubuntu-latest | Success | [Job 143001097592](https://github.com/C00LOO5/flowcast/actions/runs/46747470795/job/143001097592) |

Both jobs passed locked dependency installation, Ruff lint, Ruff formatting, and the complete pytest suite with the existing 90% minimum coverage gate. The [workflow run](https://github.com/C00LOO5/flowcast/actions/runs/46747470795) completed successfully.

The preceding [failed run 46745517625](https://github.com/C00LOO5/flowcast/actions/runs/46745517625) failed during test collection on both operating systems. Both remediation test modules imported scripts.verify_preprocessing, but pytest's console entry point lacked the repository root on sys.path. Earlier python -m pytest checks included that path automatically. Commit 5253628 corrected pytest's pythonpath from src alone to src plus the repository root. This was a shared test-import configuration failure. Dependency installation and Ruff had passed. Local console-entry-point verification then passed 107 targeted tests and all 213 tests, with 95.36% combined coverage.

Acceptance also uses the preserved [targeted independent verification](research/007-phase02-final-verification.md), scoped annual source reconstruction and prior corrected publication repeatability. Historical research, audit, remediation and verification reports remain unchanged. Nonblocking limitations and technical debt remain tracked. This closure updates documentation only. Phase 03 remains unstarted and the development branch awaits a separately authorized merge decision.

Earlier entries below record the state at their respective execution times. This acceptance entry supersedes their outstanding CI and milestone-status statements.

## 2026-12-01 · Hosted CI import-path correction

Owner-supplied Windows and Ubuntu logs for run 46745517625 show the same collection errors in test_remediation.py and test_final_remediation.py, both importing scripts.verify_preprocessing. Dependency installation, Ruff lint and formatting succeeded. The pytest console entry point omitted the repository root from sys.path, while earlier local python -m pytest checks included it. Reproduced locally with .venv/Scripts/pytest.exe --collect-only: 106 tests collected and two ModuleNotFoundError errors for scripts.

Added the repository root alongside src in pytest's configured pythonpath. This is a shared test-import configuration correction. Production code, dependencies, workflow gates and coverage threshold retain their existing definitions. After the change, console collection found all 213 tests. The 107 affected remediation tests passed in 37.18 seconds. The full console-entry-point regression passed 213 tests in 40.25 seconds with 95.36% coverage. Ruff lint and formatting passed. No annual data processing was performed. Hosted results are recorded by the subsequent GitHub Actions run for this correction.

## 2026-12-01 · Final scoped remediation

Read the complete independent re-audit at 005-phase02-independent-reaudit.md. Implemented only N1–N5 and scope-control instructions. Retained ADR 012's supported precision domain. Pair-size filtering precedes financial arithmetic; comparisons remain at the residual's scale. Provenance uses PROJECT_ROOT with null fallback. Verifier contract tests include independently expected scope, and matching/optional metadata rules now have explicit validity checks.

A projected join of source rows and accepted annual R3 groups found zero invalid matching values in each of the twelve months. The original annual targets therefore have no identified target-changing case. Final source reconstruction is the acceptance check before deciding whether any republishing is necessary.

The final verifier passed against data/processed/phase02-remediation-2025-v1 with --expected-year 2025 --expected-policies baseline r3, taking 235.592 seconds and exiting zero. It returned input 48,722,602, excluded 103,257, baseline 48,619,345 and R3 47,935,766. This confirms unchanged annual targets and audits under the corrected computation. No annual publisher rerun was performed. Current hosted Windows and Ubuntu CI remain required and unexecuted because remote publication is outside authorization.

Full Windows regression passed 213 tests in 56.97 seconds with 95.36% coverage using the existing .venv interpreter and a workspace --basetemp. Ruff lint and formatting passed. Added 24 targeted failure/control tests with expected reasons. Recorded genuine fixture-type and Arrow large_string failures and their corrections in the final report. Historical audit and re-audit reports are preserved for committing unchanged.

## 2026-12-01 · Independent audit remediation

Read the complete independent audit and attached owner instructions before changes. The audit remains unchanged with SHA-256 9f900b112dba11e5caf2ff4aa00c9b8eabe2d6671d6d746381ffa6621d6e3cca. The original verification report is retained as historical evidence.

Implemented supported-column projection and rejection of unsupported or case-colliding names, policy-specific preflight, exact decimal residuals, broader quality flags, UTC ordering, source-timezone enforcement, completion-marked publication and source-derived output checking. ADR 012 records the numerical interpretation. Baseline-only runs skip R3 and expose unavailable R3 counts as null.

The monetary scan across twelve files found maximum finite scale two in every component and no distinct subcent values, in 0.791 seconds. Subcent synthetic cases remain supported. All ten components are tested at 0.009, 0.01 and 0.011 residuals, including null and nonfinite rejection.

Direct .venv Python pytest execution with workspace --basetemp passed 189 tests in 29.04 seconds with 95.23% coverage. Ruff lint and formatting passed. Early tests exposed a changed validation-error ordering and incorrect exception expectations in the new rejection tests. These were resolved while preserving the dedicated DataValidationError contract.

January smoke processing completed in 10.341 seconds and source-derived verification passed. Corrected annual output is data/processed/phase02-remediation-2025-v1. The pipeline took 179.164 seconds and produced 73,685,487 bytes. Source-derived verification completed successfully for all twelve months, checking raw/reference hashes, all 108 artifact hashes, complete grids, values, masks, and row audits. Its runtime was not measured separately. The verifier shares production reconstruction functions, with separate synthetic regression fixtures providing semantic checks.

Old-to-corrected comparison took 9.685 seconds. All 48 grid multisets matched in both directions. Excluded row identities and all eight pre-existing quality flags matched in every month. Exact financial checks changed total_amount balance flags in 20 already-rejected groups across January through June, without changing accepted group identities or targets. New raw drop-off flags count 324,266 special IDs and zero missing or unknown IDs. November UTC output now has zero backward steps.

Full-year source/reference identities match the historical manifest. Current Ubuntu execution remains outstanding.

The second corrected publication, data/processed/phase02-remediation-2025-v2, completed in 179.924 seconds at b6cd977 with dirty state true. All 108 actual artifact hashes and bytes matched the first corrected run. All twelve monthly logical metadata dictionaries matched after excluding timings. Comparison and annual coverage CSV/local-count checks took 0.849 seconds. Final full regression passed 189 tests in 25.20 seconds with 95.23% coverage. Ruff passed. The separate remediation report records the evidence and common-function reconstruction limitation. Remaining next action is independent re-audit and owner-authorized current Ubuntu CI execution.

## 2026-12-01 · Autonomous implementation

- M02.10 local acceptance ran the full-year CLI at implementation commit 9401ae5. It processed both variants in 90.390 seconds with unchanged source/reference SHA-256 hashes. The independent verification utility checked all published months in 3.062 seconds. Baseline had 48,619,345 pickups and R3 had 47,935,766, with 683,579 R3 exclusions. Output occupied 72,936,981 bytes. All grid and count checks matched scope-matched EDA. The 2,236-pair and 24-fall-pickup differences are exactly attributable to special pickup zones, verified in a 3.327-second bounded scan.
- Full-year execution found no nonexistent-hour pickups or entirely unobserved existing local hours. January grid hashes and audit bytes matched the independent smoke run. Synthetic repeat executions also matched logically. The 536 broad volume diagnostics all occurred between 01:00 and 05:00. Complete and partial vendor reporting remain unverified.
- Direct command .venv/Scripts/python.exe -m pytest with a unique --basetemp under data/tmp/ passed 106 tests in 6.15 seconds with 96.56% coverage after CLI policy selection and strict-tolerance boundary tests. Direct Ruff lint and formatting checks passed.
- Recovery state is documented in research/002-phase02-verification.md. M02.3–M02.9 are locally verified. M02.10 remains open for current Ubuntu execution. The command wsl.exe --list --quiet reported that WSL is not installed. Publishing code requires owner authorization, so remote CI has not been triggered. Peak process memory and spill high-water usage were not measured. Full-year execution used configured 4GB/four-thread DuckDB resources and sequential months.

- M02.8 added ordered policy/month Parquet storage, raw and reference SHA-256 identities, row-number quality audits, excluded-row reason flags, grouped exclusion counts, R3 group outcomes, and hourly citywide coverage reports. Complete runs publish by same-filesystem rename to a previously absent destination. Synthetic readback and repeat runs preserve logical data and raw hashes. Failure injection verifies unpublished staging cleanup.
- M02.9 added local preprocessing CLI orchestration with year, months, source and destination paths, memory and thread options. CLI success and repeat-destination failure tests pass. The full suite passed 104 tests in 4.85 seconds with 96.84% coverage and Ruff passed.
- Integration initially failed because DuckDB 2.0.1 retains unfinished scalar results before Arrow registration. Explicit connection.complete() calls at registration and source-switch boundaries resolve this behavior. The failed run had 101 passing tests and two failures. Coverage recovered above the unchanged threshold after the fix.
- The January CLI smoke run completed in 6.125 seconds, conserving 3,465,683 baseline pickups and retaining 3,439,936 under R3 after 25,747 exclusions. Raw SHA-256 was unchanged. Available workspace disk was 82.65 GB after the smoke run. Seventy low-volume diagnostics were emitted by the intentionally broad monthly-median heuristic. They include overnight hours and require seasonal/hour-of-week context before interpretation.

- M02.7 derives local labels and UTC intervals from timezone calendars. Synthetic checks cover spring, fall, a second year, leap February, shared coverage, null targets, and nonexistent-hour escalation. The full suite passed 101 tests in 4.07 seconds with 96.25% coverage and Ruff passed.

- M02.6 added observed local counts for both variants and the baseline citywide coverage mask. Conservation is checked against the eligible population and R3 exclusions. The suite passed 96 tests in 3.16 seconds with 96.09% coverage and Ruff passed. ADR 010 records the owner-approved coverage proxy and its limitations.

- M02.5 implements strict R3 grouping within each classified source month, non-null identity keys, ten financial checks, passenger and payment agreement, and positive-record retention. Synthetic tests include nulls, mismatches, larger groups, and the strict tolerance. Full suite passed 95 tests in 3.24 seconds with 96.42% coverage. Ruff passed after formatting. No real-data exclusion decisions have been applied to raw inputs.

- Starting checkout was clean at c7ff76a on development/phase-02. Fresh baseline with uv run --no-sync pytest --cov --cov-report=term-missing passed 84 tests in 2.68 seconds with 98.02% coverage. Ruff lint and formatting passed.
- M02.3 implemented deterministic local discovery, snapshot ID-set validation, staged schema validation, and overlapping eligibility flags with unique excluded-row totals. Full regression passed 87 tests in 2.02 seconds with 96.23% coverage. Ruff passed. A metadata preflight verified 48,722,602 rows across twelve sources. January classification found 3,475,226 input rows and 9,543 unique exclusions, comprising 22 out-of-period and 9,521 special pickups, in a combined preflight and classification check taking 0.170 seconds.
- Sandbox recovery uses the existing .venv/Scripts/python.exe and .venv/Scripts/ruff.exe directly. uv cache writes outside the workspace caused access failures. Direct pytest also encountered inaccessible default temporary directories. A unique --basetemp directory under ignored data/tmp/ resolved fixture writes. The environment and dependency lock are preserved.
- M02.4 implemented overlapping raw-row quality indicators, including affected duplicate rows and negative-fare candidate signals. The full suite passed 88 tests in 3.11 seconds with 96.33% coverage and Ruff checks passed using direct executables.

Record milestone scope, commit or worktree context, commands actually executed, results and elapsed times, applicable limitations, genuine setbacks, and open questions. Attribute historical evidence to its source.

## 2026-12-01 · Phase 00 through M02.2 baseline

- **Phase 00 complete.** Repository and package initialized in `26f8d67`. Subsequent engineering work established CLI, CI, and coverage gates.
- **Phase 01 complete.** Monthly trip acquisition and validation are implemented. Commit `fe89678` captured the [2025 EDA](research/001-exploratory-data-analysis-2025.md) and preprocessing decisions.
- **M02.1 complete.** Commit `f97efe3` added immutable preprocessing settings and managed DuckDB connections with isolated temporary directories.
- **M02.2 complete.** Commit `29e2273` added automated zone lookup download and validation. Reference completeness for preprocessing remains M02.3 work.
- **Historical checks confirmed by the owner.** 84 tests passed, combined statement and branch coverage was 98.02%, and Ruff lint and formatting passed. Windows and Ubuntu CI passed for the preceding main-branch implementation. Exact execution times were not supplied.
- **Independent onboarding evidence.** `python -B -m pytest --collect-only -q -p no:cacheprovider` in the local virtual environment collected 84 tests in 0.51 seconds without executing them. `python -B -m coverage report --rcfile=pyproject.toml` read the existing coverage data and reported 98.02%. The existing HTML report displayed 95%. Ruff lint and formatting checks with `--no-cache` passed. Parquet footers verified all twelve 2025 inputs and 48,722,602 total rows. The CSV contained IDs 1–265. The data inspection did not establish completeness at zone-hour level.
- **Configuration task.** Confirmed the starting branch was `development/phase-02` at `29e2273` with a clean worktree. Added project instructions and planning documentation. The next implementation milestone is M02.3. Source coverage, the appropriate reference contract for later periods, and handling of records with impossible local times remain open. See the [Phase 02 plan](plans/phase-02.md#open-decisions).
