# ADR 020: Application architecture and dependency isolation

**Date:** 2026-12-03. **Status:** Owner-approved architecture direction; detailed M05.1
specification awaits checkpoint A acceptance. No implementation authorized.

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
