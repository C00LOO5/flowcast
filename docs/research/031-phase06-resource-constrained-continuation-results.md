# Resource-constrained M06.9 continuation results — partial

**Engineering report, 2026-12-05. M06.9 and Checkpoint C remain incomplete.**
Historical replay is exposed operational evaluation, not a new independent forecasting
test, real-time TLC ingestion, or actual historical forecast issuance. No M06.10 review.

## 1. Repository state

Verified clean starting branch `development/phase-06`, HEAD
`771362a5448a70cef128873ff131ebbb437d0b64`. Main and local origin/main remain
`c308c9ae96b6d624566b572e012d2fb8aaa4bc21`. Work stays on the authorized existing branch.
Final reporting HEAD and clean-tree verification are retained in the completion manifest
and `local-commits.json`; a document cannot contain its own enclosing commit hash.
No push, merge, hosted CI, branch creation, history rewrite or cleanup.

## 2. Material local commits

| Commit | Change |
|---|---|
| bd8b443b8a2194f208d54c8f5dc39eb399e7e10f | Prospective protocol amendment, before revised heavy execution |
| 8b5b3b403e452f725c30b3c290005ef35fb433a8 | Persisted bounded continuation and fixed fault policies |
| f22c8d6b65cdd133a1207755dac0a39d6ea697dc | Read-only publication/prefix checks and operators |
| 1e7d7657be63b0a855a1cbd77f276556b43f49bb | Sustained R02 progress and full regression evidence |
| 86b6e965f215cc509c6808d21aad92eb60f4abff | Awaited sequential supervisor and retention documentation |
| c71b1faaef39e0a57c70e8c5081e22c420f4d6ba | Compact metrics, support populations and exact B05 checks |

The final documentation/sealing commit is additionally listed in `local-commits.json`.

## 3. Original versus revised matrix

Accepted R01 and original-model/DST R04 remain completed and reused, without rerunning
inference. Original monthly R02 remains partial. Original R03/seven-day real fault
requirements are deferred, not relabelled completed. Their bounded replacements below
were fixed by [protocol030](030-phase06-resource-constrained-experiment-protocol.md).

| Revised case | Scope/property | Actual status |
|---|---|---|
| R02-P14-windowed-v1 | 336 primary origins plus19 auxiliary; all four horizons/U01 h1 | Partial:308/355, first full finalization not reached |
| C12 | Shared12h h1/h3/U01 control, compare R02 overlap | Unstarted; resource/ownership dependency |
| F01 | Identical duplicate invariance | Unstarted |
| F02 | Delayed/reordered observations | Unstarted |
| F03 | Two-hour all-zone outage | Unstarted |
| F04 | Three-hour selected-zone drops | Unstarted |
| F05 | Conflicting/invalid events | Unstarted |
| F06a | Owned exit73 before ingestion | Unstarted |
| F06b | Owned exit73 after ingestion | Unstarted |
| F06c | Computing attempt before publication | Unstarted |
| F06d | After publication commit | Unstarted |
| F07 | Real repeated commands, competing starts and parity | Unstarted |
| F08 | Typed ML03 h3 inference failure, real B05 control | Unstarted |
| F09c | 25h/7d/7d+1s late truth | Unstarted |

These fault cases did not fail scientifically: no new real fault run was created.
Accepted synthetic F07/F09a-b, M01–M04 and process-crash contracts are reused separately.

## 4. Exact methodological amendment

The immutable R02 birth issuance period remains `[2026-02-01T05Z,2026-03-01T05Z)`.
Derived primary issuance is `[2026-02-01T05Z,2026-02-15T05Z)`, followed by19 auxiliary
original-run origins through February15 23Z. The hard bound is February16 00Z after
ingestion/matching at phase3, before the next forecast. R02 must remain Paused.

