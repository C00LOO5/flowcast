# FlowCast

**Urban Mobility Forecasting, Operational Drift Monitoring, and Constrained Decision Simulation**

FlowCast is an end-to-end research and engineering platform that predicts
hourly NYC Yellow Taxi pickups across `263` taxi zones, simulates streaming
operational replay and statistical drift detection, and evaluates how demand
forecasts affect constrained zone-level capacity allocation.

## Motivation and problem statement

Short-term urban mobility systems rarely stop at a raw forecast table. In
practice, teams have to handle timezone transitions cleanly, guard against
temporal data leakage, monitor delayed outcomes and feature drift, and make
reallocation decisions when moving capacity across zones carries explicit costs.
FlowCast addresses the full loop reproducibly on public NYC Taxi and Limousine
Commission (TLC) records (`2025-01`–`2026-03`, `59,799,808` source trip rows).

## Core capabilities

- **DuckDB preprocessing (`flowcast.preprocessing`):** Aggregates raw trip
  records onto consecutive UTC zone-hour panels `[t, t+1h)` across all `263`
  mapped taxi zones (including Newark Airport EWR `1`; excluding special IDs
  `264`/`265`), with explicit coverage masks and daylight-saving ambiguity flags.
- **Forecasting & uncertainty (`flowcast.forecasting`):** Compares `7`
  statistical baselines (`B00`–`B06`), Ridge regression (`ML01`), LightGBM L1
  (`ML02`), LightGBM Poisson (`ML03`), and `1`-hour quantile estimators (`U01`
  `q10`/`q50`/`q90`) across direct horizons `h in {1, 3, 6, 24}` using causal
  lookback windows `[o - 671h, o]`.
- **Operational replay & monitoring (`flowcast_app.operations`):** Simulates
  historical event arrival (`duplicates`, `delays`, `drops`, `outages`),
  delayed `7`-day outcome maturation, Base-2 Jensen–Shannon distribution
  monitoring, and durable human-acknowledged alerts in SQLite WAL storage.
- **Decision-allocation simulation (`flowcast.decision`):** Solves constrained
  hourly capacity reallocation (`sum(x) = C`, `L1` budget `B`, adjustment penalty
  `lambda`) in `O(Z log Z)` using an exact priority-queue optimizer cross-checked
  against HiGHS MILP/LP references across `620` fixed cases.
- **Local web workspace (`apps/backend`, `apps/frontend`):** Loopback FastAPI
  service + offline-capable React/TypeScript application (MapLibre GL + ECharts)
  spanning five interactive views.

## Architecture overview

```mermaid
flowchart LR
    TLC["TLC Parquet + Taxi Zones (263)"] --> Prep["DuckDB Preprocessing (UTC Grid + Audits)"]
    Prep --> Models["Baselines (B00-B06) + ML (ML01-ML03, U01)"]
    Models --> Eval["Chronological Evaluation (2025 & Q1 2026)"]
    Eval --> Ops["SQLite WAL Replay & Drift Alerts"]
    Eval --> Opt["Exact Priority-Queue Allocator (P01-P08, H01)"]
    Prep --> API["FastAPI Loopback Server (flowcast_app)"]
    Eval --> API
    Ops --> API
    Opt --> API
    API --> Web["React + Vite 5-View UI (/explore .. /decisions)"]
```

For a component-by-component breakdown and code reading order, see the
[Architecture and Methodology Guide](docs/architecture-and-methodology-guide.md).

## Dataset and geographical scope

- **Training / historical period:** `2025-01`–`2025-12` (`48,722,602` input rows,
  `48,619,345` baseline fulfilled pickups; `526` fall DST-ambiguous zone-hours
  preserved as explicitly unavailable).
- **Generalization period:** Q1 2026 (`2026-01`–`2026-03`, `11,077,206` input
  rows, `11,059,964` fulfilled pickups across `567,817` complete zone-hours).
- **Spatial units:** Official NYC TLC taxi-zone geometry (`263` mapped zones
  spanning all five NYC boroughs plus Newark Airport).

## Selected quantitative results

| Benchmark | Primary comparison | Measured result |
|---|---|---|
| Q1 2026 forecasting (`Experiment B`) | `ML03` Poisson vs preselected `B05` (`1h` MAE) | **`3.25` vs `4.81` (`32.48%` reduction across `567,817` keys)**; narrows to `17.92%` (`3h`), `10.91%` (`6h`), `7.77%` (`24h`) |
| Historical 2025 baseline test | `B05` vs `B02`/`B06` persistence (`1h` MAE) | Negative reversal: validation-selected `B05` (`6.02`) trailed persistence (`5.74`) |
| Q1 2026 `U01` `h1` intervals | Empirical `[q0.1, q0.9]` coverage (`80%` nominal) | `85.66%` pooled, but `79.01%` in high-activity zones (`>10` pickups/h) |
| Primary decision Q1 (`D00`, `2,159` epochs) | `ML03 - B05` under exact allocator (`P06 - P05`) | **`+61,842` served proxies / `+56,841.7 J` net utility** |
| Algorithm sensitivity (`D00` vs `D01`, `D07`) | Exact vs proportional allocation (`P06 - P03`) | Proportional wins baseline low-penalty `D00` (`-30,527.1 J`); exact wins scarce `ML03` `D01` (`+2,204.3 J`) and high-penalty `D07` (`+95,212.0 J`) |
| Marginal quantile sensitivity (`S01`, `503` epochs) | `q50` vs `q10` and `q90` exact allocation | `q50` leads `q10` (`+15,321.3 J`) and `q90` (`+22,413.3 J`) |

