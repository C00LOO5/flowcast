# FlowCast Reproduction Guide

This guide separates lightweight local application usage and verification from
expensive end-to-end preprocessing, training, and decision-optimization
reproduction. A fresh Git clone contains source code, specifications, locked
dependency manifests, and tests, but **not** gitignored raw TLC trip data,
model bundles, SQLite operational databases, or research outputs under `data/`.

## Prerequisites and locked environments

- **Python:** `3.12` managed via `uv` (`uv.lock` for core scientific pipelines;
  `apps/backend/uv.lock` for the backend + `flowcast` editable package).
- **Frontend (only if modifying/testing UI):** Node `24.23.0` (`apps/frontend/.node-version`),
  `npm 11.x`, and Playwright Chromium (`npx playwright install chromium --only-shell`).
- **Baseline dependency installation:**

```powershell
uv sync --locked
uv sync --project apps/backend --locked
```

On Windows sandboxed environments, repository scripts invoke `.venv/Scripts/python.exe`
and `apps/backend/.venv/Scripts/python.exe`; on Linux/macOS use `.venv/bin/python`
and `apps/backend/.venv/bin/python`.

- **Optional solver for reference MILP/LP verification (Workflow D):** HiGHS via
  `highspy` is already pinned in `uv.lock`; standard application startup and
  read-only verification require **zero** MILP/LP calls.

---

## Workflow A — Run the existing application using retained artifacts

**Purpose:** Launch the FastAPI loopback backend and compiled React dashboard
across all five views (`/explore`, `/forecast`, `/evidence`, `/operations`,
`/decisions`) using retained local artifacts.

**Required artifacts:** Owner-authorized local copy of retained `data/raw/`,
`data/reference/`, `data/processed/`, and `data/operations/phase06/` matching
the digests in `runtime-catalog.json` (`300` pinned catalog files, `43`
capabilities). Import safely into a workspace without overwriting existing files:

```powershell
uv run --project apps/backend --locked python -m flowcast_app import --source-workspace path/to/owner-local-artifacts
uv run --project apps/backend --locked python -m flowcast_app verify
```

**Launch command and resource footprint (~5s startup, ~350–400 MB RSS):**

```powershell
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Open `http://127.0.0.1:8000` (application), `http://127.0.0.1:8000/decisions`
(Decision Allocation — Simulation), or `http://127.0.0.1:8000/docs` (OpenAPI UI).
For frontend unit/browser verification on synthetic API fixtures (zero retained
artifacts needed):

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run format:check
npm --prefix apps/frontend test
npm --prefix apps/frontend run build
npm --prefix apps/frontend run test:browser
```

---

## Workflow B — Reproduce preprocessing and forecasting from raw data

**Data acquisition sources:** Public NYC Taxi and Limousine Commission (TLC)
Yellow Taxi monthly Parquet trip records (`2025-01`–`2026-03`) and official NYC
taxi-zone boundaries/lookup tables (`263` mapped zones, IDs `264`–`265` excluded).
Existing ingestion helpers include `scripts/acquire_phase04_2026.py`,
`scripts/acquire_application_geography.py`, and CLI subcommands under
`python -m flowcast.cli`.

**Measured resources and runtime expectations (expensive workflow):**

- **Preprocessing (DuckDB out-of-core aggregation):** Q1 2026 baseline (`11.08M`
  rows) measured `17.55s` wall time and `1.12 GiB` peak RSS (`1,205,932,032`
  bytes); full 12-month 2025 verification (`48.72M` rows) took `244.50s`.
- **Statistical baselines (`B00`–`B06`, 7 models x 4 horizons):** `52.01s`
  pipeline time, `786 MiB` peak RSS (`824,418,304` bytes), producing
  `250.8 MB` under `data/processed/phase03-test-v1`.
- **ML training (`15` full-2025 Stage C refits: Ridge, L1, Poisson, U01):**
  `1,788.79s` (~30 minutes) summed wall time sequentially at `4` CPU threads,
  maximum native peak RSS `3.65 GiB` (`3,920,965,632` bytes), requiring
  `>= 3 GiB` free system memory and configurable workspace spill directories
  under `data/tmp/`. Exact outputs live in `data/processed/phase04-stage-b-v1/`,
  `phase04-stage-c-v1/`, and `phase04-baseline-2026-q1-v1/`.

Note: Existing completed experiment ledgers (`55/55` fits) and immutable
manifests reject accidental re-execution unless written to fresh destination
paths under a newly authorized run configuration. Do **not** rerun completed
annual preprocessing or training inside an existing sealed publication root.

---

## Workflow C — Inspect and verify existing scientific results

**Purpose:** Audit hashes, reconstruct metrics independently from saved Parquet/JSON
publications, verify documentation arithmetic/links, and run automated regression
tests with **zero** solver calls and **zero** training calls.

**Lightweight checks on any checkout (seconds to minutes):**

```powershell
# Ruff lint & formatting
uv run ruff check .
uv run ruff format --check .

