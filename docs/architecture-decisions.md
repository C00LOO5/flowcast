# Architecture decisions

This page summarizes the 34 design decisions behind FlowCast. The linked specifications carry the current contracts, and each original ADR keeps the full reasoning and examples from when it was written (any phase-status notes inside an original ADR belong to that revision).

One provenance note: retained manifests record 13 historical working-file SHA-256 values whose checkout bytes couldn't be reproduced from the Git blobs using raw bytes or uniform CRLF. The recorded Git blob IDs match their sealed commits, and the original manifest entries remain unchanged.

## Technology and ingestion

See the [preprocessing specification](preprocessing-specification.md).

### ADR 001

Use Python 3.12, `uv`, DuckDB, and Parquet for a local, inspectable stack, and keep the Python and Node locks separate in later phases. Direct Parquet queries avoid running a database server and keep local runs easy to reproduce.

[Original ADR 001](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/001-initial-technology-stack.md)

### ADR 002

Forecast recorded zone-hour Yellow Taxi pickups as observed fulfillment, and state openly that latent demand isn't observed. Hourly zones give enough spatial and temporal detail for both forecasting and the later capacity simulation.

[Original ADR 002](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/002-forecasting-target-definition.md)

### ADR 003

Give monthly source files deterministic names, bound retries, stream into temp files, validate before publishing, and publish atomically. That keeps partial downloads and corrupt Parquet out of downstream stages.

[Original ADR 003](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/003-raw-data-ingestion-strategy.md)

## Data cleaning and temporal processing

See the [preprocessing specification](preprocessing-specification.md) and [final verification](research/007-phase02-final-verification.md).

### ADR 004

Exclude rows only when target eligibility and evidence require it; keep raw attributes and log quality flags and anomalies. Dropping unrelated anomalies can bias when and where pickups appear, so financial checks stay scoped to the policy that needs them.

[Original ADR 004](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/004-objective-aware-data-cleaning.md)

### ADR 005

Keep the unreconciled baseline as the primary target. The experimental `R3` policy matches same-period exact keyed candidates, excludes ambiguous groups from reconciliation, and doesn't assume a match proves a canceled physical trip. Strict grouping avoids merging unrelated rows, and `R3` is tested against the baseline instead of replacing it.

[Original ADR 005](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/005-transaction-reconciliation-strategy.md)

### ADR 006

Require a mapped pickup ID, track unknown, null, and outside IDs explicitly, and keep Newark Airport plus mapped pickups with special drop-offs. Requiring valid drop-offs would throw away usable pickup records.

[Original ADR 006](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/006-geographical-validation-strategy.md)

### ADR 007

Apply half-open local source-month boundaries, keep `America/New_York` calendar rules with explicit DST ambiguity, and model on regular UTC hours. UTC makes elapsed lags exact, while local labels stay available for interpretation without inventing unsupported DST timestamps.

[Original ADR 007](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/007-temporal-representation-strategy.md)

### ADR 008

Build the full supported zone-hour grid, keep unavailable targets null, and fill zeros only where source coverage supports them. A complete grid keeps lags and horizons aligned without pretending missing data was zero demand.

[Original ADR 008](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/008-zone-hour-aggregation-strategy.md)

### ADR 009

Run DuckDB SQL transforms through a managed connection with separate stage contracts, isolated spill directories, versioned outputs, and resource bounds. That gives bounded, disk-backed local execution with testable stage boundaries.

[Original ADR 009](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/009-preprocessing-architecture.md)

### ADR 010

Use an unreconciled citywide positive-pickup proxy for hourly source coverage. Seeing at least one pickup distinguishes total source gaps from zero counts, though it can't prove every vendor reported completely.

[Original ADR 010](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/010-hourly-source-coverage-proxy.md)

### ADR 011

Validate the TLC reference ID set `1–265` exactly, keep literal metadata strings like `N/A`, include Newark (`EWR`), and separate `264` and `265`. Exact set validation catches both missing and extra IDs.

[Original ADR 011](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/011-geographical-reference-snapshot-contract.md)

### ADR 012

