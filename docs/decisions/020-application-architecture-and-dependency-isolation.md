# ADR 020: Application architecture and dependency isolation

**Date:** 2026-12-03. **Status:** Accepted by owner at checkpoint A. Checkpoint B
backend locally accepted; authorized frontend Checkpoint C is locally implemented.

## Context

Phase 04 is accepted and closed. Phase 05 must turn its fitted engine into a maintainable
local product without retraining or changing scientific identities. Frozen loading checks
the exact scientific `uv.lock`; CRLF checkout bytes currently fail that check despite
matching committed/LF bytes. `PROJECT_ROOT` derives from source location.

## Decision

Use one FastAPI/Pydantic/Uvicorn backend with bounded application services and existing
DuckDB/Parquet and inference libraries. Use a standalone backend uv project with a local
editable FlowCast dependency and its own lock; preserve root lock and scientific versions.
Keep source-derived checkout paths and explicit digest-validated artifact/reference
relocation. Specify `/uv.lock -text` as the future exact-byte checkout rule, retaining the
accepted Git blob and strict loader. Verify Windows/Ubuntu checkout bytes, freeze hash,
versions and existing source identity checks before serving. Do not implement this rule
or install packages in M05.1. See [application specification](../application-specification.md).

## Alternatives

Add application packages to the scientific lock; normalize/ignore lock mismatch in the
loader; install a wheel with implicit site-packages artifact paths; shell out to CLI per
request; replace accepted components with a forecasting framework.

## Rationale

Separate dependency resolution and thin adapters protect frozen science while allowing
typed HTTP/application engineering. Exact-byte checkout fixes the demonstrated cause
without accepting different content or changing original fingerprints.

## Consequences

Two Python lock contexts need documented compatible setup. New app resolution must pin
scientific versions and pass actual native imports on Python3.12 Windows/Ubuntu. TD-17
blocks selected serving until its scoped M05.2 correction; no model validity change is
inferred. Preserve original CLI and modules. No database server, Redis, distributed queue,
microservices, authentication service, cloud or paid APIs; containers deferred.

## Limitations

Extra installed packages are not proof of compatibility. A future wheel/container package
needs explicit source/artifact path design. M05.1 specifies rather than demonstrates the
new environment and checkout behavior. ADR019 source and artifact requirements remain.

## Checkpoint C implementation evidence

Frontend has its own exact npm lock/Node24.23.0 policy; scientific/backend/geography locks
remain byte-identical to B. Compiled UI paths derive from the editable source checkout,
independent of configurable artifact workspace. No frontend dependency enters Python
resolution or scientific fingerprints. Native integrated verification is in
[report022](../research/022-phase05-frontend-integration-verification.md); hosted verification
and owner C acceptance remain pending. No new architecture decision supersedes this ADR.
