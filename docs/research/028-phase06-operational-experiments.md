# Phase 06 exposed operational experiments

## Status — 2026-12-04

This is the durable overnight execution register. Historical2025/Q12026 data were already
examined: these are exposed operational evaluations, never fresh forecasting tests.
Frozen plan dates, model scope, seeds, source/availability/scoring/drain contracts and
monitor thresholds remain unchanged. No independent M06.10 review or acceptance.

| Experiment | Classification | Current status |
|---|---|---|
| R01 | Accepted B real-artifact control | Completed and reused unchanged; no repeat |
| Bounded storage comparison | Two-origin real-artifact verification | Completed; report029 |
| Bounded monitoring integration | Same new two-origin run, pre-final implementation | Completed; report027, warm-up only |
| R04 | Original-model/DST48h real-artifact compatibility, seed6005 | Completed1e96c164d79f44088bf1dbdf63a23f38;07:04:31Z–07:40:11Z |
| R02 | February28d full control, seed6003 | First initialization failed memory/spill guard after49970 prepared rows; zero forecasts. One focused retry pending |
| R03 | Matching7d full control, seed6004 | Unstarted |
| F01 | Identical duplicate deliveries | Unstarted |
| F02 | Delayed/reordered observations | Unstarted |
| F03 | All-zone2h outage | Unstarted |
| F04 | Three-zone24h drop | Unstarted |
| F05 | Invalid/conflicting envelopes | Unstarted |
| F06 | Four separate crash/commit boundary recoveries | Unstarted; synthetic recovery tests are separate evidence |
| F07 | Repeated commands/competing starts/host exclusion | Completed synthetic controls at frozen February10 05Z boundary; no forecasts |
| F08 | ML03h3 exception at frozen origin | Unstarted |
| F09a/b | Synthetic61s and resource sampler responses | Completed explicit synthetic duration/sampler fixtures, no real exhaustion |
| F09c | Three distinct late-truth deadlines | Unstarted |
| M01–M04 | Monitor-only synthetic interventions | Completed; two frozen window ends and explicit synthetic support; retained results.json |

Controls/data-fault execution uses scripts/run_operational_experiment.py with durable
per-attempt JSON manifests under data/processed/phase06c-verification-v1/experiments.
Never reinitialize a partial run: use --resume with its exact physical identity.
Run SQLite ledgers retain original identities, prediction/outcome support, monitor and
alert revisions; segments retain native/sampled memory and clock ranges. Failed attempts
remain evidence. No detached unmanaged processes or concurrent heavy experiments.

Selected envelope: ADR029,2GiB DB+WAL for <=48h and7GiB longer,20GiB aggregate,
30GiB free before large admission/20GiB during. Twofold full projection and90% headroom
remain. Monthly twofold estimate6,471,416,140 bytes is a projection, not measured output.
Monitoring allowance768MiB/month, WAL64MiB, logs/export33MiB plus aggregate margin.
Check measured growth after R04 and before each later run. A ceiling does not authorize
infeasible workloads. Preserve memory/concurrency budgets and stop admission under pressure.

Seven-day faults cannot generally supply two consecutive eligible seven-day daily
statistical windows. Synthetic fixtures verify persistence; report observed missed
detections/insufficient duration rather than extending periods or tuning thresholds.
M01–M04 values are synthetic monitor fixtures, never fabricated estimator outputs.

No M06.9 completion claim until every mandatory matrix result and verification is recorded.

## R04 completed compatibility and R02 admission

R04 frozen48h/original/all263zones/four horizons/U01/seed6005 completed all48 origins,
192 jobs,100992 point rows and12624 interval triples.189360 source/schedule/accepted
deliveries. Outcome associations93102 matched_on_time,4734 source_unavailable and15780
outside_period. The two repeated New York source hours contribute526 unavailable
zone-hours, not observed zeros. Six evaluation revisions and54252 monitoring evidence
rows retain warm-up26304/reference-unavailable27948 states. Zero alert episodes is not
evidence of statistical detector sensitivity: this run has no full seven-day window or
January reference. No resource breach or failed job. End clock November10 04Z.