Full experimental methodology, tables, and figures live in the
[Consolidated Final Research Report](docs/research/053-flowcast-consolidated-final-report.md).

## Application screenshots

All screenshots below were captured locally from the running application backed
by retained publications:

![Explore view showing 263 NYC taxi zones and pickup history](docs/assets/screenshots/01-explore.png)
![Forecast and Replay view comparing ML03 predictions](docs/assets/screenshots/02-forecast-replay.png)
![Evidence and Provenance view displaying Experiment B benchmark reference](docs/assets/screenshots/03-evidence-provenance.png)
![Operations simulation view inspecting bounded replay run R02](docs/assets/screenshots/04-operations-simulation.png)
![Decision Allocation view displaying retrospective Q1 policy comparisons](docs/assets/screenshots/05-decision-allocation.png)

## Quick start

1. Install locked Python environments from the repository root:

```powershell
uv sync --locked
uv sync --project apps/backend --locked
```

2. Import an owner-authorized local copy of the retained `data/` artifacts and
   verify catalog integrity (`a fresh clone contains code, locks, and synthetic tests only`):

```powershell
uv run --project apps/backend --locked python -m flowcast_app import --source-workspace path/to/owner-local-artifacts
uv run --project apps/backend --locked python -m flowcast_app verify
```

3. Start the local loopback application (`127.0.0.1:8000`) and open `/explore`
   or `/decisions`:

```powershell
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

4. Run the lightweight verification and test suite (zero network or raw data
   required; `1` local-artifact diagnostic test skips automatically on clean checkouts):

```powershell
uv run ruff check .
uv run --project apps/backend --locked python -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --basetemp=data/tmp/pytest -o cache_dir=data/tmp/cache
npm --prefix apps/frontend run build
```

See the [Reproduction Guide](docs/reproduction-guide.md) for separate live-app,
raw-preprocessing, metric-verification, and decision-simulation workflows.

## Repository navigation

- `src/flowcast/` — Core scientific package (`preprocessing/`, `forecasting/`,
  `decision/`, `ingestion.py`, `validation.py`, `cli.py`).
- `apps/backend/` — FastAPI loopback API, SQLite operational replay engine, and
  decision-service adapters (`apps/backend/README.md`).
- `apps/frontend/` — React/TypeScript/Vite five-view UI (`apps/frontend/README.md`).
- `scripts/` — CLI entrypoints for preprocessing, training, evaluation, contract
  export, and independent verification/consolidation.
- `tests/` & `apps/backend/tests/` — Synthetic scientific, API, operational,
  and decision test suites.
- `docs/` — Domain specifications, ADRs (`docs/decisions/`), milestone records,
  guides, and research reports (`docs/research/`).

## Key documentation

- [Architecture and Methodology Guide](docs/architecture-and-methodology-guide.md) — Complete first-principles walkthrough and source-code reading order.
- [Reproduction Guide](docs/reproduction-guide.md) — Step-by-step workflows, resource requirements, and clean-checkout prerequisites.
- [Consolidated Final Research Report](docs/research/053-flowcast-consolidated-final-report.md) — Self-contained quantitative findings across all phases.
- [Portfolio and Interview Guide](docs/portfolio-and-interview-guide.md) — Summary descriptions, resume bullets, `5`-minute demo path, and interview Q&A pointers.
- [Roadmap](docs/roadmap.md), [Development Log](docs/development-log.md), and [Technical Debt](docs/technical-debt.md).

## Honest scope and limitations

- **Fulfilled pickups, not latent demand:** Models predict recorded Yellow Taxi
  pickups; zero or unserved requests do not measure unobserved demand.
- **Chronological evaluation boundaries:** `Experiment B` (`Q1 2026`) was
  evaluated once under a pre-outcome freeze; Phase 07 decision experiments reuse
  those completed Q1 outputs retrospectively.
- **Simulated capacity, not physical fleet dispatch:** Zone allocations renew
  hourly under simplified `L1` adjustment penalties without modeling streets,
  routing, or real-world operational cost savings.
- **Historical operational replay:** Operational monitoring was validated through
  deterministic SQLite replay and controlled fault injection rather than live
  production ingestion.
- **Marginal uncertainty:** `U01` intervals are independent marginal quantile
  estimates per zone-hour and do not establish joint citywide calibration or
  formal statistical significance.

## License

FlowCast source code is licensed under [LICENSE](LICENSE). NYC TLC trip data
and official taxi-zone geometries remain governed by their upstream source terms.
