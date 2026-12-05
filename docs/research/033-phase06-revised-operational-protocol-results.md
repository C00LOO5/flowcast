# Revised M06.9 operational protocol results

Engineering completion record, 2026-12-05T21:01:50.690011+00:00. **The revised M06.9 engineering
criteria are satisfied and Checkpoint C is ready for owner review.** M06.10 has not started;
this is not formal Phase06 acceptance or closure. Historical replay remains an exposed
operational evaluation, not a fresh independent forecasting test, actual historical
issuance, real-time TLC ingestion or a production/latency guarantee.

## 1. Repository state and scope

Started clean on `development/phase-06` at `08bc3fecb8986c802dc9b367df1c6c494bd21f58`.
Main/local origin remain `c308c9ae96b6d624566b572e012d2fb8aaa4bc21`. The final descriptive
local completion commit and clean status are bound in
`data/processed/phase06c-completion-v1/completion-evidence.json`, created after that commit.
No push, merge, hosted CI, cleanup, new dependency/data/training, threshold/reference,
feature/model, scientific-source, resource-envelope or protocol change.
Accepted [protocol030](030-phase06-resource-constrained-experiment-protocol.md) remains
authoritative; reports031/032 and all historical seals remain unchanged.

## 2. Local commits

The following are this assignment's commits before the final completion-documentation
commit; its full identity is recorded in the closing manifest, avoiding a self-reference.

```text
0c24f255111a64f2296e9cb818d4508ec7cc0db2 Record admitted segmented R02 continuation through 342 origins
b7aa18257fb7521017cc9f6d113e15fb1e600495 Verify bounded R02 primary evaluation at its frozen finalization cutoff
363c1cdb8c4bae4fcc7e64d1f99590472cdd76ee Complete fresh regression gates before the revised fault matrix
cc1710ca483a5dfac914b5b7c250102a99c9e96f Make live resource inventories efficient and resume the same paused control
8d58bd8853c78e7b45f72990423c305da0888ef4 Record exact primary control and duplicate-invariance comparisons
4f5c4aa59f9bb32b59d0fb93522bd98114231276 Retain arrival-aware and geographical outage experiment evidence
0e65bc041c82cd118f4b0f4e30cc61f13998b9d0 Verify all four real crash boundaries against the matching control
292f793ea035d66224ba9b3767fbe78089bbe18c Preserve inference failure and invalid-delivery comparisons after desktop recovery
```

Only `cc1710ca483a5dfac914b5b7c250102a99c9e96f` changes tracked Python runtime/source behavior:
equivalent fresh inventory traversal and validated same-control recovery. The others
retain verified progress. The previously accepted methodological amendment was committed
at `bd8b443b8a2194f208d54c8f5dc39eb399e7e10f` before revised execution.

## 3. Resource preflight and unchanged admission

Five initial samples over4s: minimum available5659029504 bytes; physical16435761152;
maximum committed13283069952; commit limit32541888512; free66434625536. Host lock free,
same R02 reservation, DB1738878976/WAL0,332 origins; no surviving assignment worker.
Full initial332 raw prefix,45 latest-seal members and protected332 identities verified.

One active simulation and one heavy operation globally; process target<4GiB, pause>6GiB
RSS or available<3GiB. Cache8, sequential horizons/quantiles, DuckDB1GB/two threads,
shared spill1GiB, log100MiB/evidence1GiB per run. R02 cap7.75GiB, C12/F07 cap2GiB,
other revised faults2.5GiB, aggregate20GiB, free30GiB before/20GiB during. Twofold
storage margin and90% admission threshold unchanged. Bounded projection updated from measurements
6654139328 fits7489349222; frozen component projection5953720124 also fits. Original
monthly projection7688503892 fails this admission threshold and remains deferred.
Fault twofold projections2197228712 (F01:2263017104) fit their existing2.5GiB/90% gate.

## 4–6. Same R02 recovery, origin accounting and required drain

Original physical run `4462215a1cc94d7f810a00546142bb5c`, unchanged full-month birth config,
same snapshots/jobs/IDs/publication hashes/availability/provenance. Fresh managed workers
added10,9,4 origins, giving355/355 bounded origins,1420 completed jobs and840285 records.
All1420 publication hashes verified. Original332-origin raw prediction/job/snapshot,
config/anchors/policy/scope prefix remains exact; original131 check also passes.