Total2133.779s including preparation; runner1916.256s,405.791 virtual seconds/wall second
including drain. Native peak888295424 bytes, sampled876986368, minimum available5319663616,
spill0, cache8/8. DB544043008 bytes; terminal WAL0; retained run544319691 bytes. Page
ownership132823 pages/freelist0 reconciles. Monitoring tables/indexes/health60682240 bytes,
below the64MiB floor allowance. Largest tables: deliveries110956544, schedule86396928,
predictions79499264, monitor_evidence54824960. Twofold observed DB1088086016 remains
below the frozen conservative projection1209885675. No in-place R01 mutation.

Seven bounded pre/DST/post origins reconstruct original snapshots after all later arrivals.
16569 prediction/triple rows match accepted inference scientific fields with maximum
difference0; B05 exact.80.3392s, native peak396308480, spill0. This verifies compatibility,
not an independent forecasting benchmark. Evidence R04-parity.json/R04-pages.json and
the per-attempt experiment manifest retain identities and measurements.

R02 admission measured aggregate Phase06 roots2694483670 bytes, free69388640256 bytes.
Its conservative full-scope twofold6471416140 bytes plus twice34603008-byte logs/export
allowance fits the selected7GiB/20GiB policy and30GiB-free admission requirement. The
768MiB monitoring allowance exceeds R04's measured per-revision extrapolation (~607MB
for60 comparable revisions); longer supported windows/alerts remain uncertain and are
checked during execution. No RAM/concurrency increase. R04 throughput is not a full-month
runtime guarantee. Execute a bounded3600-second cooperative segment, then remeasure
remaining time/storage. Pause preserves the complete frozen month configuration; do not
call a partial segment a completed experiment. Safe stop is the existing Runner boundary
callback, with durable state/segments and explicit --resume; no unmanaged process.

F07 duplicate command results equal; reused-ID/different-body and stale revisions return
command_conflict/state_conflict. Barrier race has exactly one running reservation and
one active_run_conflict; competing host returns workspace_owned. F09a injected61s metadata
reports an open latency alert after a completed synthetic job, with0 actual sleep/no
cancel. F09b controlled RSS7GiB, available2GiB and free19GiB each reject admission; an
ordinary healthy observation does not resolve resource alert, explicit verified recovery
does. Unique synthetic-controls-* results/databases retain these fixtures. No actual
estimator output or machine resource exhaustion is claimed.

## First R02 initialization failure and bounded remediation

Attempt R02-91bf5e60a0fe4b01863e53fa83dc15bc started10:31:59.949594Z and failed
10:33:24.265169Z,80.7469s inside bounded source preparation. Run
b743ed1806a44ce685e99f29a03dcad8 retained49970 expected/schedule rows, zero predictions,
44,998,656-byte DB. Cooperative memory/spill guard raised; the pre-correction creation
failure path discarded its sampler summary. Exact triggering RSS/available/spill sample
is unavailable and must not be reconstructed from later readings. No completed replay or
successful monthly origin is claimed. Explicit recovery marks the incomplete initialization
failed, not resumable; its original attempt manifest/log and supplemental inspection remain.

Bounded correction retains new initialization failure identity, prepared-row count and
native/sampled resource measurements, marks the new run failed, and exposes the identity
in the driver failure manifest. No resource limits, durability or scientific behavior
changed. Seven focused runner tests pass12.11s, including committed partial preparation
and no-prediction cooperative stop. A test insertion initially misplaced existing sampler
restart assertions; restored to their original test, no assertion removed. Final full
regression is running. Own-process inspection shows only that managed test process,
with no orphan local server/browser/experiment from this assignment.

Later two-second available-memory sample minimum5,140,430,848 bytes is a new observation,
not the missing failure sample. After final gate and renewed admission, permit one
focused R02 retry; a repeated material failure stops R02. Do not repeatedly initialize
or change model/period/threshold/memory scope to force success. Failed partial inputs
remain retained; no cleanup.

## Synthetic intervention evidence

scripts/verify_operational_interventions.py records explicit synthetic_fixture identity,
window ends February15/16 00Z and1,344rows/168hours in each eligible fixture. M01 JS1,
M02 MAE4/reference1, M03 coverage0.6/reference0.8 each produce pending then open alert.
Zero-change controls create zero episodes. M04 uses858rows/143hours; sequence high/
unknown/high remains pending, no invented healthy state. Results and114,688-byte alert
database retained in the unique synthetic-monitors-* directory under C verification.
An initial results export failed on a NumPy boolean; its database/log remain, and the
corrected fresh execution uses the existing JSON normalization. No estimator was called
or successful model output fabricated. These are deterministic protocol tests only.
