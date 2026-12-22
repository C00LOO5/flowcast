# FlowCast

FlowCast forecasts recorded NYC Yellow Taxi pickups by zone and hour. It uses those forecasts in two ways: a historical replay that studies delayed outcomes and drift, and a stylized simulation that compares hourly capacity allocations. The study covers 59,799,808 source trip rows from January 2025 through March 2026 across 263 official taxi zones, including Newark Airport.

## What it does

- Aggregates trip records in DuckDB into hourly UTC zone panels while tracking source coverage gaps and daylight-saving transitions.
- Trains statistical baselines, Ridge, LightGBM, and marginal quantile models for direct forecasts at 1, 3, 6, and 24 hours (quantiles at 1 hour only).
- Replays historical arrivals in SQLite with simulated delays and missing records to monitor drift, data quality, and delayed forecast errors.
- Allocates simulated hourly capacity with an exact priority-queue optimizer under an adjustment budget, running in `O(Z + B log Z)` comparisons plus exact rational arithmetic (for `Z` zones and budget `B`).
- Serves a five-view React dashboard through a local FastAPI process using retained artifacts.

## Architecture

```mermaid
flowchart LR
    TLC["TLC trip records and zones"] --> Prep["DuckDB zone-hour panels"]
    Prep --> Models["Statistical and ML forecasts"]
    Models --> Eval["Chronological evaluation"]
    Eval --> Ops["SQLite replay and drift alerts"]
    Eval --> Opt["Simulated capacity allocation"]
    Prep --> API["FastAPI and retained artifacts"]
    Eval --> API
    Ops --> API
    Opt --> API
    API --> Web["React, MapLibre, and ECharts"]
```

The [architecture and methodology guide](docs/architecture-and-methodology-guide.md) maps each box above to its source files and specification.

## Main research results

| Evaluation | Result |
|---|---|
| Reserved Q1 2026 forecast evaluation (Experiment B) | ML03 cut one-hour MAE by **32.48%** against the preselected B05 baseline (3.25 vs 4.81 across 567,817 zone-hours). |
| Late-2025 baseline evaluation | Validation-selected B05 trailed persistence on one-hour MAE (6.02 vs 5.74). |
| Retrospective Q1 2026 allocation (D00) | In the simulation, P03 covered 62.90% of recorded pickups versus 58.84% for P01, a gain of about **4.07 percentage points**. Across all scenarios, the study evaluated 35,380 physical policy-epoch allocations (counting the P04/P06 alias once). |
| Allocation sensitivity | Proportional allocation earned higher realized utility in the primary low-penalty case. Exact optimization earned higher realized utility under scarce capacity with ML03 and in the high-penalty case. |

Q1 2026 was held back for prospective forecasting evaluation based on the author's reported lack of prior look at the data or outcomes; that non-exposure was not independently verified. The allocation study later reused the completed forecasts and outcomes retrospectively. See the [consolidated research report](docs/research/053-flowcast-consolidated-final-report.md) for full findings and caveats, and the [Phase 07 reporting erratum](docs/research/phase07-reporting-erratum.md) for the corrected borough totals and utility transcription.

## Screenshots

![Explore view showing official taxi zones and pickup history](docs/assets/screenshots/01-explore.png)
![Forecast and Replay view comparing retained predictions](docs/assets/screenshots/02-forecast-replay.png)
![Evidence and Provenance view showing the reserved forecast benchmark](docs/assets/screenshots/03-evidence-provenance.png)
![Operations view inspecting the bounded replay run](docs/assets/screenshots/04-operations-simulation.png)
![Decision Allocation view comparing retrospective results](docs/assets/screenshots/05-decision-allocation.png)

## Quick start

### Development and tests (clean checkout)

You need Python 3.12 with `uv`, Node.js 24.23.0 or a later Node 24 release, and npm 11. A fresh clone includes source code, dependency locks, and tests; raw TLC files, trained models, publications, and operational databases are kept separately.

Run these commands from the repository root:

```powershell
uv sync --locked
uv sync --project apps/backend --locked
npm --prefix apps/frontend ci
uv run --project apps/backend --locked python -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --basetemp=data/tmp/quickstart-pytest
npm --prefix apps/frontend test
```

### Run the dashboard with retained artifacts

Follow [Workflow A](docs/reproduction-guide.md#workflow-a--run-the-existing-application-using-retained-artifacts) to import and check a local copy of the retained artifacts. Once those files and the Python environments are in place, build the frontend and start the server:

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Then open [the local dashboard](http://127.0.0.1:8000) or [the API docs](http://127.0.0.1:8000/docs).

### Full scientific reproduction

The [reproduction guide](docs/reproduction-guide.md) walks through downloading raw TLC data, preprocessing, training, read-only verification, and running the decision experiments. Full reproduction takes the original data files and far more time, RAM, and disk than the tests or local dashboard.

## Limitations

- Recorded pickups count fulfilled trips only. Latent demand and unmet requests are unobserved.
- Simulated capacity is a stylized hourly allocation. Real vehicles, routing, travel times, and dollar savings are outside the model.
- Operational findings come from historical replay with controlled faults, and quantile intervals cover marginal uncertainty per zone-hour rather than joint uncertainty across zones.

## Where to read next

- [Backend operator guide](apps/backend/README.md) and [frontend guide](apps/frontend/README.md)
- [Architecture decisions](docs/architecture-decisions.md) and [remaining technical debt](docs/technical-debt.md)
- [Research reports and historical evidence](docs/research/README.md)

The source code is MIT-licensed ([LICENSE](LICENSE)). Upstream terms still apply to the NYC TLC trip records and taxi-zone files.
