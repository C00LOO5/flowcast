# ADR 022: API contracts, request bounds and local resources

**Date:** 2026-12-03. **Status:** Accepted by owner at checkpoint A. Checkpoint B
backend locally accepted; authorized frontend Checkpoint C is locally implemented.

## Context

The 16 GB development machine needs responsive health/status and bounded native model
and Parquet operations. Unbounded historical queries or multiple Uvicorn workers could
multiply memory. Availability/failure and forecast origin semantics must survive JSON.

## Decision

Use `/api/v1` typed contracts with UTC interval keys, immutable model/data provenance,
JSON-safe nulls/reasons and consistent errors. One origin, <=4 horizons, <=3 point models,
one/all263 zones; U01 h1 separately optional. Hourly queries satisfy both <=31 elapsed
days and <=50000 returned rows. Oversized requests fail before materialization, without
silent truncation. Aggregate exploration is explicit and bounded too.

One worker, one active inference, <=2 reads with admission excluding read/inference
overlap; immediate 429 backpressure, no queue. Offload blocking work from event loop.
Use managed DuckDB connections, initially1GB/two threads, isolated workspace spill and
a configurable shared temporary ceiling. Sequential horizons, lazy bounded cache,
capability readiness and structured local logs. Exact schemas and limits are in the
[API specification](../api-specification.md); measurements in the
[application specification](../application-specification.md).

## Alternatives

Unlimited ranges/results, automatic truncation, many worker processes, async functions
calling blocking native work on the event loop, distributed jobs/Redis, eager loading
all models or a broad precomputed feature store.

## Rationale

Bounded synchronous application work is sufficient for the supported local historical
product. Typed statuses distinguish ordinary missing observations from invalid requests,
capacity pressure and artifact failure. No external infrastructure is demonstrated necessary.

## Consequences

Client must narrow/split large requests and handle429. Health bypasses heavy admission.
Thread cancellation cannot guarantee native work termination. Performance targets
(warm1s queries/3s primary inference, cold30s readiness, RSS<4GiB) are provisional
engineering targets to measure, not scientific gates or existing performance claims.

## Limitations

DuckDB's memory limit is not a process cap; sampled RSS/spill may miss peaks. Single
row-group artifacts may limit filter efficiency. Optimize only demonstrated supported-use
problems. Severe resource infeasibility requires owner direction, not model replacement.

## Checkpoint B implementation record

Application work runs in bounded worker threads; health bypasses admission. The configurable
default60s operation budget returns503 after an over-budget native operation completes.
This is a soft response budget, not native cancellation. Admission remains held until
completion. DuckDB spill is monitored every50ms with interruption above the shared limit.
The model cache is bounded at eight bundles, and all horizons execute sequentially.
Actual measurements and remaining limitations are in
[verification021](../research/021-phase05-backend-verification.md).

Checkpoint C keeps server limits unchanged. Native fetch sequences one active request
with at most eight pending selections, skipping cancelled queued work and checking
generation identity. It does not retry429 automatically or claim native cancellation.
Static routes are controlled, outside product OpenAPI; framework404/405 now use the
consistent error envelope, preserving Allow. Actual integration/resource evidence is in
[report022](../research/022-phase05-frontend-integration-verification.md).
