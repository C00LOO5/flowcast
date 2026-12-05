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