Primary336 origins:795312 records,793208 matched/2104 pending. Auxiliary19 origins:
44973 records,31297 matched/13676 pending. No matched record violates availability or
deadline. Required inclusive C16 ingestion/matching and E9 maturation completed before
the hard pause at February16 00Z/phase3, before a new forecast/persistence opportunity.
The derived `R02-P14-windowed-v1` evaluation is complete; original R02 remains
**Paused355/672**,317 beyond-bound origins and full-prefix drain deferred as approved.
It was explicitly parked, with index audit and byte-identical database, to allow cases.
Resumption beyond that accepted bound requires owner authorization; no replacement run.

Primary publication SHA256:
`6dd5b2ba1fd8f563bc2394dfd38f9eca76a57b685c5d394800692bd07fd34675`.
Source DB SHA256 is separately bound in that publication and verified at closing.

## 7–8. Monitoring reference eligibility, finalization and numerical behavior

Seven selected daily E9–15 windows: E9 is final only at proper C16 cutoff; E10–15 are
explicitly provisional/right-censored. No whole-prefix final metric is asserted. F-full
activates January1 05Z; January prediction/error/U01 reference activates February2 05Z.
Reference identity `ff5fc5d416dd381bb0b79bd3138a6900124ce7e78c17e27fb6de6f1d0103309d`
and frozen `phase06-monitoring-v1` thresholds unchanged. No pre-activation prediction,
error or coverage alert. Calendar weighting, cohorts, support IDs and undefined values
are retained. Most all-zone windows have168 hours/44184 rows; E9h24 has164/43132.

## Numerical primary monitoring observations

All-zone seven-day windows; final/provisional flags are part of every value.

| Window end UTC | Status | ML03 h1 MAE | B05 h1 MAE | U01 coverage | U01 width | ML03 h1 prediction JS |
|---|---|---:|---:|---:|---:|---:|
| 2026-02-09 00:00Z | Final | 3.219617 | 4.256802 | 0.863955 | 12.398095 | 0.735663 |
| 2026-02-10 00:00Z | Provisional | 3.359378 | 4.416134 | 0.858682 | 12.426757 | 0.739604 |
| 2026-02-11 00:00Z | Provisional | 3.346225 | 4.423859 | 0.858569 | 12.356536 | 0.736892 |
| 2026-02-12 00:00Z | Provisional | 3.326183 | 4.429712 | 0.859610 | 12.318054 | 0.734319 |
| 2026-02-13 00:00Z | Provisional | 3.345855 | 4.422748 | 0.859587 | 12.336627 | 0.733836 |
| 2026-02-14 00:00Z | Provisional | 3.367386 | 4.365953 | 0.858093 | 12.393137 | 0.733888 |
| 2026-02-15 00:00Z | Provisional | 3.369235 | 4.275966 | 0.857550 | 12.276723 | 0.736663 |

The108 feature/36 prediction episodes remain open; all4 resource episodes are resolved
through verified healthy-resume history. No error-degradation or coverage episode opened.
Control distribution alarms are potential attention burden without observed error failure;
they do not establish causal change, model failure or a calibrated false-positive rate.
The seven overlapping windows are correlated. Short faults cannot provide two full
seven-day windows; synthetic persistence correctness remains separate from empirical
detector effectiveness. No threshold/reference tuning or automatic model action.

All-zone support, per-cohort insufficient-support reasons, raw/final U01 crossing populations,
pinball and paired ML03/B05 metrics remain at full precision in retained evidence.
A lightweight448-check numerator/denominator arithmetic consistency pass agrees within
1e-12; this is not a new inference/batch forecasting experiment or independent holdout.



At E15, ML03 MAE h1/h3/h6/h24 is3.3692354574/3.7496567794/3.8533569961/3.8232086624;
matched references3.1802917625/3.8862417932/4.2561634720/4.4291873760. B05 paired
MAE4.2759657714. U01 coverage.8575502444 versus reference.8556343925 and nominal.8;
width12.276722867. Final q10/q50/q90 pinball.8382486212/1.7784992825/.8970043990;
raw.8386994374/1.7787952387/.8970484669. Both crossing populations have1321/44184,
with separate support identities. Full-precision pooled/macro and cohort evidence retained.

