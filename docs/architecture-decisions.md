# Architecture decisions

FlowCast uses the decisions below. The linked specifications define the current contracts, and the original ADRs record the reasoning and examples in full. Earlier descriptions of phase status belong to their recorded revisions.

For source provenance, the retained manifests include 13 historical working-file SHA-256 values whose checkout byte representations could not be reproduced from the Git blobs using raw bytes or uniform CRLF. The recorded Git blob identities match their sealed commits. The original manifest values are preserved.

## Technology and ingestion

[Preprocessing specification](preprocessing-specification.md).

### ADR 001

Python 3.12, uv, DuckDB and Parquet retained for a local, inspectable stack; keep Python/Node lock separation in later decisions.

Direct Parquet queries avoid a separate database server and keep the supported local workflow reproducible.

[Original ADR 001](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/001-initial-technology-stack.md)

### ADR 002

Forecast recorded zone-hour Yellow Taxi pickups as observed fulfillment; disclose unobserved latent demand.

Hourly zones provide useful spatial and temporal resolution for prediction and later simulation.

[Original ADR 002](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/002-forecasting-target-definition.md)

### ADR 003

Deterministic monthly source names, bounded retry, streaming temporary downloads, validation and atomic publication.

Validation before publication keeps partial downloads and invalid Parquet out of downstream processing.

[Original ADR 003](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/003-raw-data-ingestion-strategy.md)

## Data cleaning and temporal processing

[Preprocessing specification](preprocessing-specification.md) and [final verification](research/007-phase02-final-verification.md).

### ADR 004

Exclude according to target eligibility and evidence; preserve raw attributes and document quality flags/anomalies.

Filtering nonessential anomalies can bias the geography and timing of observed pickups. Keep the financial checks scoped to their intended policy.

[Original ADR 004](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/004-objective-aware-data-cleaning.md)

### ADR 005

Keep unreconciled baseline primary; experimental R3 uses same-period exact keyed candidates, ambiguous groups excluded from reconciliation, and no inference of physical-trip cancellation.

Strict grouping reduces the risk of combining unrelated rows. Compare R3 empirically against the unreconciled baseline and preserve ambiguous groups.

[Original ADR 005](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/005-transaction-reconciliation-strategy.md)

### ADR 006

Mapped pickup ID required; account for unknown/null/outside explicitly and preserve valid Newark and mapped pickups with special drop-offs.

Requiring valid drop-offs would discard usable pickup evidence. Retain the distinct exclusion and anomaly categories for audit.

[Original ADR 006](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/006-geographical-validation-strategy.md)

### ADR 007

Half-open local source-month eligibility, New York calendar with explicit DST ambiguity and regular UTC modeling intervals.

UTC supports elapsed lags and windows. Keep local source labels for interpretation and avoid assigning unsupported DST instants.

[Original ADR 007](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/007-temporal-representation-strategy.md)

### ADR 008

Complete supported zone-hour grid, preserve unavailability, assign zeros only under defensible source coverage.

A complete grid supports comparable lags and horizons. A missing target must remain unavailable when the source cannot justify zero.

[Original ADR 008](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/008-zone-hour-aggregation-strategy.md)

### ADR 009

Managed DuckDB connection, SQL transformations, separated stage contracts, isolated spills, versioned artifacts and resource bounds.

DuckDB supports bounded, disk-backed local processing. A managed connection and isolated spills make stage boundaries and resource behavior testable.

[Original ADR 009](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/009-preprocessing-architecture.md)

### ADR 010

Unreconciled citywide observed-hour coverage proxy; presence of pickups cannot establish vendor-complete coverage.

This initial proxy distinguishes complete observed gaps from recorded zero counts. It cannot establish complete reporting across vendors.

[Original ADR 010](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/010-hourly-source-coverage-proxy.md)

### ADR 011

TLC reference ID contract 1–265, literal metadata, EWR included and 264/265 separated; preserve reference identity.

Exact ID-set validation catches both omissions and extra IDs. The reference contract preserves literal strings such as N/A.

[Original ADR 011](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/011-geographical-reference-snapshot-contract.md)

### ADR 012

Exact shortest-round-trip decimal financial residuals with accepted one-cent threshold and unsupported scale handling.

