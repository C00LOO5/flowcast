# ADR 013: Forecasting architecture and canonical input contract

**Status:** Accepted owner direction; concrete M03.1 specification pending milestone review.
**Date:** 2026-12-01

## Context

Phase 02 is accepted and its retained annual publication is ready for forecasting. Phase 03 needs reproducible local experiments without coupling models to preprocessing, storage or CLI behavior. The owner authorized architecture/specification, not implementation.

## Decision

Design `flowcast.forecasting` with settings, data loading, temporal protocol, models, backtesting, metrics, analysis and artifact modules as defined in the [forecasting specification](../forecasting-specification.md). Keep fit/predict/observation-update logic independent of file and CLI access. Separate frozen fitted parameters from mutable causal state.

Require the canonical `phase02-remediation-2025-v1` completion manifest and explicit selected-policy UTC partition paths. Preserve the nullable target contract, all 263 zones, full UTC grid, coverage/DST masks and original preprocessing provenance. Validate consumed contracts and record input identity without source reconstruction or republishing.

Use Python 3.12 and existing dependencies. Direct NumPy declaration is allowed if directly imported; preserve lock versions where possible. Apply bounded local resources on 16 GB Windows, no nested parallelism, and measure representative runtime/process memory before scaling. Publish immutable, manifest-last experiment artifacts with prediction, status, support, configuration and provenance contracts. Reuse concrete existing helpers without speculative preprocessing refactoring.

## Alternatives

Extending preprocessing into a forecasting framework; modelling directly in notebooks; a large external forecasting framework; reconstructing raw data for every benchmark; and distributed infrastructure.

## Rationale

A small package provides testable causal contracts and reproducibility with the accepted dataset and existing local tooling. Explicit paths prevent mixing policies, analytical grids and audits.

## Consequences

New loading/protocol code is needed in M03.2. Models cannot access unrestricted future labels. Publication readback, failure handling and lineage need tests. Substantial dependencies, major architecture changes and external actions require owner approval.

## Limitations

The completion marker is not atomic directory publication. Forecasting peak memory and runtime are not measured yet. Original data provenance includes a dirty historical checkout and must remain paired with later verification evidence. This ADR does not reopen Phase 02.
