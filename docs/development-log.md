# FlowCast development log

Record milestone scope, commit or worktree context, commands actually executed, results and elapsed times, applicable limitations, genuine setbacks, and open questions. Attribute historical evidence to its source.

## 2026-12-01 · Phase 00 through M02.2 baseline

- **Phase 00 complete.** Repository and package initialized in `26f8d67`. Subsequent engineering work established CLI, CI, and coverage gates.
- **Phase 01 complete.** Monthly trip acquisition and validation are implemented. Commit `fe89678` captured the [2025 EDA](research/001-exploratory-data-analysis-2025.md) and preprocessing decisions.
- **M02.1 complete.** Commit `f97efe3` added immutable preprocessing settings and managed DuckDB connections with isolated temporary directories.
- **M02.2 complete.** Commit `29e2273` added automated zone lookup download and validation. Reference completeness for preprocessing remains M02.3 work.
- **Historical checks confirmed by the owner.** 84 tests passed, combined statement and branch coverage was 98.02%, and Ruff lint and formatting passed. Windows and Ubuntu CI passed for the preceding main-branch implementation. Exact execution times were not supplied.
- **Independent onboarding evidence.** `python -B -m pytest --collect-only -q -p no:cacheprovider` in the local virtual environment collected 84 tests in 0.51 seconds without executing them. `python -B -m coverage report --rcfile=pyproject.toml` read the existing coverage data and reported 98.02%. The existing HTML report displayed 95%. Ruff lint and formatting checks with `--no-cache` passed. Parquet footers verified all twelve 2025 inputs and 48,722,602 total rows. The CSV contained IDs 1–265. The data inspection did not establish completeness at zone-hour level.
- **Configuration task.** Confirmed the starting branch was `development/phase-02` at `29e2273` with a clean worktree. Added project instructions and planning documentation. The next implementation milestone is M02.3. Source coverage, the appropriate reference contract for later periods, and handling of records with impossible local times remain open. See the [Phase 02 plan](plans/phase-02.md#open-decisions).
