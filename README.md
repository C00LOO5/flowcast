# FlowCast
![Continuous Integration](https://github.com/C00LOO5/flowcast/actions/workflows/ci.yml/badge.svg)

An end-to-end predictive intelligence platform for urban mobility, combining data engineering, machine learning, real-time analytics, and resource optimization.

## Project Overview

FlowCast aims to transform historical urban mobility data into actionable operational intelligence through scalable data pipelines, demand forecasting, anomaly detection, and decision optimization.

The project uses publicly available New York City Taxi and Limousine Commission (NYC TLC) trip records as its initial data source.

The initial forecasting target is recorded Yellow Taxi pickups per zone per hour, a measure of observed fulfilled trips.

## Objectives

- Build reproducible and automated data engineering pipelines.
- Forecast hourly taxi trip volumes across geographical zones.
- Compare statistical and machine learning forecasting approaches.
- Quantify predictive uncertainty.
- Detect anomalous mobility patterns.
- Simulate real-time data processing.
- Investigate uncertainty-aware resource allocation.
- Implement model deployment, monitoring, and evaluation.

## Development Roadmap

- [x] Phase 00 — Project initialization and engineering foundation
- [x] Phase 01 — Data acquisition and exploratory data analysis
- [x] Phase 02 — Data engineering and reproducible preprocessing
  - [x] M02.1 — Preprocessing architecture and configuration
  - [x] M02.2 — Automated taxi zone lookup ingestion
  - [x] M02.3–M02.9 — Input eligibility, quality indicators, R3, aggregation, calendars, storage, and CLI
  - [x] M02.10 — Integration, annual verification, targeted independent verification, and Windows/Ubuntu CI

- [x] Phase 03 ? Statistical forecasting and baseline evaluation (M03.1-M03.10 accepted)

See the [project roadmap](docs/roadmap.md) for future phases and the [Phase 02 plan](docs/plans/phase-02.md) for milestones and acceptance criteria.

Preprocess the available local months under both policies into a new destination.

```powershell
.venv/Scripts/python.exe -c "from flowcast.cli import main; raise SystemExit(main())" preprocess --year 2025 --destination data/processed/my-run
.venv/Scripts/python.exe scripts/verify_preprocessing.py data/processed/my-run
```

Use --months for a subset, --policy baseline or --policy r3 to select outputs, and --raw-dir, --memory-limit and --threads to configure execution. Both policies use the baseline coverage mask. Sources are processed sequentially. See the [verification report](docs/research/002-phase02-verification.md) for results and limitations.

## Technology Stack

Python, SQL, DuckDB, Pandas, PyArrow, Matplotlib, uv, Pytest, and Ruff.

The technology stack will evolve as the project develops.

## Data Source

NYC Taxi and Limousine Commission Trip Record Data:
https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

## Getting Started

### Installation

Clone the repository and install dependencies using uv.

```bash
git clone https://github.com/C00LOO5/flowcast.git
cd flowcast
uv sync
```

### Usage

Display available commands:

```bash
uv run flowcast --help
```

Download monthly Yellow Taxi trip data:

```bash
uv run flowcast download --year 2025 --month 1
```

Validate an existing dataset:

```bash
uv run flowcast validate --year 2025 --month 1
```

Force a fresh download:

```bash
uv run flowcast download --year 2025 --month 1 --overwrite
```
### Taxi Zone Lookup

Download and validate the official NYC TLC taxi zone lookup:

```bash
uv run flowcast download-zones
```

Validate an existing lookup:

```bash
uv run flowcast validate-zones
```

Force a fresh download:

```bash
uv run flowcast download-zones --overwrite
```

By default, the lookup is stored at `data/raw/taxi_zone_lookup.csv`.

The validator checks required columns, unique positive geographical identifiers, non-empty required metadata and CSV structure. Special geographical identifiers are preserved during ingestion and handled separately during preprocessing.

An existing valid lookup is reused unless the overwrite option is specified.

### Development

Run automated tests:

```bash
uv run pytest -q
```

Check code quality:

```bash
uv run ruff check .
uv run ruff format --check .
```
### Code Coverage

Run automated tests with statement and branch coverage:

```bash
uv run pytest --cov
```

Generate an HTML coverage report:

```bash
uv run pytest --cov --cov-report=html
```

The project enforces a minimum combined coverage of 90%.

## Frozen forecasting benchmark

The Phase 03 [forecasting specification](docs/forecasting-specification.md) defines the
retrospective observation assumptions, baselines, chronological splits and scoring support.
Validation selection is recorded before held-out scoring. Run an already frozen configuration
into a new destination:

```powershell
.venv/Scripts/python.exe -c "from flowcast.cli import main; raise SystemExit(main())" forecast --configuration data/processed/phase03-validation-v1/frozen-configuration.json --destination data/processed/phase03-test-v1
```

`--split validation` supports publication checks using development data. The default split is
test. The command preserves canonical inputs, verifies selection/source identity and writes
the completion manifest last. Failed incomplete destinations require inspection and a new
destination for retry. This command does not establish operational real-time availability.

## Limitations

Recorded taxi trips represent observed fulfilled demand rather than total customer demand. Future resource allocation experiments will use explicitly documented simulation assumptions.

## Project Status

Phase 02 is complete. All ten milestones have passed their agreed acceptance criteria, including targeted independent verification and hosted Windows/Ubuntu CI. See the [closure record](docs/development-log.md), [final verification report](docs/research/007-phase02-final-verification.md), and [successful acceptance CI run](https://github.com/C00LOO5/flowcast/actions/runs/46747470795). The [preprocessing specification](docs/preprocessing-specification.md) records the data contract and retained limitations. Phase 03 M03.2-M03.9 are implemented and verified locally. The frozen held-out benchmark and local verification are complete; Phase 03 and M03.10 are formally accepted on 2026-12-02 following the [independent review](docs/research/012-phase03-independent-review.md) and verified successful hosted Windows/Ubuntu CI at 088d2c9. See the [formal acceptance record](docs/research/013-phase03-formal-acceptance.md) for exact evidence and approved cleanup. See the [Phase 03 plan](docs/plans/phase-03.md), [forecasting specification](docs/forecasting-specification.md), [benchmark results](docs/research/010-phase03-final-benchmark.md) and [local review record](docs/research/011-phase03-local-review.md).

## License

MIT License for original project code. Third-party datasets remain subject to their respective terms.