First eligible daily E is February9 00Z, window `[February2 00Z,February9 00Z)`.
Earliest consecutive opportunity is E10. E9 finalizes only at C=February16 00Z.
Seven selected opportunities E9–15 are correlated; E10–15 remain provisional at C16.
Whole-prefix seven-day drain and full-month completion are explicitly deferred.

C12/fault issuance is `[2026-02-10T05Z,2026-02-10T17Z)`, warm history
`[2026-01-13T05Z,2026-02-10T05Z)`, drain through February17 17Z, seed6004.
Exact separate interventions and identities are in030/ADR030. No period was selected
or changed in response to observed forecast quality.

## 5. Retained, shortened and deferred requirements

Primary retains full-2025 ML03/F04, B05,263 zones, h1/3/6/24 and independent U01 h1,
seed6003, original information sets, availability/deadlines and all scientific definitions.
Faults narrow to h1/h3/U01 h1 for horizon-independent engineering properties; accepted
R01/R04 and ongoing full-horizon R02 cover omitted execution. No estimators changed.
Short faults cannot establish long-window detector effectiveness, seasonal robustness,
long-outage robustness or a calibrated false-alert rate. Original28-day/seven-day
requirements remain visible as deferred. No fresh holdout or production-reliability claim.

## 6. Resource diagnosis

Readmission before the last segment measured minimum available5779492864 bytes and
system commit12978331648. During execution,100ms budget sampling recorded minimum
available2119958528, below3GiB. Two-second diagnostics observed2170376192 at minimum.
Native peak working set1802506240 stayed below the4GiB target; spill remained zero.

At the retained comparison snapshots, system commit increased3057197056 bytes while
worker private commit increased470138880. This does not attribute the entire pressure
increase to FlowCast. Private commit, working set and system cache have different scopes.
Toolhelp inspection exposed only five processes/four readable memory records in this
tool namespace, so other system contributors could not be identified. No unrelated
process was closed, Windows setting changed, or utility installed.

## 7. Memory correction and retry disposition

No avoidable unbounded FlowCast retention or software memory correction was demonstrated.
Three earlier traced quiescent origins are insufficient to establish a leak; native and
system series remain separate. The recorded SQLite cache setting belongs to the observer
connection, not worker cache residency. DuckDB's1GB setting is not a process memory cap.

First observed two-second guard crossing preceded the safe pause by332.32986s while the
in-flight evaluation boundary completed. This is cooperative, not hard-latency cancellation.
The sticky breach prevented the next origin's ingestion/forecast. No instability or lost
publication was observed; do not claim a bounded real-world pause latency.

After exit, a further four-second observation found minimum available4571959296 and
maximum commit14219104256, worse than pre-segment headroom/demand. No sufficiently
improved window or corrective software change justified the conditional extra attempt.
**No additional resume was attempted after the crossing.**

## 8. Selected storage envelope and admission

| Workload | Selected database+WAL ceiling | Twofold projection, bytes |
|---|---:|---:|
| Existing bounded R02 | 7.75GiB | 6609905992 at308 origins |
| C12/F07 | 2GiB | 1775315528, projected only |
| Ordinary bounded source faults | 2.5GiB | 2197228712, projected only |
| Duplicate fault | 2.5GiB | 2263017104, projected only |

R02 admission threshold7489349222 exceeds the current bounded projection. Component
projection5953720124 is also checked; actual allocation plus remaining populations and
full allowances is more conservative. All original monthly source/jobs/monitoring/
evaluation/WAL allowances remain. Original full-month v5 projection7688503892 fails the
unchanged7.75GiB admission threshold; this is not physical disk exhaustion.

Fault2.25GiB/90%=2174327193 fails, so2.5GiB is the smallest quarter-GiB ceiling fitting
the frozen projection. Aggregate stays20GiB, not24. Free-space gates30GiB before large
admission/20GiB during, twofold margin,448MiB pre-margin WAL allowance,100MiB logs and
1GiB evidence allowances remain. No memory/concurrency increase or further storage redesign.

