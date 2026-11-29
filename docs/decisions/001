# ADR-001: Initial Technology Stack

**Status:** Accepted

**Date:** 2026-11-29

## Context

FlowCast requires a reproducible development environment capable of processing millions of historical taxi trip records on a local development machine.

The initial development phase prioritizes simplicity, correctness, maintainability, and low infrastructure costs.

## Decision

- Python 3.12 for application development.
- uv for dependency and environment management.
- DuckDB for analytical SQL processing.
- Parquet for columnar data storage.
- Pandas for data manipulation.
- PyArrow for Parquet interoperability.
- Matplotlib for visualization.
- Pytest for automated testing.
- Ruff for linting and formatting.

## Alternatives Considered

- Apache Spark instead of DuckDB.
- PostgreSQL instead of DuckDB.
- Conda or pip instead of uv.
- Polars instead of Pandas.

## Rationale

DuckDB enables analytical queries directly against Parquet files without requiring a separate database server.

The selected tools allow local development with minimal infrastructure overhead while preserving reproducibility.

Distributed processing and additional infrastructure will be introduced only when justified by measured requirements.

## Consequences

- Reduced initial development complexity.
- No external database server required.
- Reproducible dependency management.
- Initial processing is limited by local computing resources.
- Future scaling may require architectural changes.
