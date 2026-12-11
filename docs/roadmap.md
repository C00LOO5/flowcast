# FlowCast roadmap

## Phase 08 final completion and portfolio release - 2026-12-11

Phase 08 (`M08.1`–`M08.5`) is **complete**, and **FlowCast development is
formally finished**. Delivered under strict scope freeze with zero new fits,
models, datasets, dependencies, or Phase 09 backlog:
- Public-facing [README](../README.md) with architecture overview, verified
  metrics, live 5-view screenshots, quick-start, and explicit limitations.
- First-principles [Architecture and Methodology Guide](architecture-and-methodology-guide.md)
  with 9-component walkthrough, intuitive decision-optimizer summary, and code
  reading order.
- Practical [Reproduction Guide](reproduction-guide.md) paired with portable
  tracked copies [verify_decision_metrics.py](../scripts/verify_decision_metrics.py),
  [consolidate_decision_metrics.py](../scripts/consolidate_decision_metrics.py),
  and [check_documentation.py](../scripts/check_documentation.py) preserving all
  original sealed copies.
- Self-contained [Consolidated Final Research Report](research/053-flowcast-consolidated-final-report.md)
  across `2025-01`–`2026-03` (`59.8M` records, `35,380` decision evaluations)
  and 3 retained/derived figures.
- Portfolio package [Portfolio and Interview Guide](portfolio-and-interview-guide.md)
  plus 5 live retained-artifact screenshots under `docs/assets/screenshots/`.

## Phase 07 formal acceptance and closure - 2026-12-10

Phase 07 (`M07.1`–`M07.10`) is **complete and formally accepted**. The owner
accepted Checkpoint D Recommendation B, targeted remediation (`H1`, `L1`, `L2`)
at `4f3ddcd` and hosted-runner test isolation at `055b88f`–`eb78d1e`, regular
integration into `main` via PR #9 (`0d38f33`), hosted Windows and Ubuntu CI on
PR #9 (`48639140574`) and merged `main` (`48641070315`), and conservative storage
cleanup (`99` disposable roots, `101,508,391` logical bytes removed with all
`data/processed/` byte-identical and protected identities re-verified). Final
administrative seal identities follow closure-record PR CI and main sync under
`data/processed/phase07d-closure-v1/completion-manifest.json`. See
[formal acceptance052](research/052-phase07-formal-acceptance.md),
[remediation051](research/051-phase07-checkpoint-d-remediation.md), and
[report050](research/050-phase07-checkpoint-c-completion.md). No Phase 08 work.

## Phase 07 Checkpoint D remediation and M07.10 acceptance - 2026-12-10

The owner accepted Checkpoint D independent review Recommendation B (accept after
narrowly scoped remediation) and approved H1, L1, and L2 fixes, formal M07.10
acceptance, hosted CI and `main` integration, conservative storage cleanup, and
final closure evidence under scope freeze. H1 (`phase07-final-v4/` publication
paths in `decision_service.py`), L1 (`2026-03-15T04:00:00Z` timestamp in
[report050](research/050-phase07-checkpoint-c-completion.md)), and L2
immediate status/usage documentation corrections are implemented and locally
verified (12 experiments accessible via API and rendered on `/decisions`). See
[remediation report051](research/051-phase07-checkpoint-d-remediation.md) and
[report050](research/050-phase07-checkpoint-c-completion.md); hosted CI,
`main` merge, cleanup, and closure manifest execution follow. No Phase 08 work.

## Phase 07 Checkpoint C completion - 2026-12-10

M07.7–M07.9 and Checkpoint C are complete: all 10 frozen decision groups
(`D00`–`D07`, `S01`, `H01`) and all 351 partitions (`35,380` physical
policy-epoch decisions) are published and independently reconstructed within
the owner-authorized `18,000s` cumulative runtime ceiling (`13,941.07s`
charged) and unchanged `812/819/1,631` MILP ceilings (`0/0` remaining, `96`
historical LPs). All `620` fixed reference cases are accounted for (`451`
corrected-protocol verified, `156` historical qualified, `12` numerical-artifact
inconclusive, `1` witnessed numerical infeasibility, `0` counterexamples).
[Report050](research/050-phase07-checkpoint-c-completion.md) consolidates full
Q1, sensitivity (`D01`–`D07`), `q10`/`q50`/`q90`, hindsight/regret, and borough
results. Sealed under `data/processed/phase07c-completion-v1/completion-manifest.json`.
Ready for separate owner-authorized M07.10 independent verification (Checkpoint D);
no Phase 08, training, cleanup, push, or merge.