## 9. Recovery, immutable prefix and scientific parity

Same physical R02 `4462215a1cc94d7f810a00546142bb5c` was resumed, never replaced.
All original131-origin fields remain exact:310077 predictions,524 jobs,131 snapshots,
configuration and original storage policy. All1232 current publication hashes verify;
foreign-key checks and SQLite quick_check pass. First/latest original information sets
reconstruct read-only after later ledger arrivals, without estimator recomputation.

Complete308-origin seal retains729036 prediction,1232 job and308 snapshot field digests
in `R02-prefix-at-308.json`, including scope/config/policy. Accepted B inference/batch
parity is reused; no new fault/control estimator comparison is claimed. The read-only
R01 verifier check192 hashes/63120 h1/h3 rows did not rerun inference.

## 10. Actual R02 progress and durable state

Paused February14 01Z, phase0; last completed issuance February14 00Z.
308/672 original origins completed;364 remain in the original month. Derived scope is
308/355:308/336 primary,0/19 auxiliary. Remaining28 primary+19 auxiliary=47.
The317 original origins beyond the derived bound remain deferred. No derived publication
has been marked complete or original run relabelled Completed. Original reservation stays.

Current populations:729036 immutable predictions,1232 completed jobs,257477 applied
deliveries,729036 outcome associations,710889 matched/18147 pending,176456 monitoring
records,19 evaluation revisions,147 alert episodes/1733 transitions. No parking occurred.

## 11. Eligible monitoring windows and finalization

Six eligible opportunities E9–14 exist; all are provisional. No complete seven-day
window is finalized. Earlier partial-window finalizations do not satisfy that criterion.
First-window h24 error support43132 rows/164hours; other all-zone first-window supports
44184/168hours. Latest all-zone support is44184/168hours/eight New York dates.

F-full feature reference activates January1 05Z; January P/E/U activates February2 05Z.
The frozen protocol and reference identity are unchanged. Pre-activation P/E/U records
are reference_not_active, first supported family cutoffs E9. Sparse `activity:zero` and
`borough:EWR` cohorts remain insufficient_support, including66 latest non-zone conditions;
they are not reported as healthy. Per-zone/cohort drill-down remains in the database.

## 12. Fault execution and matching controls

All13 revised case runs in section3 remain unstarted because the required primary bound
was not reached and R02 retains its paused reservation. No accepted control was repeated.
The supervisor stopped at the resource gate and created no replacement or downstream run.
No new detection delay, fault parity or recovery result can be claimed for these cases.
Actual crash/restart and synthetic-monitor claims remain limited to prior accepted evidence.

## 13. Numerical historical monitoring results

All-zone provisional seven-day windows, ending00Z; no new independent forecast claim:

| End, February2026 | ML03 h1 MAE | B05 h1 MAE | U01 coverage | ML03 h1 prediction JS distance |
|---|---:|---:|---:|---:|
| 9 | 3.219617 | 4.256802 | 0.863955 | 0.735663 |
| 10 | 3.359378 | 4.416134 | 0.858682 | 0.739604 |
| 11 | 3.346225 | 4.423859 | 0.858569 | 0.736892 |
| 12 | 3.326183 | 4.429712 | 0.859610 | 0.734319 |
| 13 | 3.345855 | 4.422748 | 0.859587 | 0.733836 |
| 14 | 3.367386 | 4.365953 | 0.858093 | 0.733888 |

At E14 ML03 MAE h1/3/6/24 is3.367386/3.707614/3.781543/3.809971; matched reference
3.180292/3.886242/4.256163/4.429187. B05 paired common MAE4.365953 at each horizon,
44184 common rows. U01 reference coverage0.855634; width12.393137; final pinball
q10/q50/q90=0.849555/1.784763/0.896721, raw=0.850222/1.785006/0.896760.
Both crossing populations happen to have1335/44184 raw crossings (3.021456%), but retain
distinct support identities. Macro coverage0.858093 across263 defined zones. ML03 final
prediction availability1/failure0/clipping0/zero0; B05 zero fraction0.068102, clipping
undefined, not coerced to zero. Raw full precision, support identities, paired/native/
final metrics, cohort and zone diagnostics remain in the retained JSON/database.

