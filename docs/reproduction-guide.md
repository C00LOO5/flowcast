# FlowCast reproduction guide

Use the clean-checkout checks for day-to-day development, Workflow A to run the dashboard on retained artifacts, and Workflows B and D for full scientific reproduction. A fresh clone includes source code, specifications, locked dependencies, and tests. Raw TLC trip records, trained models, operational databases, and completed publications under `data/` are kept separately.

## Prerequisites and locked environments

FlowCast uses separate locked environments so application work cannot disturb the scientific pins:

- Python 3.12 managed with `uv` (`uv.lock` for the scientific pipelines, `apps/backend/uv.lock` for the FastAPI backend plus `flowcast` as an editable dependency).
- Node.js `24.23.0` (`apps/frontend/.node-version`) or a later Node 24 release, and npm 11. The browser tests also need Playwright Chromium.
- HiGHS (via `scipy.optimize` in the transitively pinned `scipy==1.18.1`) only if you run reference MILP/LP verification in Workflow D. Startup and read-only verification never call a solver.

Install the Python environments from the repository root:

```powershell
uv sync --locked
uv sync --project apps/backend --locked
```

On Windows, the installed interpreters live at `.venv/Scripts/python.exe` (science) and `apps/backend/.venv/Scripts/python.exe` (backend). On Linux and macOS, use `.venv/bin/python` and `apps/backend/.venv/bin/python`.

---

## Workflow A — Run the existing application using retained artifacts

This workflow starts the loopback FastAPI server and compiled React dashboard across all five views (`/explore`, `/forecast`, `/evidence`, `/operations`, and `/decisions`) using retained local artifacts.

Point the import command at a local copy of the files listed in `runtime-catalog.json` (300 pinned files across 43 capabilities). The catalog covers the observation, model, evaluation, geography, operational, and decision artifacts each view needs. Import verifies file digests and skips files that are already valid:

```powershell
uv run --project apps/backend --locked python -m flowcast_app import --source-workspace path/to/retained-artifacts
uv run --project apps/backend --locked python -m flowcast_app verify
```

Then build the production frontend and start the server:

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Open `http://127.0.0.1:8000` for the dashboard, `http://127.0.0.1:8000/decisions` for Decision Allocation (Simulation), or `http://127.0.0.1:8000/docs` for OpenAPI docs. For synthetic unit and browser checks without retained artifacts, see the [frontend guide](../apps/frontend/README.md).

---

## Workflow B — Reproduce preprocessing and forecasting from raw data

Source data comes from the public NYC Taxi and Limousine Commission (TLC) Yellow Taxi monthly Parquet files (`2025-01` through `2026-03`) and the official NYC taxi-zone lookup and boundaries (263 mapped zones; IDs 264 and 265 are excluded). Ingestion helpers live in `scripts/acquire_phase04_2026.py`, `scripts/acquire_application_geography.py`, and `python -m flowcast.cli`.

Measured runtime and memory from the completed runs:

- DuckDB out-of-core preprocessing took 17.55 s and 1.12 GiB peak RSS (`1,205,932,032` bytes) on Q1 2026 (11.08M rows), and 244.50 s on full-year 2025 (48.72M rows).
- Statistical baselines (`B00`–`B06`, 7 models across 4 horizons) took 52.01 s and 786 MiB peak RSS (`824,418,304` bytes), writing 250.8 MB under `data/processed/phase03-test-v1`.
- The 15 full-2025 Stage C ML refits (Ridge, L1, Poisson, and U01) totaled 1,788.79 s (~30 minutes) run sequentially on 4 CPU threads, peaking at 3.65 GiB RSS (`3,920,965,632` bytes). The [Stage C runner](../scripts/run_ml_stage_c.py) checks for at least 4 GiB of free system RAM before starting. Spill directories go under `data/tmp/`, and outputs go under `data/processed/phase04-stage-b-v1/`, `phase04-stage-c-v1/`, and `phase04-baseline-2026-q1-v1/`.

The original fit ledger is full at 55/55 fits. For an authorized reproduction, create a new run configuration and write to fresh output directories; leave the sealed 2025 preprocessing and training publications read-only.

---

## Workflow C — Inspect and verify existing scientific results

You can verify hashes and reconstruct metrics from saved Parquet and JSON files without training or calling a solver. The clean-checkout checks below also test docs and ordinary regressions (some of which run small synthetic fits or solver calls).

### Lightweight checks (any checkout)

