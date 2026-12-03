# ADR 028: Operations API/UI integration and local controls

**Date:** 2026-12-04. **Status:** Owner-approved integration; detailed M06.1 contracts
pending Checkpoint A acceptance. No endpoints or frontend implemented.

## Context

The accepted native application already supplies typed HTTP, runtime validation,
charts, maps and provenance. A separate monitoring frontend would duplicate these.
New state-changing controls require protection even on loopback.

## Decision

Add Operations — Simulation at /operations and additive /api/v1/operations endpoints,
using phase06-operations-api-v1. Preserve all three accepted views and their phase05
contracts. Use a persistent SIMULATED HISTORICAL OPERATION banner, explicit source/
virtual/actual times and separate operational evidence. No inference silently triggered
by browsing historical views.

Strict bounded configuration, opaque run IDs, immutable snapshot pagination, command
IDs and expected state revisions protect state transitions. Status is lightweight;
poll bounded summaries rather than adding WebSockets/SSE. Both entry points share
workspace ownership, resource admission and the same operational runner.

Bind only loopback, validate Host/Origin, reject permissive cross-origin writes and
require a per-host-start control token plus application/json on mutations. The token
is delivered only through the same-origin UI bootstrap, never URL/localStorage/logs;
headless commands use local process controls. No-Origin HTTP mutation requires the
token and allowed Host; an explicit untrusted Origin is always rejected. CORS is not
enabled for operational mutation. These are local browser-request protections, not
multiuser authentication or a remote security boundary.

## Alternatives

Separate Grafana/dashboard, broad frontend redesign, streaming browser protocols,
unbounded result paging, path/SQL/upload APIs or unauthenticated cross-origin writes.

## Rationale

Reuse avoids unnecessary dependencies and makes provenance/simulation status consistent.
Small additive contracts preserve the accepted product while enabling controlled local
operation and understandable failures.

## Consequences

Extend the contract exporter/runtime schemas and native route allowlist during later
implementation; preserve existing tests. Verify keyboard/narrow layouts, stale responses,
poll cancellation, control idempotency, origin/host rejection and bounded snapshots.
The [API specification](../api-specification.md#phase-06-operations-contract--m061-design)
and [application specification](../application-specification.md#phase-06-operations-view--m061-design)
define exact controls and limits.

## Limitations

No external notification, deployment, remote control, authentication service or optional
observability integration is part of core acceptance. Browser polling time is wall time;
it must never be shown as simulated source latency. Runtime feasibility remains unmeasured.