## 9. Exact revised experiment status

Every case uses the prospectively fixed12 issuances `[February10 05Z,February10 17Z)`,
263 zones, full2025ML03/F04+B05 h1/h3 plus independentU01h1,seed6004,672h warm history
and required drain through February17 17Z. Each has12 snapshots,24 terminal horizon
jobs,12624 point records+3156 U01 triples=15780 unique records and24 publication hashes.
F08 has23 completed jobs and1 deliberately failed job; all other cases have24 completed.
No partial, blocked or unstarted revised case remains. Run identities remain distinct.

| Case | Physical run | Status | Verified property |
|---|---|---|---|
| C12 | `4480e1eaa8924dde8c98d2f719ee3bd5` | Complete/verified | No-fault control; all15780 scientific rows equal R02 overlap, maximum0; no alerts, statistical warm-up |
| F01 | `94752d86dcc349c0999ea2c8d6d03913` | Complete/verified | 325 identical duplicates; all scientific values, normalized outcomes and pooled/macro metrics exact |
| F02 | `6e0fe7bba1bc4231b7edccf06e808294` | Complete/verified | 78 source-order inversions;1294 late matched;8480 post-fault rows changed; delivery alert remains open at bounded end |
| F03 | `17ba5b2309744737860f5427f0fe7e20` | Complete/verified | All-zone2h drop;2630 final missing outcome associations; snapshots retain missingness; delivery alert resolved |
| F04 | `0e1f2171454141f6960f17a0e94fa9b8` | Complete/verified | Three-zone3h drop;45 final missing outcome associations; delivery alert resolved |
| F06a | `c32479ac554b458b9b2f2dfebdcc00c2` | Complete/verified | Exit73 before ingestion; same-run recovery; scientific/outcome/pooled-macro metric parity exact |
| F06b | `5045b032d8f64efeb8b19e69e3072376` | Complete/verified | Exit73 after ingestion; same-run recovery; scientific/outcome/pooled-macro metric parity exact |
| F06c | `2fe672ac7193489e89b2e0ac4c8ebd3b` | Complete/verified | Exit73 before publication; one interrupted real computing attempt retained; exact recomputation from original snapshot |
| F06d | `4538cb79e269428d8d3aa549aec50e0c` | Complete/verified | Exit73 after publication; committed batch preserved; no duplicate visible rows; exact control parity |
| F08 | `ae46ca34fc0c4c09831cc97c46667d51` | Complete/verified | 263 typed ML03h3 failures;15517 unaffected scientific rows exact; real B05/U01 unaffected; inference alert resolved |
| F05 | `080b1fc61c65489b8d3fa733ae4c003b` | Complete/verified | 179890 applied/1 conflict quarantined/3 invalid rejected;10 final missing outcome associations;12624 required rows exact; quality alert resolved |
| F07 | `0692b770f9de49b99cd642264e6c6276` | Complete/verified | Duplicate command idempotency, changed-body/stale409, actual competing starts and host-lock conflict; winner exact; loser stopped0 origins |
| F09c | `da2508e16dcc4d15a5cb9f01a74bc1a7` | Complete/verified | All3 late deliveries excluded from history;6 matched-late outcomes,3 beyond-deadline unscored;14719 on-time/1052 outside-period; delivery alert resolved |

Accepted R01/R04 and synthetic process/M01–M04 evidence are reused without reruns.
Original672-origin R02 and original seven-day R03/fault matrix remain deferred under030;
they are not relabelled completed. Shortened scopes were accepted prospectively, not
chosen after looking at fault results.

## 10. Comparison, support losses, alerts and negative results

Invariant C12/F01/F06/F07 rows and applicable outcome/pooled-macro metrics match with
maximum difference0. B05 scientific controls are exact wherever comparable. Arrival
faults legitimately change information sets and ML/U01 values; F02 changes8480 rows,
maximum point change306.2259518587, while7101 required pre-fault/B05 rows are exact.
F03/F04 preserve9468/11046 required exact rows;6192/3633 other rows change. Missing
observations remain unavailable, never filled as recorded zeros. F08 typed failures
remove263 applicable ML03h3 scoring rows even though their actual outcomes are available.