The accepted monetary rule compares the exact residual strictly below one cent. Exact scale handling preserves supported subcent inputs and avoids binary-float decisions at the boundary.

[Original ADR 012](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/012-exact-financial-residuals.md)

## Statistical forecasting

[Forecasting specification](forecasting-specification.md) and [statistical benchmark](research/010-phase03-final-benchmark.md).

### ADR 013

Separate canonical input, model/update, metrics, and artifact contracts; source identity and UTC regularity.

Explicit inputs prevent accidental mixing of policies, analytical grids and audits, and make causal contracts testable.

[Original ADR 013](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/013-forecasting-architecture-and-input-contract.md)

### ADR 014

Elapsed h1/3/6/24, latest completed hour, chronological eligibility and frozen baselines; disclose timely-history assumption.

Availability gates separate fitted statistics and selected settings from earlier forecasts. Timely availability of historical observations is an explicit assumption.

[Original ADR 014](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/014-forecasting-temporal-protocol-and-baselines.md)

### ADR 015

Pooled h1 MAE on matched final support; explicit comparators, fallback coverage, training-period scales, and negative R3 sensitivity.

Common support and training-period scales make comparisons interpretable. Keep undefined metrics and negative R3 results visible.

[Original ADR 015](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/015-forecasting-metrics-support-and-r3-sensitivity.md)

## Machine learning methodology

[ML forecasting specification](ml-forecasting-specification.md), [final ML benchmark](research/016-phase04-final-benchmark.md) and [uncertainty supplement](research/019-phase04-validation-uncertainty-supplement.md).

### ADR 016

Global direct-horizon models over 263 zones, causal origin-bounded features and fitted preprocessing scopes.

Global fitting pools sparse zones. Direct horizons avoid recursive intermediate predictions and make feature availability explicit.

[Original ADR 016](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/016-global-ml-architecture-and-causal-features.md)

### ADR 017

Separate exposed 2025 comparison and prospectively reserved Q1 2026 generalization; retain freeze and owner-testimony qualification.

Preserve the exposed 2025 comparison and separate Q1 2026 experiment. Prior non-exposure was reported by the owner. Freeze choices before acquiring and scoring the reserved evaluation.

[Original ADR 017](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/017-ml-temporal-evaluation-and-generalization.md)

### ADR 018

Bounded families, folds and feature ablations; independent marginal h1 quantiles and no joint confidence claims.

The finite fit budget limits flexibility. Ridge gives a linear control, L1 aligns with MAE, and Poisson is count-oriented. Marginal bounds support zone-hour comparison only.

[Original ADR 018](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/018-bounded-ml-selection-and-quantile-uncertainty.md)

### ADR 019

Versioned feature, training, model, input, and prediction identities; persist fit ledgers and memory/resource safeguards.

Small artifacts let inference verify inputs and fitted transformations. Strict source and lock checks preserve the meaning of the recorded fit ledger.

[Original ADR 019](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/019-ml-artifacts-resources-and-source-identity.md)

## Application architecture

[Application specification](application-specification.md), [API specification](api-specification.md) and [reproduction guide](reproduction-guide.md).

### ADR 020

One loopback FastAPI backend with independent locked app environment, existing analytical tooling and thin React client.

Separate dependency resolution and thin adapters protect the scientific environment while allowing application development.

[Original ADR 020](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/020-application-architecture-and-dependency-isolation.md)

### ADR 021

Verified local catalog import without overwrites or training fallback; preserved artifact provenance and temporal serving gates.

Local catalog verification binds results to accepted evidence and time boundaries. Missing or invalid artifacts surface explicit capability failures.

[Original ADR 021](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/021-artifact-catalog-and-temporal-serving.md)

### ADR 022

Bounded UTC requests, exact issue/source provenance, null reason codes, readiness and deterministic rejects.

Bounds and typed failures keep historical queries responsive and distinguish ordinary unavailability from invalid requests or resource pressure.

[Original ADR 022](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/022-api-bounds-and-local-resources.md)

### ADR 023

React, TypeScript, Vite, MapLibre and ECharts; offline validated geography, production build served by backend; distinguish historical three-view design from completed five views.

Local validated geometry supports offline use. The initial Explore, Forecast and Replay, and Evidence and Provenance views were extended by Operations and Decisions.