# Documentation relative links, calendar DST arithmetic, rational equations, whitespace
uv run python -B scripts/check_documentation.py

# OpenAPI-to-TypeScript contract parity
uv run --project apps/backend --locked python -B scripts/export_application_contracts.py --check

# Scientific suite and combined backend+scientific 90% branch-coverage gate
uv run --project apps/backend --locked python -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --basetemp=data/tmp/repro-pytest -o cache_dir=data/tmp/repro-cache
```

Note: In a clean Git checkout without local ignored Phase 07 data, `1` test
(`test_blocked_p08_case_identity_is_the_assessment_record`) skips automatically
because it inspects a retained local P08 diagnostic JSON.

**Retained-artifact verification & independent metric reconstruction (requires local `data/processed/`):**

```powershell
# Preprocessing & forecasting verification
uv run python -B scripts/verify_preprocessing.py data/processed/phase02-remediation-2025-v1 --expected-year 2025 --expected-policies baseline r3
uv run python -B scripts/verify_forecasting.py data/processed/phase03-test-v1
uv run python -B scripts/verify_phase04.py

# Operational checkpoint & HTTP API verification
uv run --project apps/backend --locked python -B scripts/verify_operational_foundation.py
uv run --project apps/backend --locked python -B scripts/verify_application_http.py

# Decision partition manifest & hash check (~9s, zero solver calls)
uv run python -B scripts/verify_decision_metrics.py --verify-only

# Independent exact rational reconstruction of specific partitions to a fresh directory
uv run --project apps/backend --locked python -B scripts/verify_decision_metrics.py --groups D01 --output-dir data/tmp/repro-metrics-d01

# Consolidate already-reconstructed partition summaries to a fresh file
uv run python -B scripts/consolidate_decision_metrics.py --output data/tmp/repro-consolidated.json
```

Original sealed Checkpoint C copies remain preserved intact under
`data/processed/phase07c-completion-v1/` and
`data/processed/phase07c-final-execution-v1/`; the tracked scripts under
`scripts/` replicate their independent DuckDB + `Fraction` verification logic
cleanly into caller-specified `--output` / `--output-dir` destinations.

---

## Workflow D — Reproduce decision-allocation experiments (where inputs exist)

**Purpose:** Run bounded synthetic/pilot allocation benchmarks (`P01`–`P08`, `H01`)
against the specialized optimizer (`scripts/run_decision_research.py`).

**Prerequisites:** Retained Q1 2026 baseline targets, statistical summaries,
point/quantile predictions (`phase04-stage-c-v1/` and `phase03-test-v1/`),
frozen `263`-zone scenario statistics, at least `3 GiB` free system memory,
and disk headroom (`>= 30 GiB` pre-admission guard for full research runs).

**Bounded runtime expectations:**

- Synthetic unit & exact-enumeration controls run in seconds via
  `pytest tests/decision/` on any checkout.
- The full `10`-group frozen comparative research across `351` partitions
  (`35,380` physical decisions, `9,304,940` evaluated rows) plus `1,631` MILP
  cross-checks and independent reconstruction consumed `13,941.07s` (~3.87 hours)
  cumulative CPU wall time within a `18,000s` guard envelope.
- Historical Phase 07 solver-recovery manifests (`phase07c-*`) are archival
  provenance only and are **not** required for bounded verification or
  application usage.

**Clean-checkout limitation:** Workflows A (live artifact serving), C
(retained-artifact verifiers), and D (full Q1 research runs) require the
retained `data/raw/`, `data/reference/`, and `data/processed/` files imported via
`python -m flowcast_app import`; clean Git clones support only unit/contract/
browser test suites, documentation checks, and synthetic decision tests without
importing or reconstructing those datasets.
