# M06.9 owner-freed-memory retry — partial results

Engineering record, 2026-12-05. **M06.9 and Checkpoint C remain incomplete; M06.10 has
not started.** This is exposed historical operational evaluation, not independent
forecast validation, live TLC ingestion or actual historical forecast issuance.

## Repository and authorization

Starting checkout was clean `development/phase-06`, HEAD
`685ed7794240376911e14c9d2fbbf5f3d852ae99`. Main and local origin/main remain
`c308c9ae96b6d624566b572e012d2fb8aaa4bc21`. The owner said “try again...memory is freed”.
Read-only preflight confirmed improved headroom and justified the one conditional retry
per the current resource-constrained assignment. No guard, memory/concurrency limit,
reference, threshold or prospective [protocol030](030-phase06-resource-constrained-experiment-protocol.md)
was changed. [Report031](031-phase06-resource-constrained-continuation-results.md) and its
308-origin seal remain historical and unchanged.

Local commit `bc2c333a2e567b995900bd4468365a9701ea050b` adds a supervisor resource-history
admission check and five tests. Terminal success/normal pause cannot override a retained
breach, sub-3GiB minimum or missing resource evidence before admitting another child.
This is an orchestration safeguard, **not a demonstrated memory correction**. The final
descriptive evidence commit and checkout state are in the new completion manifest;
this document cannot contain its own enclosing commit identity. No push or merge.

## Resource preflight

Four-second native observation: minimum available **6,541,692,928** of16,435,761,152
physical bytes; maximum system commit12,907,515,904 of32,541,888,512 bytes. Free disk
66,603,995,136 bytes. Original R02 database1,642,622,976 bytes, terminal WAL0. Host lock
available; the index still reserved the same paused R02, not another active worker.
All96 prior sealed members and the complete308-origin field prefix verified before
continuation. No unrelated process was terminated or Windows setting changed.

The system counters and worker working set have different scopes. Native telemetry
measures Windows working set/private commit, not a Python-only memory estimate. Global
process visibility is restricted; no attribution of all system pressure to FlowCast or
an unrelated process is justified.

## Same-run recovery and actual execution

Physical run identity remains `4462215a1cc94d7f810a00546142bb5c`, original monthly
configuration, issuance boundaries, seed6003 and model/source/reference identities intact.
No replacement, regeneration, restart from February1 or destructive migration occurred.

| Attempt | Actual UTC interval | Origins added | Runner seconds | Driver seconds | Native peak RSS bytes | Minimum available bytes | Settled DB bytes | Sampled WAL peak bytes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0c23e8b10d5445bfa859800b15719144 | 12:21:33–12:27:07 | 8 (308→316) | 290.821303 | 333.598048 | 630554624 | 4714647552 | 1666310144 | 9953952 |
| ec451c19b3bf4544992aa344693ffb06 | 12:27:25–12:43:45 | 16 (316→332) | 924.758830 | 979.824474 | 1655197696 | 3031994368 | 1738878976 | 10580192 |

The first attempt ended in normal cooperative host_shutdown pause at February14 08Z,
phase7. Its driver reports86.651149 virtual seconds/wall second (requested speed0,
unthrottled). The second was an awaited child of matrix supervisor
`2abd5b06e9a840ea9f48d9b25a71edf8`, exited after a resource stop, and prevented all
downstream admission. Runner and driver timing scopes differ; the failed attempt's
runner duration is the durable segments record, not a fabricated success result.

Actual rates were36.353 and57.797 runner seconds per added origin. Across both attempts,
24 added origins used1215.580133 runner seconds and1313.422521 driver seconds, excluding
the gap between commands. This is measured throughput, not the earlier HTTP benchmark.
An extrapolation for the23 remaining bounded origins is roughly14–22 minutes of runner
work **plus unmeasured finalization/recovery overhead**, contingent on sustained headroom.
It is not admission to another retry or a completion-time guarantee.

## Resource recurrence and safe stop

The existing3GiB available-memory guard is3,221,225,472 bytes. The100ms budget sampler
recorded3,031,994,368 bytes and a sticky memory_or_spill_limit breach. The2s diagnostics
recorded a minimum3,061,657,600 bytes; maximum system commit17,888,649,216 bytes. Native
worker peak1,655,197,696 stayed below the4GiB target. Spill0; model cache7/8; horizons
and quantiles stayed sequential. No memory or concurrency limit was relaxed.

The first observed2s crossing preceded safe segment completion by332.142761 seconds
while the in-flight monitoring boundary completed. This is cooperative cancellation;
there is no hard pause-latency guarantee. The next origin was not issued. No instability
or publication loss was observed. Worker private commit, system cache and total system
commit are not interchangeable. No software leak/root cause was established.

This is recurrence after the allowed improved-environment retry. **No further heavy
execution is authorized in this assignment under its recurrence rule**, even if a later
point sample recovers. No C12 or fault child was created. TD23 remains unresolved shared
resource pressure, not a software fix or a resolution inferred from the short success.

## Durable checkpoint, populations and preservation