F02 ML03h1 final own-support MAE3.0981435409 versus C12 2.1729760688 (3156 rows each);
U01 coverage.7886565272 versus.8555133080. These controlled information-set changes do
not establish independent model accuracy or statistical detector sensitivity. F02 delivery
alert first appears February10 08Z and remains open: the bounded source period supplies
no subsequent pair of eligible healthy deadline cohorts. Do not manually resolve it.
F03 delivery alert first11Z/resolved14Z; F04 first13Z/escalated/resolved17Z. Resolution
of recent healthy cohorts does not restore lost observations. F08 inference alert first
05Z/resolved07Z; the injected exception is detected at that issuance boundary.
A first closing-helper assertion incorrectly expected24 completed jobs in F08; the helper
was corrected to its approved23 completed+1 failed expectation. Original helper/failure
evidence retained; this was not a runtime defect or an experiment rerun.
A second closing-helper assumption required a NULL active-index pointer. All prior checks
passed before that assertion. The accepted index retains the last completed run and
permits later activation to replace a terminal pointer; F09c is Completed and no worker
owns the host lock. The helper now records this nonblocking pointer accurately. No index
row was erased or runtime behavior changed. Both failed assertions/source copies retained.
Historical source checking also distinguishes exact raw Git blob bytes from normal
Windows checkout-filter bytes. The old supervisor test's sealedLF bytes match the raw
blob exactly; blindly applying CRLF filters was a helper mismatch, not an artifact failure.
Exact matching representation is recorded; no historical source/manifest was rewritten.
F05 quality alert first13Z/resolved15Z; invalid rows never replace historical truth.
F09c applied179889 deliveries, accepted2 only for eligible outcomes and retained1 beyond
the outcome deadline. Six ML03/B05/U01 associations matched late; the third zone's3
associations remain beyond_deadline_unscored. No late event reentered history.7101
required control rows exact;4737 post-fault rows legitimately changed, maximum point
change33.6766841542. Delivery warning resolved through eligible healthy cohorts.

F03 U01 all-finite crossing210/3156 differs from available-target133/2630; support IDs
remain distinct. Sparse-zone/cohort unsupported values and short-window warm-up states
are retained. No full seven-day statistical fault window pair exists, so empirical feature,
prediction, error or coverage fault detection/persistence is **not demonstrated**. No
fault duration extension, threshold tuning or fabricated successful estimator output.
Primary control108 feature/36 prediction episodes may impose attention burden; no observed
error/coverage episode supports calling them model failures. C12 has zero alerts but only
statistical warm-up, not a calibrated false-positive estimate. Detection clocks, transitions,
misses/unassessable cases and finalized/provisional flags are preserved in matrix proofs.

## 11. Actual case runtime and storage

Seconds below are supervisor case wall time including verification. C12 and F08 values
cover their last recovery/comparison only; earlier attempts remain separate, not erased.
All case terminal WALs are0. Outside-period1052 rows are explicit exclusions, not failures.

| Case | Settled DB bytes | Latest supervisor seconds | Effective completion throughput (includes setup/drain/verification) | Outcome populations |
|---|---:|---:|---|---|
| C12 | 359469056 | 215.156 | recovery/drain only | matched_on_time:14728; outside_period:1052 |
| F01 | 362233856 | 596.781 | 72.39 origins/hour | matched_on_time:14728; outside_period:1052 |
| F02 | 362270720 | 984.484 | 43.88 origins/hour | matched_late:1294; matched_on_time:13434; outside_period:1052 |
| F03 | 358629376 | 565.781 | 76.35 origins/hour | matched_on_time:12098; missing_final:2630; outside_period:1052 |
| F04 | 359391232 | 565.485 | 76.39 origins/hour | matched_on_time:14683; missing_final:45; outside_period:1052 |
| F06a | 359534592 | 563.860 | 76.61 origins/hour | matched_on_time:14728; outside_period:1052 |
| F06b | 359297024 | 600.015 | 72.00 origins/hour | matched_on_time:14728; outside_period:1052 |
| F06c | 359387136 | 578.797 | 74.64 origins/hour | matched_on_time:14728; outside_period:1052 |
| F06d | 359464960 | 574.640 | 75.18 origins/hour | matched_on_time:14728; outside_period:1052 |
| F08 | 360235008 | 264.562 | recovery/drain only | matched_on_time:14728; outside_period:1052 |
| F05 | 359428096 | 1037.000 | 41.66 origins/hour | matched_on_time:14718; missing_final:10; outside_period:1052 |
| F07 | 359485440 | 1194.515 | 36.17 origins/hour | matched_on_time:14728; outside_period:1052 |
| F09c | 362147840 | 1088.922 | 39.67 origins/hour | beyond_deadline_unscored:3; matched_late:6; matched_on_time:14719; outside_period:1052 |

