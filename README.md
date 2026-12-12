# FlowCast

FlowCast forecasts recorded NYC Yellow Taxi pickups per zone and hour. It uses
those forecasts to study delayed outcomes, operational drift, and how forecast
quality affects simulated capacity allocation. The research used 59,799,808
source trip rows from January 2025 through March 2026 and 263 official taxi zones,
including Newark Airport.

## Capabilities

- DuckDB builds audited UTC zone-hour panels with explicit treatment of source
  coverage and daylight-saving transitions.
- Statistical baselines, Ridge, LightGBM, and marginal quantile models support
  direct forecasts at 1, 3, 6, and 24 hours, with quantiles at 1 hour.
- SQLite operational replay simulates delayed and missing events and monitors
  drift, data quality, and delayed forecast performance.
- An exact priority-queue optimizer allocates simulated hourly capacity subject
  to an adjustment budget. It uses `O(Z + B log Z)` comparisons, plus the cost of
  exact rational arithmetic, where `Z` is the number of zones and `B` is the
  adjustment budget.
- A local FastAPI and React workspace serves five views from retained artifacts.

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

The [architecture and methodology guide](docs/architecture-and-methodology-guide.md)
links each component to its implementation and specification.

## Main research results

| Evaluation | Result |
|---|---|
| Separately reserved Q1 2026 forecasting evaluation (Experiment B) | ML03 reduced one-hour MAE by **32.48%** against the preselected B05 baseline (3.25 vs 4.81 on 567,817 zone-hours). |
| Historical late-2025 baseline evaluation | Validation-selected B05 trailed persistence on one-hour MAE (6.02 vs 5.74). |
| Retrospective Q1 2026 allocation (D00) | P03 served about **4.07 percentage points** more of the recorded pickup proxy than P01 (62.90% vs 58.84%). The decision research evaluated 35,380 physical policy-epoch allocations across all scenarios, counting the P04/P06 alias once. |
| Allocation sensitivity | Proportional allocation achieved higher realized utility in the primary low-penalty comparison. The exact allocator performed better in the ML03 scarcity case and the high-penalty case. |

The allocation study retrospectively reused the completed forecasting outputs.
The [consolidated research report](docs/research/053-flowcast-consolidated-final-report.md)
covers the results and limitations. The [Phase 07 reporting erratum](docs/research/phase07-reporting-erratum.md)
provides the corrected borough totals and utility transcription.

## Screenshots

![Explore view showing official taxi zones and pickup history](docs/assets/screenshots/01-explore.png)
![Forecast and Replay view comparing retained predictions](docs/assets/screenshots/02-forecast-replay.png)
![Evidence and Provenance view showing the reserved forecast benchmark](docs/assets/screenshots/03-evidence-provenance.png)
![Operations view inspecting the bounded replay run](docs/assets/screenshots/04-operations-simulation.png)
![Decision Allocation view comparing retrospective results](docs/assets/screenshots/05-decision-allocation.png)

## Quick start

### Clean-checkout development and testing

Use Python 3.12 with uv, Node.js 24.23.0 or a later Node 24 release, and npm 11.
A clone contains source, dependency locks, and tests. Raw TLC data, trained model
bundles, completed publications, and operational databases are supplied separately.

Run these commands from the repository root.

```powershell
uv sync --locked
uv sync --project apps/backend --locked
npm --prefix apps/frontend ci
uv run --project apps/backend --locked python -B -m pytest tests apps/backend/tests --cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --basetemp=data/tmp/quickstart-pytest
npm --prefix apps/frontend test
```

### Run the application with retained artifacts

Use [Workflow A](docs/reproduction-guide.md#workflow-a--run-the-existing-application-using-retained-artifacts)
to import and verify a local copy of the retained artifacts. With those artifacts
available and Python dependencies installed, build the production frontend before
starting the server.

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run build
uv run --project apps/backend --locked python -m flowcast_app serve --port 8000
```

Open [the local dashboard](http://127.0.0.1:8000) or [the API documentation](http://127.0.0.1:8000/docs).

### Full scientific reproduction

The [reproduction guide](docs/reproduction-guide.md) describes data acquisition,
preprocessing, training, read-only verification, and decision research. Full
reproduction needs the original data and materially more compute and storage
than development tests or serving retained artifacts.

## Limitations

- Recorded pickups measure fulfilled trips. Latent demand and unmet requests
  are unobserved.
- Simulated capacity measures a stylized hourly allocation. Real vehicles,
  routing, travel times, and financial savings are outside the evaluation.
- Operational findings come from historical replay and controlled faults.
  Quantile intervals describe marginal uncertainty per zone-hour.

## Documentation

- [Backend operator guide](apps/backend/README.md) and [frontend guide](apps/frontend/README.md)
- [Architecture decisions](docs/architecture-decisions.md) and [remaining technical debt](docs/technical-debt.md)
- [Research and historical evidence](docs/research/README.md)

FlowCast source code is available under the [MIT license](LICENSE). Upstream
terms apply to the TLC data and geographical files.
