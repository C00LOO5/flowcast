# FlowCast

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

## Limitations

Recorded taxi trips represent observed fulfilled demand rather than total customer demand. Future resource allocation experiments will use explicitly documented simulation assumptions.

## Project Status

Early development.

## License

MIT License for original project code. Third-party datasets remain subject to their respective terms.
