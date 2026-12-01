# FlowCast development log

## 2026-12-01 · Autonomous implementation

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