Paused **2026-02-15 01:00Z, phase0**, reason “Cooperative memory/spill admission failed”.
Last completed issuance is February15 00Z. Original month332/672 completed,340 remain.
Derived R02-P14-windowed-v1 is332/355:332/336 primary,0/19 auxiliary. Remaining4 primary
plus19 auxiliary=23. The317 original origins beyond the bound remain deferred.
The February16 00Z/phase3 bound has not been reached; R02 was not parked or marked Completed.

| Retained population | Count |
|---|---:|
| Immutable prediction records | 785844 |
| Completed jobs / verified publication hashes | 1328 /1328 |
| Immutable snapshots | 332 |
| Applied / accepted deliveries | 263789 /263789 |
| Outcome associations | 785844 |
| Matched on time / pending | 767697 /18147 |
| Monitoring evidence records | 194540 |
| Evaluation revisions | 21 |
| Alert episodes / transitions | 148 /2023 |

The entire previously sealed308-origin prefix remains field-exact:729036 predictions,
1232 jobs,308 snapshots, original config/anchors/storage policy and bounded scope. The
original131-prefix check also passes. New complete332-prefix digests and all1328
publication hashes verify read-only; foreign-key check returns no violations. This
checks immutability and publication integrity; it is not a new independent batch
inference parity experiment. Accepted Checkpoint B scientific parity and308-snapshot
reconstruction evidence are reused. No full model inference was rerun for verification.

## Monitoring references, windows and numerical results

Reference identity remains
`ff5fc5d416dd381bb0b79bd3138a6900124ce7e78c17e27fb6de6f1d0103309d`.
Feature training reference activates January1 05Z; January prediction/error/U01
reference activates February2 05Z. No unavailable outcome entered an earlier reference.
No bins, calendar weighting, minimum support, thresholds or scientific definitions changed.

All seven eligible E9–15 seven-day windows now exist, each still **provisional**.
There are **zero finalized complete seven-day windows**. E9 finalizes only at C16;
E10–15 remain right-censored at the approved bound. No shortcut finalization was used.
The E9–14 values in report031 remain retained; the newly reached E15 values are:

| Horizon | ML03 MAE | Matched reference MAE | B05 paired common MAE | Common scored rows |
|---|---:|---:|---:|---:|
| h1 | 3.369235 | 3.180292 | 4.275966 | 44184 |
| h3 | 3.749657 | 3.886242 | 4.275966 | 44184 |
| h6 | 3.853357 | 4.256163 | 4.275966 | 44184 |
| h24 | 3.823209 | 4.429187 | 4.275966 | 44184 |

U01 h1 empirical coverage0.8575502444 versus reference0.8556343925 and nominal0.8;
interval availability1, mean width12.2767228670. Final pinball q10/q50/q90
0.8382486212/1.7784992825/0.8970043990; raw
0.8386994374/1.7787952387/0.8970484669. Each raw crossing population has1321/44184
(2.989770%), but all-finite and available-target support identities remain distinct.
Macro coverage0.8575502444 across263 defined zones. ML03 h1 pooled RMSE9.186710,
macro RMSE4.935026; undefined zone denominators remain excluded explicitly.

ML03 h1 prediction base-2 Jensen–Shannon distance0.736663; h1 feature
geo_city_lag_0=0.641579. B05 prediction distance0; rolling_fraction_24 distance0.
Current ML03 prediction availability1/failure0/clipping0/zero0. Seven-day support44184
zone-hours=263×168 hours; those correlated rows are not independent statistical trials.
Sparse cohorts/per-zone insufficient-support states stay explicit in the database;
provisional/insufficient is not reported healthy. Full precision, pooled/macro metrics,
support identities, zone and cohort drill-down remain in the database and retained JSON.

## Alerts, false alerts and negative results

108 feature and36 prediction episodes remain open under frozen persistence, with no
error-degradation or coverage episode. E9 pending/E10 opening history is retained.
These are control-run distribution alarms without corresponding observed performance
failure; they are potential operational false positives, **not a calibrated false-alert
rate or proof of model/causal failure**. No retrospective threshold tuning occurred.

Resource episode147 resolved through the explicit healthy-resume lifecycle; recurrence
148 is open, parent147. Earlier resource episodes1/2 remain resolved and history intact.
No manual alert erasure, acknowledgement-as-resolution, suppression or external notification.
No new fault detection delays, missed-detection rates or parity comparisons can be
claimed for unstarted cases. Accepted synthetic persistence tests establish contract
behavior, not empirical detector effectiveness.

## Complete experiment status matrix