| Attempt | Retained state | Driver seconds | Native lifetime peak RSS bytes | Minimum available bytes (100ms) | Sampled WAL peak bytes |
|---|---|---:|---:|---:|---:|
| C12 / C12-2688957a4de44f4e90dc500396b22830 | completed | 193.8656508999993 | 531853312 | 6651473920 | 4161232 |
| C12 / C12-5ca39c685b3a44b0979badd43c3c2a07 | paused | 1583.8070389999775 | 718958592 | 6338068480 | 99300272 |
| F01 / F01-9d2c16911ba44031946e449881142266 | completed | 580.607145499991 | 673148928 | 6654590976 | 102307872 |
| F02 / F02-8ff82b63d0604d049f5b0a9dd7f12c44 | completed | 964.0776136000059 | 703692800 | 6608990208 | 93783592 |
| F03 / F03-4c18ad504048457cb62d8419c72d324e | completed | 545.5517172999971 | 671846400 | 6697181184 | 99605152 |
| F04 / F04-fec81ac749d642ccb750901f96dde8e3 | completed | 545.1319352999853 | 670003200 | 6689890304 | 98896512 |
| F05 / F05-e8de9d4f2ee747969a78bae42954028d | completed | 999.9327875000017 | 693370880 | 4409843712 | 132219072 |
| F06a / F06a-6b002a295a274630a8970b3974e5d17f | completed | 445.5522656000103 | 668291072 | 6685626368 | 98010712 |
| F06a / F06a-ec5cd0148b514bc1bacfacf18de78db5 | crash_injected | unavailable | 512516096 | 6757810176 | 30434472 |
| F06b / F06b-1ffa13fabcfe4dbaba3e63bb8e832bda | completed | 408.8476427999849 | 668020736 | 6654935040 | 359132192 |
| F06b / F06b-c8dab13f67614f2ea4a409f22d806f04 | crash_injected | unavailable | 513355776 | 6806343680 | 359132192 |
| F06c / F06c-7fec55352d0b4307ad9883a6e02001cb | completed | 412.01614799999516 | 667553792 | 6684569600 | 98793512 |
| F06c / F06c-e7a6dde2d10b47feae9265d32e8cfcda | crash_injected | unavailable | 552529920 | 6805213184 | 98793512 |
| F06d / F06d-6ea4fb15851341d69772caec447150f2 | completed | 406.8711512000009 | 665837568 | 6700572672 | 99180792 |
| F06d / F06d-b804e35b819c479588a74195732fae82 | crash_injected | unavailable | 556785664 | 6847815680 | 99180792 |
| F07 / F07-9bf17bdae9984c6dbef8553bbf7e9692 | completed | 1186.1957587000215 | 708251648 | 4613513216 | 68495032 |
| F08 / F08-17c91822c2a14eb0a1c0714aa9da165e | completed | 234.74969570001122 | 534294528 | 4844617728 | 98146672 |
| F08 / F08-bc756695100f4b268acdad910aa7489c | desktop-interrupted; old metadata running | unavailable | unavailable | unavailable | unavailable |
| F09c / F09c-83e4cf41c4d943db8b1a64c2dc4d4245 | completed | 1052.2805407000124 | 693858304 | 4404621312 | 135185472 |
| primary / primary-0bf72b2a70dd4e70ae8a2ee7c8207d0d | paused | 344.41808760000276 | 628891648 | 5307822080 | 15779632 |
| primary / primary-3b244fd80aea49c2be1d6c0ee99becb7 | paused | 266.02252870000666 | 1622085632 | 5665968128 | 13764952 |
| primary / primary-a50904b14d9443bfa08c29c1fe159e4c | paused | 327.5829648000072 | 629940224 | 4065087488 | 10613152 |