## 14. Alerts and detection interpretation

108 feature and36 prediction episodes are open under frozen persistence; no error or
coverage episode opened. Earliest eligible E9 supplies pending and E10 the next eligible
opening opportunity. This does not establish model failure, causal change or a calibrated
false-positive probability. Overlapping windows/cohorts are not independent trials.

Resource recurrence147 is open, parent2; prior resource episodes1/2 remain resolved with
their full history. No manual erasure, acknowledgement-as-resolution, suppression or
external notification. Fault detection/misses remain unmeasured for the unstarted cases.
Synthetic persistence correctness is not empirical detector effectiveness.

## 15. Negative results and limitations

The amended protocol is defensible but not completed: E15, required full E9 finalization,
C12 and all separate real faults are missing. No result or model success was fabricated.
The available-memory failure recurred across assignments despite lower worker native
peak than the earlier successful segment. No root cause or software fix is established.
Cooperative pause took minutes, not a latency guarantee. Observer process visibility and
bounded tracing limit attribution. Historical datasets were already examined.

Initial read-only/helper assumptions about lock line endings, transition column and
reference activation were corrected without database/scientific mutation. A restricted
TestClient run stalled; only verified owned test processes were stopped, and native
targeted/full runs passed. No sandbox setting or dependency was changed.

## 16. Actual time, memory and storage

| Attempt | Added origins | Runner seconds | Total driver seconds | Native peak RSS bytes | Minimum available bytes | Settled DB bytes | Sampled WAL peak bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Profiled b7e70f | 7 | 252.445802 | 326.009216 | 895778816 | 5420806144 | 963985408 | 9307112 |
| Normal adbe9b | 98 | 3678.326432 | 3712.677930 | 1861275648 | 4488372224 | 1353973760 | 13678432 |
| Resource-paused1160ff | 72 | 2975.001916 | 3017.620288 | 1802506240 | 2119958528 | 1642622976 | 15664272 |

177 new origins,6905.774150 active runner seconds;7056.307434 driver seconds including
startup/settlement. The first segment profiled three origins, so timings are not uniform
benchmarks. Paused overnight intervals are not counted as computation. All terminal WALs
zero, spill zero, cache7/8. Native maximum across segments1861275648 bytes.

Two-second left-endpoint samples attribute about1074.47 of the first normal3678.33s to
combined midnight evaluation/monitoring/health phases, not isolated pure drift overhead.
Remaining47 origins project about32.4min at the last measured rate, with uncertain future
evaluation/finalization cost; use30–45min only as a planning estimate, not admission.
Cold-start resource/runtime feasibility of the new fault cases remains projected.
Exact final logical inventory and free-space measurements are in the retention manifest;
checkpoint-at236 aggregate4920609439 bytes is historical, not the final total.
Quiescent308 inventory at09:56:52Z measures5212417435 Phase06 bytes/free66604744704;
its own output/later sealing additions are excluded explicitly. Processed evidence
7229506 bytes/43 files, raw checks869765/21 at that measurement; deleted bytes zero.

## 17. Regression verification

Scientific327 passed162.90s; coverage3369/3550 statements94.90%,950/1090 branches87.16%,
combined93.08%. Combined532 passed238.81s, one existing TD18 warning:7048/7505 statements
93.91%,1991/2314 branches86.04%, combined92.06%. Unchanged90% combined gate.
Operational145 passed61.44s and are included in the combined suite. No tests weakened.