| Experiment | Status at this stop |
|---|---|
| R01 accepted original control | Completed, reused; no rerun |
| R04 original-model/DST compatibility | Completed, reused; no rerun |
| Original R02 February672-origin control | Partial332; full-month requirement deferred under030 |
| R02-P14-windowed-v1 | Partial332/355; seven provisional windows, first finalization missing |
| Original R03/seven-day real faults | Deferred under030; not relabelled completed |
| C12 matching12-hour control | Unstarted; R02 ownership/finalization and resource dependency |
| F01 identical duplicates | Unstarted |
| F02 delayed/reordered deliveries | Unstarted |
| F03 all-zone outage | Unstarted |
| F04 selected-zone drops | Unstarted |
| F05 conflicting/invalid events | Unstarted |
| F06a before-ingestion crash | Unstarted |
| F06b after-ingestion crash | Unstarted |
| F06c before-publication crash | Unstarted |
| F06d after-publication crash | Unstarted |
| F07 duplicate commands/competing starts | Unstarted |
| F08 typed inference failure | Unstarted |
| F09c late outcomes | Unstarted |
| Accepted synthetic process contracts, F07/F09a-b, M01–M04 | Completed evidence reused within its original scope |

No scope/period/seed/model change was made to force admission. The prospective separate
control/fault scopes, matching rules and limitations remain in030. No synthetic monitor
perturbation was represented as successful estimator output.

## Storage envelope and retention

R02 database+WAL ceiling remains7.75GiB, aggregate20GiB, before/during free-space gates
30/20GiB, with the required2x projection and90% admission threshold7,489,349,222 bytes.
At332 origins the bounded projection is**6,645,223,944** bytes, including observed
allocation/remaining populations and full monitoring/WAL allowances. Component projection
5,953,720,124; full-birth monthly projection7,688,503,892 still fails unchanged admission.
These are estimates, not measured completed-run sizes. No new storage refinement or limit
increase. TD22 accepted lossless refinement stands; full-month feasibility is unproven.

Measured database growth this retry96,256,000 bytes. Peak sampled second-attempt DB+WAL
1,749,172,448 bytes; settled DB1,738,878,976, terminal WAL0, spill0. Existing historical
WAL peak403,121,432 is still relevant; this small later peak does not reduce its allowance.
The exact all-Phase06 inventory and final metadata delta are in the new manifest and
[retention inventory](../plans/phase-06-storage-retention.md). No deletion, duplicate full
database, full feature matrix or per-origin output archive. Old evidence is retained.

## Verification, regression limits and protected artifacts

Five supervisor safeguard tests passed in0.11s using the existing backend environment
and unique ignored basetemp/cache. They cover sticky breach, low recorded minimum,
missing evidence, exact guard boundary and planned-crash evidence. No network or heavy
model work. Ruff/format, OpenAPI drift, Markdown local links, Git whitespace and exact
lock/protected evidence checks are retained with the new completion evidence.

Prior unaffected completed gates are reused: scientific327 tests; combined532 tests,
92.0562% combined statement+branch coverage (93.9107% statements/86.0415% branches);
145 operational tests included. The90% gate is unchanged. The new operator safeguard
adds5 tests: **a fresh full537-test combined run/coverage gate has not been run after
that correction**. It remains required before later completion; repeating heavy gates
after the recurrence would contradict this assignment's stop rule. Scientific/backend
production package trees and API/frontend are unchanged from the prior full-gate source.
Accepted unchanged frontend27 unit/10 targeted browser, TypeScript/build/runtime-contract
evidence is reused; no fresh browser screenshots or frontend refinement was necessary.

All332 protected files, Phase05 closure, scientific/root/backend/frontend dependency
lock bytes and accepted Checkpoint B/C immutable evidence verify. The earlier96-member
seal SHA remains `78366f724a23486bbb1259a0be34929838dbf5107829a39c9ebcf2a8f2b82b1c`.
Authorized same-run progression, exact old append-only log prefixes, volatile sidecars
and versioned documentation updates are separately classified. No old manifest overwritten.
Training ledger stays **55/55**, SHA
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
No training, recalibration, model reselection, accepted publication regeneration or new data.

## Evidence, processes and next boundary

A final documentation diff exposed a Windows default-codepage conversion in three
reporting files. Their original UTF-8 content was restored from the pre-report commit,
then only intended status additions reapplied with explicit UTF-8. A separate corrective
commit retains history; scientific and operational artifacts were unaffected.

New evidence root: `data/processed/phase06c-resource-constrained-retry-v1/`, including
preflight, old-seal preflight, protected checks, complete332/accepted308 prefix proof,
prior-seal classification, outcome/publication verification, compact monitoring,
resource recurrence analysis, retention and final completion manifest. Fresh UUID attempt
manifests/resource series and supervisor progress were added to the earlier v1 root;
no previously sealed member was overwritten. Raw new logs/check helpers are retained
under `data/tmp/phase06c-resource-constrained-retry-checks/` and the earlier checks root.

Both worker and awaited supervisor exited. No detached process, server or browser was
started; the host ownership lock is available. The paused R02 reservation remains and
must not be stolen or parked before its approved bound. Process visibility is limited;
final known-process/lock observations are in the completion evidence. No remaining
assignment computation is intentionally active.

TD23 remains material and unresolved. All unrelated deferred technical debt stays deferred.
The remaining23 bounded origins, correct E9 finalization and all13 separate real cases
are still outstanding. **M06.9/Checkpoint C are incomplete and not ready for M06.10.**
Stop here for owner review; no independent review or formal phase closure was attempted.