## Phase 07 Checkpoint B completion review - 2026-12-07

Owner accepts the historical24-call LP overrun once; original budget72/actual96 remain
recorded. M07.2-M07.6 technical implementation and bounded evidence are complete for owner
acceptance, with17 fresh mocked recovery controls and no additional real solver call.
[Review040](research/040-phase07-checkpoint-b-completion-review.md) consolidates results,
limitations and the inactive620/620 prospective reference proposal. Original189-member
seal preserved. Checkpoint C and final freeze remain unauthorized; no final Q1 run.

## Phase 07 Checkpoint B - bounded core implementation

2026-12-06: Owner accepts A and authorizes M07.2-M07.6 only. Exact decision engine,
baseline/quantile policies, causal retained adapters, independent verification, evaluation
and immutable publications are implemented; [report039](research/039-phase07-checkpoint-b-verification.md)
records actual pilots/gates and the LP-call scope exception requiring owner review.
Owner amends secondary MILPs to5s only, primary remains2s. No final Q1/503h research,
API/dashboard, independent review, push/merge or cleanup. Ledger55/55; accepted scientific/
operational state and safeguards preserved. Checkpoint C requires explicit owner approval.

## Phase 07 Checkpoint A - mathematical specification

2026-12-06: Owner accepts onboarding with refinements and authorizes M07.1 documentation,
development/phase-07 and local documentation commits only. Phase06 is administratively
closed by its verified261-member completion seal at main1fcde7b. The
[Phase07 plan](plans/phase-07.md), [optimization specification](decision-optimization-specification.md),
[evaluation specification](decision-evaluation-specification.md) and
[prospective protocol038](research/038-phase07-prospective-decision-protocol.md) define
independent hourly synthetic integer capacity, exact marginal optimization proof,
complete-epoch comparisons and bounded later pilots. P04/P06 are mathematical aliases;
the reduced reference-solver matrix awaits owner approval before final execution freeze.
Only A is authorized; B=core/pilots, C=application/admitted research, D=independent review
each require owner approval. No runtime, solver experiment, new training, R02 resume,
cleanup, push or merge. Ledger55/55; TD23 and all existing guards remain unchanged.
The single live remote retry failed DNS; local main/origin identities match expected.
Later historical Phase06/Phase07 authorization statements below retain their dated scope.

## Phase 06 acceptance and closure record — 2026-12-06

