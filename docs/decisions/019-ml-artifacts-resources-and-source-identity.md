# ADR 019: ML artifacts, local resources and versioned provenance

**Status:** Owner-approved artifact/resource direction; exact contracts and limits proposed for M04.1 acceptance. Compatibility remains unmeasured.
**Date:** 2026-12-02

## Context

Phase 04 must support reproducible offline/inference use on 16 GB Windows and later API integration without a service now. Onboarding reproduced TD-13's exact-source-byte rejection following line-ending conversion. TD-15 limits relocated reference loading. New numerical dependencies are approved in principle, not installed or resolved.

## Decision

Version feature/model/prediction/input-scope/temporal contracts separately. Preserve original source/raw/reference/publication evidence. Store fitted transforms/category mappings, original IDs, training keys/bounds, complete configurations, selection/freeze provenance, raw/constrained/status outputs, versions/hashes and measured resources. Use native LightGBM models and explicit Ridge NPZ arrays/JSON transforms with bounded round-trip prediction verification. Publish immutable new destinations with completion manifest last, retaining failures for approved disposition.

Use source-identity-v1 for new Phase 04 experiments: exact working-byte SHA-256 plus explicitly identified UTF-8 CRLF-to-LF digest per relative source path, Git identity and visible exact/portable verification outcome. No other normalization. Retain original byte fingerprints; do not silently bypass or alter the legacy Phase 03 reader. Do not rerun benchmarks merely to obtain another identity. If needed, allow explicit reference-path override only after matching the original recorded digest and geographical contract; record both paths and preserve original manifests.

CPU training, four threads, one job, sequential horizons, sparse linear categories and compact/float32 features. Use isolated workspace spill paths and managed DuckDB connections. Its configured 4GB limit is not a process cap. Pilot before scaling; proposed envelope is 60 minutes/full fit, 24 cumulative CPU-training wall hours, 8 GiB soft/10 GiB abort resident-memory thresholds, with available-system-memory checks. Exact pilot/fit/storage budgets and retention requirements are in [specification section 10](../ml-forecasting-specification.md#10-resources-evidence-and-acceptance).

Assess released scikit-learn/LightGBM CPU wheels with Python 3.12 and existing locked numerical packages before approved installation. Freeze exact versions/defaults only after resolver/runtime checks. No dependency or lock modification during M04.1; no paid/cloud/GPU infrastructure. Preserve dependency environments, locks and accepted publications.

## Alternatives

Opaque pickled pipelines; unversioned permissive source matching; modifying canonical manifests; unrestricted concurrent training; GPU/cloud execution; automatically removing intermediate evidence.

## Rationale

Small explicit artifacts support future API inference and reproducibility. A transparent portable identity distinguishes line-ending differences without erasing byte evidence. Scoped portability extensions avoid reopening accepted phases. Resource gates make assumptions measurable before expensive work.

## Consequences

New identity/loading behavior requires meaningful synthetic rejection/portability tests during implementation. Dependency compatibility is a gate, not a completed installation claim. Over-budget or conflicting runs pause for an explicit decision. Retain candidate summaries, final models/predictions/support, failures and provenance; exact cleanup lists require owner approval. TD-14 remains deferred for the unchanged alpha-1 comparator.

## Limitations

Normalized byte identity does not prove scientific correctness or environment equivalence. Cross-platform floating results need declared tolerances rather than bitwise promises. Resident-memory sampling may miss peaks; budgets are controls rather than measured feasibility. Manifest-last publication is not atomic directory publication.