Largest completed-attempt native peak1622085632 bytes;
minimum finalized100ms available sample4065087488;
minimum across all retained2s attempt telemetry (including interrupted F08)
3577339904; maximum2s system commit
15994949632; maximum2s worker-tree RSS sum1523912704.
maximum sampled WAL359132192; spill peak0. Cache7/8 primary,
at most5/8 measured for normal case completion. Pre-exit crash captures lack final cache
counters; frozen scope requires at most5 estimator keys, not a fabricated measured value.
Process-tree2s series retain RSS/private/system commit; shared-page sums can double-count.
Native/resource peaks describe execution workers through their retained budget/diagnostic
capture; separate post-run comparison-process peaks were not measured as whole-case peaks.
System committed memory and physical availability are not FlowCast process RSS. Samples
can miss transients; native lifetime high-water marks supplement them. Monitoring is
included in end-to-end timings; its incremental cost was not separately isolated.
Requested speed0 is unthrottled simulation, not real-time throughput/latency. Full measured
runner virtual speeds and per-segment durations remain in actual-resources JSON and
the durable segment records in final-database-and-contract-checks JSON (including F07).

Closing logical Phase06 inventory including itself:
**10568326096 bytes**, before the later
completion seal and final gate evidence. Free disk61157924864. The seal
records any later gate-evidence delta, its own exact size and resulting aggregate, below20GiB. No cleanup; recovered0. Retained
roots, all databases/logs/resource series/references/exports, browser evidence reused,
test fixtures, failed launch and desktop-interruption evidence are inventoried. No copied
complete DB/full feature matrix or unnecessary per-origin files. Existing cleanup candidates
and Git objects untouched. See [retention inventory](../plans/phase-06-storage-retention.md).

## 12–13. Segmentation, bounded correction and TD23 disposition

Three primary workers ran287.742695/286.124325/233.030001s, total806.897021s for23 new
origins plus due evaluation/maturation (effective102.62 origins/hour includes that overhead).
Driver344.418088/327.582965/266.022529s, excluding independent verification. Worker peaks
628891648/629940224/1622085632; minima5307822080/4065087488/5665968128. After shutdown,
available minima5998628864/4149784576/7172612096. The finalization allocation is larger
than forecasting alone. Shutdown coincides with improved headroom but does not attribute
all system-wide pressure to FlowCast.

After scientific tests, available3340120064 was too near the guard for comfortable heavy
admission; work was held. Owner prepared measured7163006976 before finalization. Later
F08 telemetry approached3.4GiB; owner again agreed to free memory. No observed unexpected
resource crossing this assignment and no extra guard-recovery retry consumed. The desktop
update subsequently interrupted the F08 process/supervisor, not a recorded resource stop.
F08 recovered its same12-origin publication and exact pre-recovery row prefixes, then
completed drain; no new model output needed for that drain. The old attempt remains
state-running metadata as captured before interruption, with a separate interruption
record. Exact exit time/final100ms extrema are unavailable; do not treat the app's offline
gap as computation or invent healthy observations.

The first C12 worker was deliberately paused at February13 02Z/phase7 for the confirmed
live-inventory execution-cost correction. Fresh directory-entry traversal reduces one
quiescent walk9.055377s to1.117979s with exactly5938089745 bytes counted. Every root,
live recount, link exclusion, margin/cap, WAL/FULL durability and sampler remains intact;
no persistent stale cache or storage/memory redesign.24 targeted tests and all current
full gates pass. Same C12 resumed to its proper final drain, preserving560153 old rows
across10 tables/config. One earlier native launch ended0xC0000008 before attempt startup;
ordinary per-command native execution succeeded, without global sandbox changes. Failure
evidence retained, no application-memory causation inferred.

**TD23: successfully mitigated for this bounded matrix through prepared environmental
headroom and managed fresh workers; residual shared-headroom constraint remains open.**
No demonstrated software memory leak/fix or permanent resolution. TD22 accepted refinement
unchanged; no new optimization. Other deferred debt remains deferred.

