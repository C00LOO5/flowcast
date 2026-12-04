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
| R04 | Original-model/DST48h real-artifact compatibility, seed6005 | Running1e96c164d79f44088bf1dbdf63a23f38; started07:04:31Z, warm history prepared |
| R02 | February28d full control, seed6003 | Unstarted; conditional on R04 measured resources/throughput |
| R03 | Matching7d full control, seed6004 | Unstarted |
| F01 | Identical duplicate deliveries | Unstarted |
| F02 | Delayed/reordered observations | Unstarted |
| F03 | All-zone2h outage | Unstarted |
| F04 | Three-zone24h drop | Unstarted |
| F05 | Invalid/conflicting envelopes | Unstarted |
| F06 | Four separate crash/commit boundary recoveries | Unstarted; synthetic recovery tests are separate evidence |
| F07 | Repeated commands/competing starts/host exclusion | Synthetic contract tests passed; frozen experiment evidence not yet sealed |
| F08 | ML03h3 exception at frozen origin | Unstarted |
| F09a/b | Synthetic61s and resource sampler responses | Contract tests exist; scenario evidence unsealed |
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
