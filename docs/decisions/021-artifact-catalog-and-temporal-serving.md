# ADR 021: Artifact catalog, model lifecycle and temporal serving

**Date:** 2026-12-03. **Status:** Accepted by owner at checkpoint A. Checkpoint B
backend locally accepted; authorized frontend Checkpoint C is locally implemented.

## Context

Accepted observations, predictions, summaries and fitted bundles are retained locally and
ignored by Git. Original and full-2025 models have different fitting cutoffs. Validation
predictions predate final selection; direct bundle loading alone does not enforce the
selected-model logical availability gate.

## Decision

Define a tracked versioned runtime catalog with expected anchors/children, bounded paths,
roles and capability dependencies. Import verified owner-local artifacts without overwrites,
training fallback or external transfer. Require completion and integrity for readiness.
Use lazy bounded immutable model loading; adapt the full-2025 index through the existing
bundle loader with freeze/configuration/transform/F04/scope validation. Load saved A/B
statistics without fitting and isolate stateful statistical replay per origin.

Derive logical issuance as origin+1h. Selected original/full-year versions require issuance
at least 2025-11-01T04:00:00Z / 2026-01-01T05:00:00Z. Label retained validation as research
diagnostics. Distinguish retained replay, newly computed historical inference and current
computation time; keep future actual queries separate. Preserve exact grid/missing/DST,
all-zone F04 context, raw/native/final statuses, no ML fallback and separate h1 U01 triple.
Detailed catalog and model matrix live in the [application specification](../application-specification.md).

## Alternatives

Auto-discover latest models; refit on startup; equate every historical prediction with an
earlier deployed forecast; use one model alias for both scopes; share mutable statistical
state across arbitrary origins; infer uncertainty from Poisson point outputs.

## Rationale

Explicit identity and information boundaries make the application scientifically legible
and reproducible without reopening model selection or the exhausted 55-fit budget.

## Consequences

Fresh clones require local artifact import. Missing/corrupt dependencies disable affected
capabilities; optional absences remain visible. Different retained schemas need bounded
adapters, not invented metadata. Full-year index validation and B02/B06 state handling
require targeted tests. TD13/15 behavior and frozen publications remain unchanged; TD16
supplement is consumed separately without correcting its deferred implementation.

## Limitations

Hashes prove identity, not science or real-time availability. Logical issuance is a
retrospective assumption, not historical deployment. A/B evidence and scales stay separate;
U01 marginal intervals are uncalibrated and not jointly aggregable. No new training,
calibration, benchmark publication or Phase 04 audit is authorized.
