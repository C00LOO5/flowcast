# Revised M06.9 operational protocol results

Engineering record, 2026-12-05. **In progress: revised primary evaluation complete;
M06.9 and Checkpoint C still incomplete.** No M06.10 review. All historical results
are exposed operational evaluation, not independent forecasting validation or live ingestion.

## Starting state and authority

Owner-authorized continuation from clean `development/phase-06`,
`08bc3fecb8986c802dc9b367df1c6c494bd21f58`. Main/local origin remain
`c308c9ae96b6d624566b572e012d2fb8aaa4bc21`. The existing
[protocol030](030-phase06-resource-constrained-experiment-protocol.md) remains unchanged.
No new amendment, storage redesign, threshold/reference/estimator change or resource
limit increase. [Report032](032-phase06-memory-retry-results.md) remains historical.

## Verified revised primary

Same physical R02 `4462215a1cc94d7f810a00546142bb5c` reached355 origins,1420 jobs and
840285 immutable prediction records, paused at February16 00Z/phase3 with
bounded_scope_complete. The original672-origin birth configuration remains unchanged;
317 original origins beyond the approved bound are deferred. No replacement or restart.

Three fresh managed workers added10,9,4 origins. All exited cleanly; no resource guard
triggered and no unexpected-guard extra recovery was consumed. E9 finalized only after
inclusive C16 delivery/matching. Seven selected daily windows verify; E10-15 remain
provisional/right-censored as declared. No new E16 persistence opportunity or whole-prefix
final score. Publication verifies1420 hashes and representative original information sets;
the complete332-origin starting prediction/job/snapshot/config/policy/scope prefix is exact.

Primary336:795312 records,793208 matched/2104 pending outcomes. Auxiliary19:44973 records,
31297 matched/13676 pending. No matched record violates outcome availability/deadline.
Original and derived completion are separate. Publication and full-precision values:
`data/processed/phase06c-resource-constrained-v1/R02-P14-windowed-publication.json`.
Supplemental accounting and segment proofs: `data/processed/phase06c-completion-v1/`.

## Resource and verification progress

Initial available minimum5659029504 bytes; native worker peaks628891648/629940224/
1622085632. Available minima5307822080/4065087488/5665968128. Spill0/cache7of8 and
terminal WAL0 throughout. Settled primary database1819197440 bytes. Full-window
finalization still requires a larger transient allocation than forecasting alone.

After the second worker, headroom declined to3340120064 following scientific verification.
Heavy work was held. Owner prepared a measured7163006976-byte window; final worker and
finalization then completed. Post-final-worker minimum7172612096. Segmentation plus
environmental preparation mitigated this execution; no permanent TD23/software fix claim.
Memory/concurrency,7.75GiB R02/20GiB aggregate storage and twofold margins remain unchanged.

Fresh scientific327 passed130.11s,93.08189655% combined statement+branch coverage;
94.90140845% statements and87.15596330% branches. Unchanged90% gate. Fresh combined537 passed179.03s (92.01548019% combined,93.88407728% statements,
85.95505618% branches); operational150 passed46.61s. The unchanged90% gate passes. Ruff288/OpenAPI and40 shared lock
versions/12 direct requirements pass. Accepted unchanged frontend27 unit/10 targeted
browser/TypeScript/build evidence is reused; frontend/shared HTTP wire sources are unchanged.

## Remaining acceptance

All13 separate real cases C12,F01,F02,F03,F04,F05,F06a,F06b,F06c,F06d,F07,F08,F09c
remain unstarted at this checkpoint. The matching C12 control must pass before dependent
fault comparisons. Accepted R01/R04 and synthetic evidence are reused within030's scope.
Current-source remaining regression, exact scenario verification, final protected identity
checks, retention and reporting are required before M06.9 completion. No independent review
or formal phase closure has begun. Training ledger remains55of55; all332 protected starting
identities and the prior45-member seal verified before recovery.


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


## Bounded execution-cost correction

The first C12 attempt measured706.386883s of initialization and868.077386s runner
execution before a deliberate normal pause at February13 02Z/phase7. All12 origins/
24 jobs/15780 predictions remain;14728 matched/1052 outside-period outcomes, pending0.
The required February17 17Z finalization was not skipped. No resource breach occurred.
The old supervisor stopped on the partial control before any fault. This was planned
engineering verification, not an unexpected resource failure or failed scientific run.

A quiescent comparison found repeated inventory path-stat calls cost9.055377s; a fresh
walk using cached directory-entry metadata cost1.117979s, with identical5938089745 bytes
across all retained budget roots. The correction retains every required live walk,
root, link exclusion, cap, margin and sampler. No storage redesign, persistent size
cache, concurrency increase or memory optimization. A same-C12 recovery option rejects
completed/resource-paused/mismatched controls and respects the already parked R02.
24 focused tests passed9.98s. All560153 existing control rows across10 tables are
sealed before correction; original payloads and append-only revisions will be verified
after recovery. Full regression gates are rerun before further real execution.


Post-correction full gates pass: scientific327/103.69s/92.99568966% combined coverage;
combined547/177.01s/91.95402299% (93.83734860% statements,85.84987058% branches);
operational160/46.68s, existing TD18 warning only. Ruff290/actual OpenAPI pass. No
coverage threshold or methodology change. C12 recovery and later cases remain pending
until actual verification, using the same physical control and frozen protocol.


## Verified separate-case progress

| Case | Run | Verified result |
|---|---|---|
| C12 |4480e1eaa8924dde8c98d2f719ee3bd5|Complete12 origins/24 jobs/15780 rows, exact primary overlap max0, required final drain|
| F01 |94752d86dcc349c0999ea2c8d6d03913|Complete;325 duplicates, accepted count unchanged;15780 predictions/outcomes/point-U01 metrics exact vs C12|

F01 full corrected-case wall596.781s including verification; DB362233856. F02 is
running, other ten faults unstarted at this checkpoint. No acceptance/completion claim
for these pending cases. C12 control has zero alerts but statistical monitoring remains
explicit warm-up; this does not establish a calibrated false-positive rate.


## Four owned crash boundaries verified - 2026-12-05

F06a/b/c/d each exited73 at its exact first-boundary injection, then recovered the same
physical run once. Every completed run has12 snapshots,24 completed jobs,15780 unique
prediction records,24 verified publication hashes and14728 on-time/1052 outside-period
outcomes. All normalized scientific values, outcome associations and pooled/macro
point/U01 metrics equal C12 with maximum difference0. No visible duplicate publication.
F06c retains one interrupted real computing attempt plus24 completed attempts; the lost
calculation was recomputed from its original snapshot, not fabricated. F06d preserves
the publication committed before exit. Parent case wall seconds including verification:
563.860/600.015/578.797/574.640. F06b pre-exit WAL359132192 plus DB326230016 remains
within its accepted envelope. These are deliberate contract failures, not unexpected
resource breaches. No extra memory-guard recovery consumed. All resource series and
same-ID proofs retained in the existing v1 root; nine-case summary in completion-v1.
F08 running, F05/F07/F09c unstarted. Final closing integrity checks still pending;
M06.9/Checkpoint C incomplete, no M06.10. No dependency/scientific methodology changes.
