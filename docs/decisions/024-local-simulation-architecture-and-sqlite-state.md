# ADR 024: Local simulation architecture and SQLite state

**Date:** 2026-12-04. **Status:** Owner-approved architecture; M06.1 detailed
contracts submitted for Checkpoint A acceptance. Runtime implementation unauthorized.

## Context

Phase 05 is formally closed at c308c9ae96b6d624566b572e012d2fb8aaa4bc21.
Phase 06 requires reproducible historical arrival simulation and durable operational
state on a 16 GB Windows laptop and Ubuntu. Existing inference, artifact validation,
DuckDB/Parquet analytics and the application remain accepted. The owner authorized
Checkpoint A documentation, development/phase-06 and a local commit only.

## Decision

Use one native loopback application process with one controlled simulation worker,
and a headless entry point sharing the same operational runner. Use standard-library
sqlite3, one local database per run and a bounded workspace run index. WAL, foreign
keys and synchronous=FULL are required on every writing connection. Keep transactions
short; perform inference outside write transactions. Use existing DuckDB for bounded
analytical reads and Parquet/JSON for sealed operational evidence.

One active run and one heavy operation are permitted globally within the configured
workspace, across HTTP and headless entry points. Use a held OS byte-range/file lock
on a workspace control file (Windows locking API through the standard library;
POSIX flock on Ubuntu), plus a transactional active-run record in the index. The lock,
not a PID file, is the exclusivity authority; process exit releases it. No deleting a
lock file or PID-based stealing. Use the same lock for headless/app serving ownership,
so these modes cannot accidentally multiply the accepted heavy-operation allowance.
The API host may run an idle simulation worker; another headless host must fail fast
while that host owns the workspace. Separate workspaces are outside this guarantee.

Paths are server-controlled under ignored data/operations/phase06/. The bounded index
holds at most 64 run descriptors. Reservations and index/database reconciliation are
explicit; an incomplete run never becomes an automatically runnable run. All heavy
application and simulation work uses the existing admission mechanism. Status and
small SQLite reads avoid heavy admission and use short read transactions.

Preserve the scientific lock, all accepted source/model/transform identities and the
55/55 training ledger. Default forecasting is full-2025 ML03/F04 and B05, all 263 zones,
h1/h3/h6/h24, with U01 h1 enabled in the primary monitoring control. Existing libraries
perform features/prediction; operational adapters supply arrival-bounded context.

## Alternatives

Parquet/JSON alone lacks the required transaction and uniqueness boundary. Using
DuckDB for mutable service state conflates analytical and operational lifecycles.
PostgreSQL adds a server without a multi-writer requirement. Kafka/Redpanda duplicate
the bounded delivery log; MLflow duplicates the frozen registry/ledger; workflow
servers duplicate one sequential runner. Prometheus/Grafana and Docker Compose may
teach useful infrastructure skills but are not core Phase 06 requirements.

## Rationale

SQLite fills a concrete durability gap without package installation. Existing native
components meet the supported workload; the architecture demonstrates operational
ML engineering through reproducible state, provenance and monitoring rather than
unnecessary services. Existing ADRs 020–023 remain historical application decisions;
this ADR extends their local deployment and state scope, without rewriting them.

## Consequences

Implement platform lock equivalence, state migrations, restart/backup tests and shared
resource admission in later checkpoints. No network filesystem, multiple application
workers, authentication service, external telemetry, paid/cloud infrastructure or
automatic model actions. Optional external observability is outside acceptance.

## Limitations

No high availability, production-readiness or real-time TLC ingestion claim. WAL/FULL
does not overcome failing storage or guarantee every power-loss outcome. Cooperative
limits cannot forcibly cancel native calls. Architecture/resource feasibility is not
measured by M06.1. See the [simulation specification](../operational-simulation-specification.md),
[monitoring specification](../operational-monitoring-specification.md) and
[Phase 06 plan](../plans/phase-06.md) for normative implementation and acceptance contracts.