## 14. Fresh current-source regression and focused verification

Scientific327 passed103.69s: statements3367/3550=94.84507042%, branches948/1090=86.97247706%,
combined92.99568966%. Combined547 passed177.01s: statements7050/7513=93.83734860%,
branches1990/2318=85.84987058%, combined91.95402299%, above unchanged90% gate.
Operational160 passed46.68s,60 deselected. Existing TD18 TestClient/httpx warning only.
Ruff lint/format290 and actual OpenAPI drift/runtime checks pass. Locks:40 shared versions
agree,12 direct requirements satisfied, frontend manifest/lock agree; exact bytes protected.
Fresh unique ignored test roots used; no dependency installation/accepted tests weakened.

Frontend/shared HTTP contracts unchanged since accepted verification;27 frontend unit,
10 targeted browser, strictTypeScript/runtime/build/format evidence is explicitly reused.
No new screenshots/browser execution or visual redesign. One focused operator review,
then targeted confirmed-cost remediation; no independent M06.10 or unrestricted audit.
Final documentation links/whitespace and evidence checks accompany this report.
Reused accepted100% zoom desktop/narrow evidence in `data/processed/phase06c-verification-v1/`:
`operations-final-R04-1920x1080.png`, `operations-final-R04-390x844.png`,
`operations-final-R02-paused-1920x1080.png`, `operations-final-R02-paused-390x844.png`.
These are historical accepted captures, not images of this assignment's final run state.

## 15–16. Protected artifacts and training ledger

All332 protected identities pass; exact Phase05 closure SHA
`b8c8b578ca8bac18f174f200a0bec5e2265811b20a460eb23f25f4416979d2bd` unchanged.
Accepted CheckpointB71/C233 and continuation14/66 members verified with explicit role-aware
authorized documentation/operational progression. Prior96/45-member manifests retain exact
SHA and immutable evidence; source versions recoverable from sealed commits, old log byte
prefixes exact, original DB prefix exact. No historical manifest overwritten.
All current experiment DB integrity/foreign-key/unique logical key checks pass, original
R02 byte hash matches the verified primary publication. Complete C12 and F08 interrupted
prefixes pass. Experimental ledger remains **55/55**, SHA
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.

## 17. Retained evidence and reproduction

`data/processed/phase06c-completion-v1/`: completion seal, matrix-final-summary,
final-database-and-contract-checks, prior-seals-and-complete332-prefix-final, protected-final,
C12-planned-pause-prefix-verified, primary-monitoring-summary, primary-outcome-and-window-accounting,
actual-resources-and-throughput-final, current regression totals, storage-inventory-final,
initial/owner-memory/update preflights and negative launch/interruption evidence.
Existing `data/processed/phase06c-resource-constrained-v1/` retains primary publication,
all per-case verified JSONs, UUID attempts/resource series and both sequential progress logs.
Raw logs and closing read-only helpers: `data/tmp/phase06c-completion-checks/` and earlier
resource-constrained-checks root. Helpers use exclusive output files: reproduce into fresh
destinations without overwriting original measurements. Actual old process timings are
historical evidence, not regenerable by recomputing a JSON. Exact policy/config/source/model
identities and all toleranced comparisons remain at full precision in the sealed JSONs.

## 18–21. Remaining state, acceptance and next boundary

No experiment worker/server/browser remains from this assignment; host lock is available.
The index retains F09c's Completed run ID; this terminal pointer is replaceable under the
accepted activation contract and does not reserve a running host or block new admission.
R02 is parked Paused355/672 at its immutable approved
bound; F07 initialized nonwinning contender is Stopped with0 origins, retained honestly.
All13 revised case runs are Completed. No pending revised case or affected-operation blocker.
Original monthly and original seven-day matrix remain deferred, with the approved losses
in duration/seasonality/long-outage robustness and empirical statistical-fault evidence.

Revised M06.9 engineering criteria are satisfied. Combined with owner-accepted M06.6–8,
Checkpoint C is ready for owner review. M06.10 is ready to be **authorized**, not started
or independently verified; owner acceptance/authorization remains required. No formal
Phase06 closure, hosted validation or Phase07 implementation is claimed. Stop here.