```powershell
# Ruff lint and formatting
uv run ruff check .
uv run ruff format --check .

# Relative Markdown links, DST calendar arithmetic, rational equations, and whitespace
uv run python -B scripts/check_documentation.py

# OpenAPI-to-TypeScript contract parity
uv run --project apps/backend --locked python -B scripts/export_application_contracts.py --check

# Scientific and backend tests with the 90% combined statement-and-branch coverage gate
uv run --project apps/backend --locked python -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --basetemp=data/tmp/repro-pytest -o cache_dir=data/tmp/repro-cache

# Frontend formatting, unit tests, and production build
npm --prefix apps/frontend ci
npm --prefix apps/frontend run format:check
npm --prefix apps/frontend test
npm --prefix apps/frontend run build
```

Without ignored local Phase 07 data, one test (`test_blocked_p08_case_identity_is_the_assessment_record`) skips automatically because it reads a retained P08 diagnostic JSON file.

### Retained-artifact checks (requires local `data/processed/`)

```powershell
# Preprocessing and forecasting checks
uv run python -B scripts/verify_preprocessing.py data/processed/phase02-remediation-2025-v1 --expected-year 2025 --expected-policies baseline r3
uv run python -B scripts/verify_forecasting.py data/processed/phase03-test-v1
uv run python -B scripts/verify_phase04.py

# Application catalog, artifact digests, and default frozen-bundle compatibility
uv run --project apps/backend --locked python -m flowcast_app verify

# Decision partition manifest and hash check (~9-12 s, zero solver calls)
uv run python -B scripts/verify_decision_metrics.py --verify-only

# Independent exact-rational reconstruction of one group into a fresh directory
uv run --project apps/backend --locked python -B scripts/verify_decision_metrics.py --groups D01 --output-dir data/tmp/repro-metrics-d01

# Consolidate retained summaries with the official TLC borough lookup
uv run python -B scripts/consolidate_decision_metrics.py --reference data/raw/taxi_zone_lookup.csv --output data/tmp/repro-consolidated.json
```

The `borough_service` field in the consolidated JSON should match the [Phase 07 correction artifact](research/phase07-borough-service-correction.json) (the sealed historical consolidation stays untouched for provenance). In `--verify-only` mode, the partition verifier checks a saved metric summary's partition marker digest when present, and otherwise checks the members listed in the partition manifest.

Sealed copies live under `data/processed/phase07c-completion-v1/` and `data/processed/phase07c-final-execution-v1/`. Always pass fresh output paths to reconstruction and consolidation commands.

The [Phase 06 process-crash harness](../scripts/verify_operational_process_crashes.py) spawns worker subprocesses and checks recovery after abrupt exit at four transaction boundaries. Its retained `process-crash-contracts.json` sits under `data/processed/phase06c-verification-v1/`. To rerun it in a separate verification workspace, install the locked backend environment, create that directory as a fresh output path, and run from the repository root:

```powershell
uv run --project apps/backend --locked python -B scripts/verify_operational_process_crashes.py
```

Ordinary in-process regression tests cover related durability rules. See the [operational experiments report](research/028-phase06-operational-experiments.md) for the exact scope of the subprocess check.

---

## Workflow D — Reproduce decision-allocation experiments (where inputs exist)

`scripts/run_decision_research.py` runs bounded allocation experiments (`P01`–`P08`, `H01`) with the exact priority-queue optimizer. It expects the retained Q1 2026 baseline targets, statistical summaries, point and quantile predictions (`phase04-stage-c-v1/` and `phase03-test-v1/`), frozen 263-zone scenario statistics, at least 3 GiB of free RAM, and at least 30 GiB of free disk for full research runs.

What to expect for runtime:

- Synthetic unit tests and exact-enumeration checks in `pytest tests/decision/` finish in seconds on any checkout.
- The completed 10-group study spanned 351 partitions, 35,380 physical decisions, and 9,304,940 evaluated rows. It made 1,631 cumulative MILP calls and charged 13,941.07 s against an 18,000 s guard budget (covering research runs, a 300 s interruption reserve, and independent metric reconstruction). See the [decision completion report](research/050-phase07-checkpoint-c-completion.md).
- The dashboard reads the cataloged decision publications directly, and the partition verifier in Workflow C works off the retained execution freeze and saved metric summaries. Solver recovery records document how the original run was executed.

On a clean checkout, you can run the documentation check plus synthetic unit, contract, and browser tests right away. Use Workflow A to set up serving with retained artifacts. The retained-artifact checks in Workflow C and research runs in Workflow D need the local inputs named above, and Workflow B covers acquiring the raw data and reference files.
