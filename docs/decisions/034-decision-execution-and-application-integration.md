# ADR 034: Bounded decision execution, existing solver and additive application contracts

**Date:** 2026-12-06. **Status:** Owner-approved architecture; M07.1 planned contracts.
Only documentation/local commits authorized; no runtime, API, dashboard or pilot execution.

## Context

Existing scientific inference, catalog, local application and resource admission are
accepted. TD23 environmental available-memory pressure remains unresolved. Root scientific
lock identity is frozen; adding infrastructure or modifying the Phase06 runner is unnecessary.

## Decision

Create a later standalone flowcast.decision package with contracts/settings/policies/
optimization/simulation/evaluation/artifacts. Keep application adapters in flowcast_app;
reuse frozen inference and accepted retained forecasts. Use immutable Parquet/JSON,
completion-manifest-last publication and bounded partition restart, no mutable decision DB.

Canonical allocation uses standard-library exact arithmetic. Reference optimization lazily
accesses optimize.milp from existing SciPy1.18.1 (bundled HiGHS) in the supported locked root/backend
environment. SciPy is explicitly documented/preflighted, already provided through the
declared scikit-learn dependency and existing locks. Do not edit dependencies/locks or
claim standalone distribution support. Missing/wrong SciPy disables reference capability
explicitly. No new solver, GIS runtime, routing service, paid/cloud or GPU requirement.

Retain all existing memory/concurrency safeguards and proposed Phase07 budgets in the
[protocol](../research/038-phase07-prospective-decision-protocol.md). Pilots precede scale.
Add only bounded explicit single-epoch computation and read-only completed results/
provenance APIs, plus Decision Allocation - Simulation as fifth view. Share workspace
ownership/heavy admission and existing loopback/same-origin protections; no decision job
concurrent with operational replay. Opening views launches no experiment. Preserve four
accepted views/offline assets. Do not change Phase06 runner or operational databases.

## Alternatives

Full-workload reference MILP duplicates an exact specialized algorithm. A new database,
queue, process fleet or replay-runner extension solves no approved requirement. Editing
the scientific lock to redeclare SciPy would break frozen hash checks without necessity.

## Rationale

Concrete adapters and local immutable evidence demonstrate decision engineering while
preserving accepted science and resource boundaries. Fixed reference verification is
independent evidence without making solver vector tie behavior a product contract.

## Consequences

Later implementation needs independent reference checks, explicit dependency/version
capabilities, shared ownership/admission tests, API exporter/runtime schema changes and
browser/accessibility/offline verification. B/C/D checkpoints and final freeze require
owner approval. Standalone wheel/dependency maintenance is a future approved task.

## Limitations

No new resource feasibility measured, hard native cancellation, public/multiuser service,
automatic experiment launch, real dispatch, accepted DB migration or external publication.
TD23 and existing historical limitations remain, with no claimed software memory fix.