Compute financial residuals with exact shortest-round-trip decimals and reject unsupported scales, using the accepted strictly-below-one-cent rule. That keeps boundary cases free of binary floating-point rounding drift.

[Original ADR 012](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/012-exact-financial-residuals.md)

## Statistical forecasting

See the [forecasting specification](forecasting-specification.md) and [statistical benchmark](research/010-phase03-final-benchmark.md).

### ADR 013

Separate canonical input, model/update, metric, and artifact contracts while preserving source identity and UTC regularity. Explicit input types stop policies, analytical grids, and audits from getting mixed together.

[Original ADR 013](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/013-forecasting-architecture-and-input-contract.md)

### ADR 014

Use elapsed horizons `h1`, `h3`, `h6`, and `h24` from the latest completed hour, enforce chronological eligibility, and freeze baselines before scoring. Availability gates keep future information out of fitted stats and model selection; timely access to completed hours is stated as a retrospective assumption.

[Original ADR 014](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/014-forecasting-temporal-protocol-and-baselines.md)

### ADR 015

Score pooled `h1` MAE on matched final common support, alongside explicit comparators, fallback coverage, training-period MASE scales, and the negative `R3` sensitivity result. Common support and fixed scales keep comparisons honest without hiding undefined metrics.

[Original ADR 015](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/015-forecasting-metrics-support-and-r3-sensitivity.md)

## Machine learning methodology

See the [ML forecasting specification](ml-forecasting-specification.md), [final ML benchmark](research/016-phase04-final-benchmark.md), and [uncertainty supplement](research/019-phase04-validation-uncertainty-supplement.md).

### ADR 016

Fit global direct-horizon models across all 263 zones with causal, origin-bounded features and fold-scoped preprocessing. Global fitting pools signal for sparse zones, and direct horizons avoid cascading recursive errors.

[Original ADR 016](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/016-global-ml-architecture-and-causal-features.md)

### ADR 017

Keep the exposed 2025 comparison (Experiment A) separate from the reserved Q1 2026 evaluation (Experiment B). Q1 2026 was held out based on the author's reported lack of prior examination of the data and forecasting outcomes, which was not independently verified. All configuration and evaluation choices were frozen before acquisition and scoring.

[Original ADR 017](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/017-ml-temporal-evaluation-and-generalization.md)

### ADR 018

Use a small, fixed set of model families, folds, and feature ablations, plus independent marginal `h1` quantile models. Ridge serves as the linear control, L1 aligns with MAE, and Poisson fits counts naturally. Marginal quantile intervals apply per zone-hour only, never jointly across zones.

[Original ADR 018](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/018-bounded-ml-selection-and-quantile-uncertainty.md)

### ADR 019

Version feature, training, model, input, and prediction identities, keep a fit ledger, and enforce memory and resource guards. Small serialized bundles let inference verify inputs and transforms, while strict source and lock checks protect the fit ledger's meaning.

[Original ADR 019](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/019-ml-artifacts-resources-and-source-identity.md)

## Application architecture

See the [application specification](application-specification.md), [API specification](api-specification.md), and [reproduction guide](reproduction-guide.md).

### ADR 020

Serve a single loopback FastAPI backend with its own locked environment, reusing the analytical tooling behind a thin React client. Keeping the app lock separate protects the scientific environment while still letting the UI and API evolve cleanly.

[Original ADR 020](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/020-application-architecture-and-dependency-isolation.md)

### ADR 021

Import retained artifacts via a digest-checked local catalog with no overwrites and no training fallback, keeping provenance and temporal serving gates intact. Missing or corrupted artifacts fail the affected capability explicitly.

[Original ADR 021](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/021-artifact-catalog-and-temporal-serving.md)

### ADR 022

Bound UTC queries, return exact issuance and source provenance, attach reason codes to nulls, and reject oversized or busy requests deterministically. That keeps historical queries responsive and separates ordinary missing data from invalid requests or contention.

[Original ADR 022](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/022-api-bounds-and-local-resources.md)

### ADR 023

Build the UI with React, TypeScript, Vite, MapLibre, and ECharts using offline validated zone geometry, served as a production bundle by FastAPI. The original three views (Explore, Forecast and Replay, Evidence and Provenance) were later joined by Operations and Decisions.