Ruff lint/format286 files, actual OpenAPI drift, lock consistency,86 local Markdown links
and whitespace checks pass. Frontend/shared
wire contracts did not change; accepted27 frontend units/10 browsers/TypeScript/build
evidence is reused, not claimed freshly executed. Later changes are operator verification/
supervision, not the tested scientific/backend package or tests; their normal full fault
sequence is explicitly unexecuted. Invalid supervisor-window/identity checks and its real
resource-gate abort are retained. One focused implementation review, not M06.10.

## 18. Protected accepted artifacts

All332 protected identities verify, including exact scientific/backend/frontend locks,
catalog-resolved publications/models and Phase05 closure SHA256
`b8c8b578ca8bac18f174f200a0bec5e2265811b20a460eb23f25f4416979d2bd`.
B71 members are unchanged; applicable C233 and later continuation manifests retain their
immutable members. Authorized R02 progression, exact append-only log prefixes, volatile
SQLite sidecars and versioned documentation updates are separately classified. Old
manifests are not overwritten. No accepted scientific publication was regenerated.

## 19. Training ledger

55/55 completed, unchanged SHA256
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
No experimental training, recalibration, model reselection or feature-definition change.

## 20. Retained reports and evidence

[Protocol030](030-phase06-resource-constrained-experiment-protocol.md),
[ADR030](../decisions/030-resource-constrained-operational-experiments.md),
[experiment register028](028-phase06-operational-experiments.md),
[storage report029](029-phase06-storage-refinement.md),
[retention inventory](../plans/phase-06-storage-retention.md),
[accepted foundation026](026-phase06-operational-foundation-verification.md) and
[accepted integration027](027-phase06-monitoring-and-operational-integration-verification.md).

New evidence: `data/processed/phase06c-resource-constrained-v1/`; raw commands/logs and
coverage files: `data/tmp/phase06c-resource-constrained-checks/`. Important members:
`preservation-at-308.json`, `R02-prefix-at-308.json`,
`snapshot-publication-verification-at-308.json`, `monitoring-and-projection-at-308.json`,
`resource-crossing-analysis-at-308.json`, `conditional-retry-decision-at-308.json`,
attempt manifests/resource JSONL, matrix progress, final inventory and completion manifest.
No duplicate full database, full feature matrix or per-origin output archive. No new
screenshots; accepted unchanged desktop/narrow screenshots stay in the prior C root.

## 21. Processes and resumable state

The simulation worker and awaited supervisor exited after the resource gate. No child
was detached; no server or browser was started by this assignment. Known test/verification
processes finished. Final lock check confirms ownership available; global process-list
visibility remains limited. The active index intentionally retains this paused R02,
not an active computation. Next unissued boundary is February14 01Z/phase0; no competing
run may steal the reservation. Resume requires fresh resource admission and owner review.

## 22. Technical debt

TD22 lossless refinement stays accepted; the bounded projection fits, while original
full-month capacity remains unverified. No new storage optimization or ceiling increase.
TD23 remains an environmental/resource blocker; stable earlier segments did not resolve
it. No memory algorithm fix is claimed. The observed multi-minute cooperative pause and
limited attribution are disclosed within TD23. Other deferred debt remains deferred.

## 23. Revised M06.9 acceptance

**Partial.** Prospective amendment, preserved science, sustained replay, supported
monitoring, immutable publication and applicable regression gates are demonstrated.
Required full-window finalization and all new control/fault comparisons are not.
No M06.9 completion commit is claimed; local commits describe partial progress accurately.

## 24. Checkpoint C

**Incomplete.** Owner acceptance of TD22/M06.6–M06.8 stands. This report does not change
that acceptance or imply formal Phase06 closure.

## 25. M06.10 readiness

**Not ready.** No independent review began. Owner review and a demonstrably suitable
memory window are needed to continue the existing R02 through its47 remaining bounded
origins and proper finalization, then the matching control and separate revised faults.
Do not lower guards, delete retained evidence, restart R02, or silently change the protocol.
