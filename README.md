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

- [x] Phase 00 â€” Project initialization and engineering foundation
- [x] Phase 01 â€” Data acquisition and exploratory data analysis
- [x] Phase 02 â€” Data engineering and reproducible preprocessing
  - [x] M02.1 â€” Preprocessing architecture and configuration
  - [x] M02.2 â€” Automated taxi zone lookup ingestion
  - [x] M02.3â€“M02.9 â€” Input eligibility, quality indicators, R3, aggregation, calendars, storage, and CLI
  - [x] M02.10 â€” Integration, annual verification, targeted independent verification, and Windows/Ubuntu CI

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

## Phase 04 machine learning specification

Phase 04 M04.1 documents global direct-horizon Ridge and LightGBM forecasting,
bounded h1 quantile uncertainty, causal feature contracts and separate 2025 historical
comparison/2026 generalization experiments. See the [Phase 04 plan](docs/plans/phase-04.md),
[ML forecasting specification](docs/ml-forecasting-specification.md) and ADRs 016-019.
M04.1 methodology is formally accepted. Stage A (M04.2-M04.5) is locally implemented
and verified, including approved dependencies and three bounded CPU pilots; see the
[verification report](docs/research/014-phase04-stage-a-verification.md). November-December
2025 are exposed historical evaluation. The owner confirmed 2026 non-exposure; January-March
2026 are reserved, with access gated on M04.9 authorization and the completed freeze.
The accepted Phase 02/03 publications and original frozen configuration remain unchanged.
TD-13 can reject exact frozen CLI replay after line-ending conversion; preserve its original
fingerprints and consult the [debt register](docs/technical-debt.md) before replay.

## Limitations

Recorded taxi trips represent observed fulfilled demand rather than total customer demand. Future resource allocation experiments will use explicitly documented simulation assumptions.

## Project Status

Phase 02 is complete. All ten milestones passed their acceptance criteria, including targeted independent verification and hosted Windows/Ubuntu CI. See the [closure record](docs/development-log.md), [final verification report](docs/research/007-phase02-final-verification.md), [acceptance CI run](https://github.com/C00LOO5/flowcast/actions/runs/46747470795) and [preprocessing specification](docs/preprocessing-specification.md).

Phase 03/M03.1-M03.10 are accepted and merged into main at 97b553b. The [formal acceptance record](docs/research/013-phase03-formal-acceptance.md), [independent review](docs/research/012-phase03-independent-review.md), [benchmark results](docs/research/010-phase03-final-benchmark.md) and retained closure evidence distinguish local/reviewer checks from hosted CI. The [Phase 03 plan](docs/plans/phase-03.md), [forecasting specification](docs/forecasting-specification.md) and [local review record](docs/research/011-phase03-local-review.md) preserve the accepted methodology and limitations.

Phase 04 Stages A/B are formally accepted. M04.9 and local M04.10 are complete: frozen exposed 2025 historical comparison, authorized Q1-2026 baseline acquisition/preprocessing, full-2025 refits and generalization. ML03 Poisson remains the validation-selected primary; B05 stays preselected comparator. Generalization h1 MAE is 3.249910 versus B05's 4.813456. Full local regression passed 327 tests with 93.00% combined coverage and Ruff checks. See [benchmark016](docs/research/016-phase04-final-benchmark.md), [local verification017](docs/research/017-phase04-local-verification.md), [plan](docs/plans/phase-04.md) and [retention](docs/plans/phase-04-storage-retention.md). The owner accepted [independent review018](docs/research/018-phase04-independent-review.md), with no blocking findings. The Low reporting omission is [supplemented](docs/research/019-phase04-validation-uncertainty-supplement.md); TD-16's implementation correction is deferred. Hosted Windows/Ubuntu CI passed at34931d6 (run46992975470); formal owner acceptance remains pending; Phase 04 is not formally closed. Branch push and PR are authorized for CI; no merge, cleanup or Phase 05 work is authorized.

## License

MIT License for original project code. Third-party datasets remain subject to their respective terms.
