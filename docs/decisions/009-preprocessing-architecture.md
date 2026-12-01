# ADR 009: Preprocessing Architecture

**Status:** Accepted
**Date:** 2026-12-01

## Context

FlowCast requires a reproducible preprocessing pipeline for large monthly taxi trip datasets.

Exploratory analysis of approximately 48.7 million records demonstrated the suitability of DuckDB for local analytical processing.

The exploratory workflow also generated large temporary database files, highlighting the need for explicit resource management.

## Alternatives Considered

- pandas-based in-memory processing.
- Polars-based lazy processing.
- DuckDB-based analytical processing.
- Apache Spark-based distributed processing.

## Decision

Use DuckDB as the primary preprocessing engine and Python for orchestration, configuration, validation and reporting.

Organize preprocessing functionality into a dedicated package with separate modules for eligibility, quality indicators, reconciliation, aggregation, temporal representation and storage.

Use a shared, managed DuckDB connection within each pipeline execution.

Use immutable runtime configuration objects with configurable memory limits, thread counts, data paths and reconciliation policies.

Allocate a separate temporary directory for each pipeline execution under `data/tmp/`.

Close database connections and clean up temporary directories when execution completes or raises an ordinary exception.

Keep temporary files and generated datasets outside version control.

Avoid unnecessary intermediate dataset materialization.

## Rationale

DuckDB supports direct Parquet processing, analytical SQL and disk-backed intermediate operations without requiring distributed infrastructure.

A modular architecture improves testability and separates processing logic from orchestration.

Explicit resource management reduces the risk of uncontrolled temporary file accumulation and supports development on local hardware.

The existing technology stack is sufficient for the demonstrated dataset scale.

## Consequences

- Preprocessing stages share a managed database connection.
- Processing functions must define clear input and output contracts.
- Memory limits and thread counts remain configurable.
- SQL transformations require correctness and performance testing.
- Temporary storage capacity must be considered during execution.
- Initial resource defaults may require adjustment after benchmarking.

## Limitations

DuckDB memory limits do not guarantee an equivalent upper bound on total process memory.

Forced process termination or system failure may leave temporary files behind.

The architecture has not yet been benchmarked as a complete preprocessing pipeline.

## Reconsideration

Revisit the processing architecture if dataset scale, execution requirements or measured performance justify an alternative engine or distributed infrastructure.
