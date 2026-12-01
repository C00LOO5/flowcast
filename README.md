# FlowCast
![Continuous Integration](https://github.com/C00LOO5/flowcast/actions/workflows/ci.yml/badge.svg)

An end-to-end predictive intelligence platform for urban mobility, combining data engineering, machine learning, real-time analytics, and resource optimization.

## Project Overview

FlowCast aims to transform historical urban mobility data into actionable operational intelligence through scalable data pipelines, demand forecasting, anomaly detection, and decision optimization.

The project uses publicly available New York City Taxi and Limousine Commission (NYC TLC) trip records as its initial data source.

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

- [x] Development environment setup
- [x] Repository initialization
- [ ] Data acquisition and exploration
- [ ] Data validation and preprocessing
- [ ] Statistical forecasting baselines
- [ ] Advanced machine learning models
- [ ] API and dashboard development
- [ ] Streaming data processing
- [ ] MLOps and model monitoring
- [ ] Resource allocation optimization
- [ ] Research evaluation and documentation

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

## Limitations

Recorded taxi trips represent observed fulfilled demand rather than total customer demand. Future resource allocation experiments will use explicitly documented simulation assumptions.

## Project Status

Early development.

## License

MIT License for original project code. Third-party datasets remain subject to their respective terms.