[Original ADR 023](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/023-frontend-geography-and-local-deployment.md)

## Operational simulation

[Simulation specification](operational-simulation-specification.md), [monitoring specification](operational-monitoring-specification.md) and [operational acceptance](research/037-phase06-formal-acceptance.md).

### ADR 024

Native local worker and headless recovery runner, SQLite WAL and explicit ownership/index boundaries.

SQLite provides transactional durability for the supported local worker and headless workflows. Evidence supports deterministic local replay rather than distributed delivery guarantees.

[Original ADR 024](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/024-local-simulation-architecture-and-sqlite-state.md)

### ADR 025

Stable source/delivery identities and deterministic arrival order; separate historical, simulated and actual compute times.

Explicit availability and arrival identities preserve source truth through simulated duplicates, delays and failures. Order remains stable across replay speeds.

[Original ADR 025](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/025-operational-events-clock-and-availability.md)

### ADR 026

Sealed snapshots and ordered delivery cutoff, auditable accepted prediction payloads and transaction-aware recovery.

One transactional publication authority and an immutable input boundary make retry and restart controls testable.

[Original ADR 026](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/026-operational-predictions-checkpoints-and-recovery.md)

### ADR 027

24-hour active history and seven-day delayed outcome contract; provisional revisions and evidence-linked alert semantics.

A bounded delayed-outcome window and versioned support preserve how monitoring and alerts were interpreted. Older evidence remains traceable.

[Original ADR 027](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/027-delayed-evaluation-monitoring-and-alerts.md)

### ADR 028

Additive operations endpoints, local controls, durable ownership and explicit simulation labeling.

Additive local controls reuse accepted API and UI contracts. Simulation state and failure reasons remain visible to the operator.

[Original ADR 028](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/028-operations-api-ui-and-local-controls.md)

### ADR 029

Lossless tagged zlib codec, historical database compatibility and conditional storage ceilings; link historic exact ADR and measured limitations.

Measured JSON size motivated a lossless change with existing-schema compatibility. The codec alone did not meet the original 2 GiB envelope with its safety margin.

[Original ADR 029](decisions/029-lossless-operational-storage-and-conditional-envelope.md)

### ADR 030

Prospective frozen revised M06.9 protocol, bounded R02 355 origins, resource cutoffs and explicit right-censoring.

The revised scope reuses accepted R02 work and permits natural outcome maturity through auxiliary origins. Keep incomplete coverage and the original right-censored run visible.

[Original ADR 030](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/030-resource-constrained-operational-experiments.md)

### ADR 031

Monitoring and alert evidence in one transaction; rejected commands never create misleading ownership; disclose SQLite power-loss limits.

One short transaction avoids the extra outbox and its recovery paths. Preserve the detected reservation defect, accepted repair and SQLite power-loss qualification in the linked original.

[Original ADR 031](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/031-monitoring-and-command-transaction-boundaries.md)

## Decision optimization

[Optimization specification](decision-optimization-specification.md), [evaluation specification](decision-evaluation-specification.md), [prospective protocol](research/038-phase07-prospective-decision-protocol.md) and [reporting erratum](research/phase07-reporting-erratum.md).

### ADR 032

Independent hourly integer capacity, fixed B01 Hamilton reference, exact rational marginal optimization under L1 transfer budget; no physical dispatch claims.

The proof-backed allocator is deterministic and avoids redundant MILP calls. Its physical interpretation is one synthetic unit serving at most one recorded pickup proxy.

[Original ADR 032](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/032-decision-semantics-and-scope.md)

### ADR 033

Retrospective matched-support evaluation reusing frozen Q1 forecasts, P04/P06 aliasing, independent marginal quantile sensitivity, and hindsight limits.

Use matched support and fixed retrospective contrasts to distinguish forecast, algorithm and quantile contributions. Previously examined history limits inference about a new evaluation.

[Original ADR 033](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/033-decision-methodology-and-evaluation.md)

### ADR 034

Standalone decision core, additive application contracts, write-once evidence, bounded guarded reference verification and separate resource admission.

Write-once outputs and admission controls preserve evidence and local resource limits. Reference verification supplies bounded independent numerical checks while the specialized optimizer defines canonical allocation.

[Original ADR 034](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/decisions/034-decision-execution-and-application-integration.md)
