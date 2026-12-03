# ADR 023: Frontend, geographical data and native local deployment

**Date:** 2026-12-03. **Status:** Accepted by owner at checkpoint A. Checkpoint B
backend locally accepted; owner authorized frontend Checkpoint C on2026-12-03.

## Context

The owner prioritizes portfolio engineering, maintainability and future streaming
integration. Existing lookup metadata contains no polygons. A local product must not
depend on paid mapping APIs or external runtime assets.

## Decision

Use React/TypeScript/Vite, MapLibre GL JS and Apache ECharts with native fetch, React
state/reducers, CSS variables/ordinary CSS, Vitest and targeted browser tests. Three views:
Explore, Forecast and Replay, Evidence and Provenance. ML03/B05 defaults; advanced
comparisons, explicit inference submission, stale-request protection and accessible tables.
Use strict TypeScript and a pinned supported Node24 LTS patch/package-lock.

Later acquire official TLC boundaries only under approval; preserve source bytes/hash,
terms, attribution, CRS/conversion/derived identity, multipart shapes and mapped IDs1–263
including Newark. Local GeoJSON and blank-background style need no external basemap.
Validate any conversion/simplification explicitly. MIT code licensing does not establish
data redistribution rights. Proposed isolated GIS conversion tooling needs later approval.

Development uses Vite proxy plus FastAPI. Deployment uses one loopback backend origin
serving compiled frontend/API, no Node runtime server and no container/cloud requirement.
See [application specification](../application-specification.md) for product/operator details.

## Alternatives

Streamlit or a Python dashboard would reduce initial UI effort but provide less direct
frontend/API engineering and coordinated interaction control. Plain TypeScript is viable
but adds manual state/lifecycle structure. Paid map APIs, large UI kits, global state
frameworks and duplicate chart libraries add unsupported complexity.

## Rationale

The approved stack matches the product and learning goals with explicit contracts;
local geometry enables offline use and avoids service coupling. Keeping streaming in
Phase06 avoids prematurely implementing transport or operational data claims.

## Consequences

Separate frontend lock/build/test tooling is necessary. Map and chart lifecycle, accessibility,
missing states and offline behavior require real browser checks. Geometry readiness remains
blocked until authorized acquisition and validation. Native Windows/Ubuntu procedures
precede any future packaging/container decision.

## Limitations

Node/package compatibility is not yet resolved. WebGL support is required for MapLibre;
the zone list/table is an accessible fallback. Initial map lacks street context. Dataset
redistribution rights remain unverified; no data download/installation/external transfer
occurs in M05.1. Containers, streaming and optimization remain deferred.

## M05.6 implementation

Node24.23.0/npm11, exact npm lock, React19.3.1/TS7/Vite8 foundation verified. The observed
host Node26 is not the verification baseline. A small maintained OpenAPI exporter emits
wire types and validation schemas; native fetch validates known field shapes, unions and
finite/null values before typed views. Untyped catalog metadata has an explicit local
schema. This avoids a large code-generation system and permits --check drift detection.
Browser tests use pinned Playwright1.65.2/Chromium159, one worker; actual-artifact visual
checks remain separate from synthetic CI. Local fonts, CSS and blank geometry-backed
maps preserve offline rendering. Runtime dependencies remain limited to the approved stack.

## Native deployment evidence

M05.9 serves only known UI paths and bounded compiled assets from source-derived
apps/frontend/dist. No catch-all intercepts API errors or arbitrary files; symlinks,
junctions and traversal are rejected. Product API remains ten endpoints/unchanged schema.
Actual Chromium159/Windows verification covers all263 boundaries, separate replay/inference,
independent U01, evidence/provenance, desktop/narrow screens and zero external requests.
The integrated run starts no frontend serving process; Node is a build/test requirement.
Source/locks/scientific identities are preserved; see
[report022](../research/022-phase05-frontend-integration-verification.md). Ubuntu/hosted
checks, final independent review and owner acceptance remain later gates.