The owner accepts independent verdict **A — Accept**, all six resolved findings and
M06.1–M06.10 technical evidence. Primary [PR7](https://github.com/C00LOO5/flowcast/pull/7)
merged regularly at `b2ba1c484ab2eaa0f9111a5623efcb14cf14ba09`. Exact PR run47645254213
and merged-main run47645934624 passed both platforms and the required frontend, OpenAPI,
lock and Linux browser gates. The 90% combined coverage gate is unchanged.

Controlled retention verification removed only 83 approved cache/empty paths,1,171,132
logical bytes; 106 other roots, all Git internals and all accepted evidence stay.
Protected332, B71, C318 with historical-source provenance, review133, remediation154,
focused44, all13 case databases and R02 prefixes131/308/332 verify. Ledger remains55/55.
Original R02 stays parked355/355 bounded and355/672 original,840285 predictions/1420 hashes
at C16 phase3; E9 final, E10–E15 provisional. Original317 origins/full-prefix drain and
original seven-day requirements remain deferred. No accepted experiment was resumed.
TD22 is mitigated for this workload; TD23's underlying memory pressure remains unresolved.
Separate-WAL power-loss and historical neutral-observation audit limitations remain.

Final administrative closure is attested by the write-once
`data/processed/phase06-closure-v1/completion-manifest.json` **only after** the small
closure-record PR and its final-main CI pass. Exact closing PR/head/merge/run identities
belong to that seal; this source record does not substitute for those checks. No Phase07
work is authorized; await the owner's next decision after closure.

[Independent acceptance036](research/036-phase06-independent-remediation-verification.md); [formal acceptance037](research/037-phase06-formal-acceptance.md).

Earlier dated checkpoints below retain their historical scope.

## Current gate: M06.10 targeted remediation — 2026-12-06

Revised M06.9 execution is complete under protocol030. Original R02 remains parked at
355/672 (355/355 bounded),840285 predictions/1420 hashes/C16 phase3; E9 is finalized,
E10–E15 provisional. All13 revised cases completed; original317 origins/full-prefix drain
and original seven-day requirements stay deferred. The independent verdict C rejects
pending mandatory H1/M1–M4 corrections; owner-authorized targeted remediation and fresh
gates pass before focused independent verification. Phase06 is not formally
accepted. TD22's accepted lossless refinement/envelope remains; TD23 is residual shared
headroom debt, mitigated for the executed scope, not permanently resolved. See
[review034](research/034-phase06-independent-review.md),
[remediation035](research/035-phase06-targeted-remediation.md) and
[Phase06 plan](plans/phase-06.md). Earlier dated summaries below are historical.

## Overnight Checkpoint C implementation and conditional experiments — 2026-12-04

Owner accepted B. TD22 lossless storage refinement, frozen monitoring/references, durable
alerts/health and additive Operations API/view are locally implemented. R04 original/DST
compatibility and synthetic monitor/control/budget scenarios completed; first monthly
initialization was resource-guarded before forecasting. Reports027–029 retain measurements,
negative results and exact experiment status. Conditional7GiB/20GiB storage retains2x
safety and unchanged RAM/concurrency. No M06.9/Checkpoint C completion or M06.10 review
claim; no fits, accepted publication changes, new dependencies, cleanup or external actions.
Earlier authority/status entries below retain their historical scope.

## Checkpoint B local completion — 2026-12-04

M06.1 is owner-accepted. Authorized M06.2–M06.5 are locally implemented and verified,
with four local milestone commits and the exact 48-hour R01 replay. See
[verification026](research/026-phase06-operational-foundation-verification.md) and
[storage inventory](plans/phase-06-storage-retention.md). Await owner acceptance before
M06.6. Larger experiments require resolution of the measured storage projection risk.
Earlier A-only/pending statements below are historical; scientific contracts are unchanged.

## Phase 06 Checkpoint A authority — 2026-12-04

Phases 00–05 are formally closed; Phase05 immutable completion evidence verifies the
accepted main c308c9ae96b6d624566b572e012d2fb8aaa4bc21. The owner accepted the Phase06
onboarding architecture with methodological refinements and authorized M06.1 documentation,
development/phase-06 and a local commit. The [Phase06 plan](plans/phase-06.md),
[simulation contract](operational-simulation-specification.md),
[monitoring protocol](operational-monitoring-specification.md) and ADRs024–028 specify it.
M06.1 documentation is complete for owner acceptance; no runtime has been implemented.
Only A is authorized. B=M06.2–5, C=M06.6–9, D=M06.10 each require the stated owner gate.
All 2025/Q1 replay is exposed historical operation; 55/55 training ledger and accepted
publications remain unchanged. No installation, cleanup, push/merge or Phase07 work.
Earlier Phase05/Phase06 authority entries below are historical and superseded only for
the explicitly authorized Checkpoint A documentation/local Git actions.

## Current formal acceptance status — 2026-12-03

The owner formally accepts Phase05/M05.1–M05.10; M05.10 is complete.
[Formal acceptance025](research/025-phase05-formal-acceptance.md) records the decision, exact evidence, known limitations
and boundaries. Administrative closure checks are complete after regular PR5 merge, exact-head/main CI
and approved-only cleanup verification; the small closure-record PR and its final-main CI
complete the tracked administrative record.
The development branch/history, scientific identities and55/55 ledger are preserved.
No additional audit, dependency/scientific change or Phase06 work is authorized.
Earlier milestone authority/status entries below are historical records superseded by
this owner decision; they do not restrict the explicitly authorized merge/closure work.


FlowCast develops a reproducible urban mobility forecasting system around recorded Yellow Taxi pickups per zone-hour. These counts describe fulfilled trips. In later phases, any simulated demand or allocation assumptions need to be documented separately.

| Phase | Scope | Status |
|---|---|---|
| 00 | Project initialization and engineering foundation | Complete |
| 01 | Data acquisition and exploratory data analysis | Complete |
| 02 | Data engineering and reproducible preprocessing | Complete. M02.1â€“M02.10 accepted on 2026-12-01 following targeted verification and successful Windows/Ubuntu CI. |
| 03 | Statistical forecasting baselines and evaluation methodology | Complete. M03.1-M03.10 accepted on 2026-12-02 following independent review and successful current Windows/Ubuntu CI at 088d2c9. |
| 04 | ML forecasting, uncertainty estimation, and experimental comparison | Complete and formally accepted2026-12-03, including M04.10; independent review and Windows/Ubuntu CI passed. TD-16 reporting supplemented, implementation deferred. PR3 regularly merged; merged-main CI passed; all77 approved cleanup roots removed with protected evidence verified. |
| 05 | Prediction API, visualization, and analytical dashboard | M05.1–M05.10 formally accepted; product merge/main CI and retention verified. Final closure documentation follows the hosted PR/main gates. |
| 06 | Streaming simulation, monitoring, drift detection, and MLOps | Owner accepts all technical milestones and independent verdict A; H1/M1-M4/L1 resolved. PR7 regular integration and merged-main CI passed; controlled retention/protected verification complete. Final administrative attestation follows closure-record PR/main CI in the write-once seal. Original R02 stays parked355/672 (bounded355/355), E9 final/E10-E15 provisional; all13 revised cases passed, original long-duration requirements deferred. TD22 workload-mitigated; TD23 underlying environmental cause unresolved. See [independent acceptance036](research/036-phase06-independent-remediation-verification.md), [formal acceptance037](research/037-phase06-formal-acceptance.md), [plan](plans/phase-06.md). |
| 07 | Simulated resource allocation and optimization | Complete and formally accepted (2026-12-10). `M07.1`–`M07.10` accepted (`351/351` partitions, `35,380` physical decisions, `620` fixed reference cases, `55/55` unchanged training ledger); Checkpoint D Verdict B (`H1`, `L1`, `L2`) verified; PR #9 merged at `0d38f33` with hosted PR/main CI passing; conservative cleanup (`101,508,391` bytes removed) verified with protected identities intact. See [plan](plans/phase-07.md), [report050](research/050-phase07-checkpoint-c-completion.md), [remediation051](research/051-phase07-checkpoint-d-remediation.md), [formal acceptance052](research/052-phase07-formal-acceptance.md), and [TD25](technical-debt.md). |
| 08 | Consolidated research evaluation, technical report, reproducibility, and portfolio presentation | Complete and formally accepted (2026-12-11). `M08.1`–`M08.5` finished: public [README](../README.md), [architecture guide](architecture-and-methodology-guide.md), [reproduction guide](reproduction-guide.md) with portable tracked scripts, [consolidated report053](research/053-flowcast-consolidated-final-report.md), [portfolio guide](portfolio-and-interview-guide.md), and 5 real dashboard screenshots. FlowCast development is complete; no Phase 09. See [plan](plans/phase-08.md). |

Phase 03 follows the [execution plan](plans/phase-03.md), [forecasting specification](forecasting-specification.md) and ADRs 013-015. The owner authorized M03.2-M03.10 local implementation. See the [benchmark report](research/010-phase03-final-benchmark.md) for measured results and the [formal acceptance record](research/013-phase03-formal-acceptance.md) for CI and cleanup evidence.

Phase 04 follows the [plan](plans/phase-04.md), [ML specification](ml-forecasting-specification.md) and ADRs 016-019. Stages A/B are accepted. Stage C completed frozen exposed 2025 historical comparison, approved Q1-2026 acquisition/preprocessing, fifteen full-2025 refits and separate generalization, followed by local verification. All 55 experimental calls completed. ML03 Poisson remains validation-selected primary; B05 remains preselected comparator. See [final benchmark016](research/016-phase04-final-benchmark.md), [local verification017](research/017-phase04-local-verification.md) and [retention](plans/phase-04-storage-retention.md). The owner accepted [independent review018](research/018-phase04-independent-review.md), with no blocking findings. The [Low reporting omission is supplemented](research/019-phase04-validation-uncertainty-supplement.md); TD-16 correction is deferred. The owner formally accepted all Phase04 milestones following successful run46993581521 at6d64a25. See [acceptance020](research/020-phase04-formal-acceptance.md). PR3 was regularly merged at50e0872; merged-main CI passed. All77 authorized roots were removed (273,830,595 logical bytes), protected evidence unchanged. That Phase04 closure preceded Phase05; it is a historical record.

See the [Phase 02 execution plan](plans/phase-02.md), [development log](development-log.md), and [technical debt register](technical-debt.md).

## Phase 05 historical Checkpoint C authority

The owner accepted Checkpoint B locally and authorized sequential frontend Checkpoint C.
M05.1 produced the [application specification](application-specification.md),
[API specification](api-specification.md), [Phase 05 plan](plans/phase-05.md) and ADRs020–023.
This status supersedes earlier closure descriptions. M05.2–M05.5 deliver the local backend;
see [verification021](research/021-phase05-backend-verification.md) and the
[operator guide](../apps/backend/README.md). M05.6–M05.9 now deliver the integrated local
application; [verification022](research/022-phase05-frontend-integration-verification.md)
records actual browser/resource evidence. M05.10 final verification has a later owner gate.
No hosted CI or independent Phase05 review has been initiated during B/C.
Preserve accepted Phase04 artifacts and55/55 fits; containers remain deferred,
streaming/MLOps stays Phase06 and decision optimization stays Phase07.


## Phase05 historical remediation gate update

Owner accepted the independent verdict with targeted remediation: M1/L1–L4 are locally
corrected and verified. See [independent review023](research/023-phase05-independent-review.md)
and [remediation024](research/024-phase05-targeted-remediation.md).
387 combined tests/92.82% coverage (unchanged90% gate),327 scientific tests,24 frontend tests
and eight browser tests pass. No new fits; ledger55/55, protected182 files unchanged.
Hosted CI on development/phase-05 PR to main and formal owner acceptance remain required.
No merge, closure, cleanup or Phase06 is authorized. TD14/16/20/21 remain deferred;
TD13/15/17 identity checks are preserved. No unrelated debt remediation.


Phase05 is formally accepted and administratively verified closed: PR5 two-parent merge
07e2def, hosted main run47182839435,42 removed/20 retained roots,56,429,500 logical bytes
removed, protected identities/links unchanged and43 capabilities ready. M05.10 is complete;
55/55 ledger and all deferred debt remain unchanged. See [final acceptance record](research/025-phase05-formal-acceptance.md)
and its immutable local completion manifest for final documentation PR/main CI identities.
That closure-time statement is historical; current Phase06 status is recorded in the roadmap table above.


Checkpoint C update (2026-12-07): bounded decision API and fifth simulation dashboard
implemented/verified. Fixed final research freeze activated, then stopped on a5s secondary
reference timeout after216 D00 hours. C is incomplete; final comparative research and
Checkpoint D are not complete/authorized. No Phase08. See [report043](research/043-phase07-checkpoint-c-results.md).


Targeted C continuation (2026-12-08): owner accepts M07.7/M07.8; P06 secondary recovery
passed, but frozen M07.9 stopped at912 D00 hours on new P08 secondary infeasibility.
C remains incomplete; no Checkpoint D/M07.10 or Phase08. Partial/negative results and all
original evidence retained. See [report044](research/044-phase07-checkpoint-c-continuation.md).


P08 pre-retry inspection (2026-12-08) confirms TD25, an unattainable strict primary-cost
lock in numerical reference construction. The conditional retry was withheld as directed;
M07.9/C remains incomplete. Accepted M07.7/M07.8 and all completed partial research remain
unchanged. No M07.10/Phase08. See [report045](research/045-phase07-p08-objective-lock-inspection.md).


Development-agent handoff (2026-12-09): the owner onboards a new primary implementation
agent and authorizes documentation corrections and readiness verification only. The
original E:/github_projects/flowcast workspace on development/phase-07 is the
authoritative implementation workspace; the previous workflow's uncommitted P08
inspection record is preserved in its own commit. Agent instructions, README status
records and the Phase07 roadmap row are corrected to the verified current state, and
protected identities re-verify. M07.9 remains incomplete under TD25 with the authorized
P08 recovery withheld; no research, solver call, training, M07.10 or Phase08.


TD25 correction proposal (2026-12-09): owner suspends the P08 retry and authorizes a
bounded investigation and correction proposal only. The unattainable primary-objective
equality mechanism is confirmed and freshly reconstructed (443/2^52 below the certified
floor); evidence impact is classified without reopening accepted milestones; a
one-sided-lock protocol with exact certificate and post-verification is recommended
pending owner approval, with a bounded validation matrix (8 primary+16 secondary
proposed, ceilings806/816/1622) and a prepared-but-inactive amendment. No native call,
implementation or research continuation occurred; the suspended P08 invocation remains
unspent; M07.9 stays incomplete; no M07.10/Phase08. See
[report046](research/046-phase07-td25-reference-protocol-correction.md).


Overnight corrected-protocol execution (2026-12-10): the approved one-sided
primary-preservation protocol is implemented with certificate, explicit
classifications and corrected controllers; the blocked P08 case is recovered and
verified with its cached primary reused, and five further representative historical
cases verify end-to-end. The approved validation matrix stops incomplete under its
section18 rule at certificate-inconclusive case54ffb976, whose historical status0 is
demonstrated to be a tolerance artifact; the frozen research is correctly not admitted
and its boundary preserved. Actual native consumption344/346/690 MILPs,96 LPs; TD25
remains open pending the artifact-inconclusive disposition and matrix completion
decisions. See
[report047](research/047-phase07-corrected-protocol-validation-disposition.md).


Revised-disposition continuation (2026-12-10): the owner amends the validation
gate prospectively; the remaining matrix completes with14 verified and2
honest artifact-inconclusive dispositions, zero counterexamples, and the
recovered P08 case and second inconclusive case verified natively. The frozen
research republish passes measured admission but stops correctly on TD23
environmental memory pressure under a concurrent game session; four
execution-control defect classes are remediated with full disclosure and the
boundary is durable and resumable. Cumulative actual352/359/711 MILPs with96
LPs against ceilings806/816/1622. M07.9 remains incomplete; no M07.10 or
Phase08. See
[report048](research/048-phase07-revised-dispositions-execution.md).


Final resumption (2026-12-10): owner authorizes completion under revised
ceilings812/819/1631 after an exact-fit reconciliation. Eight supervised
segments publish and verify the complete D00 primary Q1 evaluation plus D01,
D02 and3 D03 partitions (314/318 native MILPs, zero breaches); the launcher
then stops at the accepted projection of14,567.33s against14,400, an exact
167.33s shortfall dominated by the independent metric-reconstruction
allowance. The completed quarter is independently reconstructed: ML03 exceeds
B05(+61,842 served, +56,841.7 J), proportional exceeds exact realized utility
under both sources, q50 exceeds q90;305 cases verified,12 artifact-inconclusive,
1 witnessed infeasibility,156 historical qualified. M07.9 remains incomplete
(D03-D07, S01, H01 durably resumable); no M07.10/Phase08. See
[report049](research/049-phase07-final-resumption-complete-quarter.md).