[Original ADR 023](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/023-frontend-geography-and-local-deployment.md)

## Operational simulation

See the [simulation specification](operational-simulation-specification.md), [monitoring specification](operational-monitoring-specification.md), and [operational acceptance](research/037-phase06-formal-acceptance.md).

### ADR 024

Use one native local worker and headless recovery runner backed by SQLite WAL with explicit ownership and index boundaries. That gives transactional durability for local replay without claiming distributed delivery guarantees.

[Original ADR 024](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/024-local-simulation-architecture-and-sqlite-state.md)

### ADR 025

Assign stable source and delivery IDs, use deterministic arrival ordering, and track historical, simulated, and actual compute timestamps separately. That keeps source truth traceable across simulated delays, duplicates, and faults regardless of replay speed.

[Original ADR 025](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/025-operational-events-clock-and-availability.md)

### ADR 026

Seal input snapshots with an ordered delivery cutoff, persist auditable prediction payloads, and make recovery transaction-aware. Having one publication authority and immutable input boundaries keeps retries and restarts testable.

[Original ADR 026](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/026-operational-predictions-checkpoints-and-recovery.md)

### ADR 027

Pair a 24-hour active history window with a 7-day delayed-outcome contract, append-only provisional revisions, and evidence-linked alerts. That preserves how each monitoring check and alert looked at the time it fired while keeping older evidence inspectable.

[Original ADR 027](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/027-delayed-evaluation-monitoring-and-alerts.md)

### ADR 028

Add operational endpoints, local control tokens, durable run ownership, and persistent simulation labels alongside the core API and UI. Failure reasons and simulation status stay visible to the operator.

[Original ADR 028](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/028-operations-api-ui-and-local-controls.md)

### ADR 029

Adopt a lossless tagged zlib codec while keeping schema 1 databases readable and setting conditional storage ceilings. Measured JSON bloat motivated the codec, though compression alone still couldn't fit the original 2 GiB envelope with its safety margin.

[Original ADR 029](decisions/029-lossless-operational-storage-and-conditional-envelope.md)

### ADR 030

Freeze the revised M06.9 protocol prospectively, capping `R02` at 355 origins with resource cutoffs and explicit right-censoring. That reuses the already-completed `R02` work and lets `E9` mature naturally while leaving the paused original run and incomplete windows visible.

[Original ADR 030](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/030-resource-constrained-operational-experiments.md)

### ADR 031

Commit monitoring evidence and alert observations in one SQLite transaction, and ensure rejected commands never leave misleading ownership behind. Doing it in one short transaction avoids an extra outbox and recovery path; the original ADR preserves the reservation bug, fix, and SQLite power-loss qualification.

[Original ADR 031](decisions/031-monitoring-and-command-transaction-boundaries.md)

## Decision optimization

See the [optimization specification](decision-optimization-specification.md), [evaluation specification](decision-evaluation-specification.md), [prospective protocol](research/038-phase07-prospective-decision-protocol.md), and [reporting erratum](research/phase07-reporting-erratum.md).

### ADR 032

Model independent hourly integer capacity from a fixed `B01` Hamilton reference using exact rational marginal optimization under an L1 transfer budget, without physical dispatch claims. The proof-backed allocator is deterministic and avoids redundant MILP calls; each unit represents at most one simulated pickup proxy.

[Original ADR 032](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/032-decision-semantics-and-scope.md)

### ADR 033

Run retrospective matched-support evaluation on the completed Q1 2026 forecasts, alias `P04`/`P06`, test independent marginal quantile sensitivity, and report hindsight limits plainly. Matched contrasts separate forecast, algorithm, and quantile effects while disclosing that Q1 2026 had already been examined.

[Original ADR 033](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/033-decision-methodology-and-evaluation.md)

### ADR 034

Build a standalone decision core with additive API contracts, write-once evidence, bounded guarded reference verification, and separate resource admission. The specialized optimizer defines canonical allocations, while the reference solver adds independent numerical verification within strict resource limits.

[Original ADR 034](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/034-decision-execution-and-application-integration.md)
