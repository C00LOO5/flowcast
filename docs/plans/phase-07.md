# Phase 07: Simulated resource allocation and decision optimization

## Checkpoint B completion review - 2026-12-07

The owner accepts a one-time retrospective exception for24 repeated LPs:72 originally
authorized,96 actually executed. Cache/admission corrections pass17 targeted mocked
controls; no additional real solver calls or full regression rerun. M07.2-M07.6 technical
criteria are complete for owner acceptance. [Report040](../research/040-phase07-checkpoint-b-completion-review.md)
supersedes the current disposition, preserving039 and its189-member historical seal.
There is no Checkpoint C authority. Future fixed620 primary/at most620 secondary calls
need approval (798/1596 cumulative versus original780/1560); new LP allowance0. Projected
runtime/base retained/twofold aggregate reserve fit conditionally; separate1GiB retained
ceiling and all other guards remain binding. Final execution freeze stays inactive.

## Checkpoint B authority and local implementation - 2026-12-06

Owner accepts M07.1 and authorizes M07.2-M07.6, bounded synthetic/development verification
and local commits only. P04/P06 aliasing and the reduced matrix are approved in principle;
no final Q1 comparison,503h sensitivity matrix, API/dashboard or independent review is
authorized. The owner later permits5s secondary MILPs only; primary remains2s and all
other guards remain unchanged. See [implementation report039](../research/039-phase07-checkpoint-b-verification.md).

Implemented immutable contracts/causal retained readers, exact scenarios/Hamilton baselines,
lazy exact optimization, independent enumeration/MILP/LP, quantile policies, alias-aware
complete-epoch evaluation, separate hindsight and lossless Parquet/JSON partition restart.
Application work is a catalog-only adapter, not an API/runner integration. Scientific
forecasting sources, accepted artifacts and dependency locks remain unchanged.

M07.2/M07.3/M07.5 core contracts and policies are implemented and synthetically verified.
M07.4/M07.6 implementation and bounded evidence are recorded in039. Checkpoint acceptance
must separately acknowledge the recovery bug that repeated24 LP calls (96 actual against
the72-call limit); no calls are erased/reclassified. A durable per-case LP cache and pre-call
budget guard prevent recurrence. Final milestone/gate counts and remaining owner decisions
belong to039 and its completion evidence, not the historical A-only text below.

**Date:** 2026-12-06. **Authority:** Owner accepts the onboarding proposal with refinements
and authorizes **Checkpoint A/M07.1 only**, development/phase-07 and descriptive local
documentation commits. No runtime, solver experiment, pilot, later checkpoint, push or merge.
Phases00-06 remain accepted and administratively closed; historical reports are preserved.

## 1. Starting evidence and objective

Started clean on main at1fcde7b3f70ad9dff40db1b39d60e884efcc00e8; local origin/main matches.
The one owner-requested live remote retry failed DNS resolution (git ls-remote origin
refs/heads/main). Local documentation is explicitly permitted; remote identity must be
verified before any later authorized push/merge. No existing Phase07 branch was overwritten.

Closure manifest data/processed/phase06-closure-v1/completion-manifest.json has SHA-256
452b1a80558bed6150fadad44acbed208274da2dd0f7049b8dbeee09eb860a56; all261 members verified.
Ledger remains55/55 at293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d.
Pre-edit snapshot covers651 identities/9,978,415,366 bytes, including332 protected entries,
closure members, all regular files under accepted Phase06 operations and taxi-zone geography.
Hashing that snapshot took26.674s; this is integrity I/O, not an optimization benchmark.
Local verification evidence lives in ignored data/processed/phase07a-specification-v1/.

Investigate how forecast source, allocation algorithm and marginal-quantile planning affect
service-proxy coverage and net simulated utility under fixed synthetic constraints. Capacity
is renewed hourly, one unit serves at most one recorded-pickup proxy, and no physical fleet
or causal improvement is claimed. Preserve accepted target/masks/model/provenance semantics.

## 2. Normative specification and mathematical outcome

The [optimization specification](../decision-optimization-specification.md) defines integer
capacity x, served proxy s and deviation auxiliary a; exact synthetic scenario arithmetic;
the objective sum(s)-lambda*sum(a)/2; conservation and adjustment bounds; and recomputed A(x).
The ordered marginal recipient/donor algorithm is proven globally optimal for this specific
concave separable problem, with minimum adjustment and deterministic zone-ID tie streams.
Proof and arithmetic examples are specification work, not executed solver evidence.

The [evaluation specification](../decision-evaluation-specification.md) defines causal
contracts, outcome separation, aliases, complete-epoch support, exact metrics and immutable
publications. The [prospective protocol](../research/038-phase07-prospective-decision-protocol.md)
fixes periods, scenarios and proposed reduced verification matrix. The
[retention plan](phase-07-storage-retention.md) owns storage limits/inventory/evidence.
ADRs [032](../decisions/032-decision-semantics-and-scope.md),
[033](../decisions/033-decision-methodology-and-evaluation.md) and
[034](../decisions/034-decision-execution-and-application-integration.md) record decisions.

## 3. Architecture and reusable boundaries

Planned src/flowcast/decision/{contracts,settings,policies,optimization,simulation,evaluation,
artifacts}.py contains domain logic, no FastAPI coupling. Application adapters remain in
flowcast_app. Reuse accepted retained artifact readers, Registry.fitted/get, Observations,
and ml_inference inference_features/predict/predict_quantiles for explicitly submitted
inference; no feature duplication, refitting or accepted source-identity edits.

Forecast adapters strip outcome columns from retained evaluation rows. Policy execution
receives only valid forecast/scenario/reference metadata. Outcomes join after immutable
allocation and logical target completion. H01 is separately noncausal. No new mutable
database; Parquet/JSON, manifest-last publication and bounded partition restart suffice.

Accepted taxi-zones-v1 has263 features including Newark,240 Polygon/23 MultiPolygon,
source EPSG2263 and derived CRS84 geometry. Use it for offline display only. No graph,
adjacency, invented road link, real travel time or relocation inference is required.

Application integrates a bounded explicit single-epoch service and read-only result/
provenance retrieval, sharing existing workspace ownership/heavy admission. No Phase06
runner/DB integration. Planned fifth view is Decision Allocation — Simulation; preserve
the four accepted views, map/chart/font assets and accessible/offline behavior. Exact planned
contracts are in the [API](../api-specification.md) and [application](../application-specification.md)
specifications. Checkpoint C implements those interfaces; see report041.

## 4. Ten milestones and acceptance

Every implementation milestone later requires meaningful synthetic network-free tests,
applicable real DuckDB execution, full scientific/backend suite and Ruff lint/format under
existing Windows/Ubuntu conventions and unchanged90% combined coverage gate. Frontend/API
milestones retain OpenAPI export, strict typing, unit/build/format and Linux browser checks.
Use .venv executables and unique ignored data/tmp/ pytest basetemps. M07.1 is prose-only:
documentation/equation/link/whitespace checks replace unnecessary expensive regression.

| Milestone | Scope and dependencies | Deliverables and acceptance | Required verification/resources | Exclusions |
|---|---|---|---|---|
| M07.1 | Owner-approved formulation and architecture | Precise equations/scenarios, exactness proof, canonical/numerical contracts, protocol/pilots, architecture, three ADRs and remaining owner decisions | Documentation links/consistency/whitespace, protected identities; no solver | Runtime/pilot execution |
| M07.2 | Simulation contracts and causal adapters; depends M07.1 approval | Immutable all-zone forecast/scenario/decision contracts, saved statistics, separate outcomes, identity validation | Future/outcome-mask mutation, wrong versions/horizons, missing/zero/DST and actual bounded reads; resource preflight | Vehicle dynamics, fitting |
| M07.3 | Baseline policies; depends M07.2 | P01-P03 and stable registry/alias semantics; shared constraints/costs | Exact Hamilton, constrained transfers, ties, zero volume/capacity and conservation; bounded fixtures | Weak unconstrained policies |
| M07.4 | Optimization and independent reference; depends M07.2-3 | Canonical exact algorithm, lazy reference MILP/LP, numerical/status contracts and pilot evidence | Exhaustive enumeration, proof-boundary fixtures, tiny differences, secondary optima, false-success/timeouts,24h resources and repeats | New solvers or epsilon perturbations |
| M07.5 | Marginal-quantile planning; depends M07.4 | P07/P08/S01, complete U01 metadata and explicit limitations | Triple/crossing/missingness, same constraints, no joint assumptions | Training/calibration/stochastic spatial model |
| M07.6 | Evaluation/publications; depends M07.3-5 | Fixed schedules, complete supports, precise sums/nulls, H01, immutable partition restart and final-freeze proposal | Independent metrics, masks, alias accounting, provenance/readback/interruption; full projected storage | Outcome-tuned matrix or premature final runs |
| M07.7 | API; depends M07.6 and Checkpoint C | Additive bounded explicit compute and result/provenance reads, shared ownership/admission, strict contracts/errors | API/OpenAPI/runtime schemas, conflict/busy cases, no auto experiment, responsive health | Phase06 runner/DB changes |
| M07.8 | Fifth dashboard; depends M07.7 | Decision Allocation - Simulation, synthetic explanations, accessible maps/tables, comparisons/provenance | Unit/types/build/browser, keyboard/narrow/offline/stale responses; one active compute | Redesign or physical dispatch visuals |
| M07.9 | Comparative research; depends M07.6, successful pilots and owner-approved final freeze | Primary/sensitivity/H01 evidence, negative results, paired analysis and measured resources | Sequential admitted runs, fixed reference cases and independently reconstructed summaries;4h/3GiB-storage envelope | Additional fits/data, adaptive scenarios |
| M07.10 | Independent verification/formal acceptance; depends M07.2-9 | One independent review, mandatory corrections, focused verification, final evidence/retention inventory and owner disposition | Full unchanged gates and proportionate real-world verification; exact retained evidence | Automatic cleanup, push/merge/release |

## 5. Autonomous checkpoints and admission

A=M07.1 only is authorized now. B=M07.2-6 core/pilots, C=M07.7-9 product/admitted research,
D=M07.10 independent review/acceptance each require explicit owner approval. Within an
approved checkpoint proceed through routine implementation, fixes and required gates
without repeated handoffs. Escalate material methodology/architecture changes, dependency
conflicts or resource infeasibility. No self-authorization from a passing pilot or this plan.

Preserve3GiB available-memory minimum, existing RSS admission/running guards, one heavy
operation, sequential CPU, initial300s segments,2s primary/5s secondary reference solves,4h research allowance,
1GiB retained results/1GiB spill/3GiB aggregate additional storage, existing twofold storage
projection/90% admission and30GiB large-admission/20GiB running free-disk reserve. TD23
remains environmental debt, not a software fix; no unrelated process/settings changes.

## 6. M07.1 disposition and owner decisions

M07.1 deliverables establish exactness mathematically, not experimentally. Canonical exact
arithmetic and fixed reference cases need later implementation/verification. Explicit
remaining decisions: owner acceptance of M07.1 and authorization of Checkpoint B;
approval of P04/P06 physical aliasing and reduced matrix before final experiments;
successful pilots followed by approval of final execution freeze. Reference numerical
equivalence does not establish exact tie identity. No new dependency/lock change is needed
for the supported existing locked environment; standalone distribution remains excluded.

No implementation, solver execution, experiment, training, recalibration, R02 resume,
cleanup or external write occurred. Exact local commits and completed documentation
checks are reported in the development log and ignored verification evidence. Stop after
this checkpoint. Push/merge remain separately unauthorized, and remote identity unverified.


## Checkpoint C authorization — 2026-12-07

Owner formally accepts B/M07.2–6 and authorizes M07.7–9. API/dashboard implementation
is documented in [report041](../research/041-phase07-checkpoint-c-integration.md). Final
research requires immutable source/artifact/protocol/case freeze recorded in a local commit
and fresh memory/runtime/separate retained-storage admission. New620/620 MILP, zero LP;
cumulative798/798/1596; primary2s/secondary5s. No automatic retries/cap increases.
M07.10 remains excluded pending explicit Checkpoint D authorization. Earlier authorization
sections are the historical M07.1 disposition, not current implementation status.


## Checkpoint C disposition — 2026-12-07

M07.7/M07.8 are implemented and verified. Frozen M07.9 execution stopped after216 D00
hours because a prospectively fixed P06 secondary MILP timed out at5s. No retry or budget
increase; C remains incomplete. No final Q1/sensitivity/q10/H01 completion or verified
regret claim. All partial evidence and exact remaining jobs/cases retained. See
[report043](../research/043-phase07-checkpoint-c-results.md). M07.10 remains excluded.


## Targeted continuation disposition — 2026-12-08

Owner accepts M07.7/M07.8. Secondary-only15s and exactly+1 secondary/total were approved,
recorded before the sole P06 retry; it passed without a primary rerun. Frozen research
advanced to912 D00 hours but stopped on a different P08 secondary status2 infeasibility.
M07.9/C remains incomplete. No new retry, resource-cap increase, case removal or methodology
change.159 complete fixed cases, one blocked and460 untouched retained. M07.10 remains
excluded. See [report044](../research/044-phase07-checkpoint-c-continuation.md).


## P08 pre-retry stop — 2026-12-08

Approved one P08 presolve-disabled secondary retry and ceilings798/800/1598 were not
activated: owner-required preflight found a concrete unattainable primary-objective equality.
M07.9/C remains incomplete under TD25. No new native/specialized work; all completed
partitions/caches/records preserved. Owner protocol correction is needed before recovery;
no automatic isolated retry, case removal, tolerance relaxation or M07.10. See
[report045](../research/045-phase07-p08-objective-lock-inspection.md).


## TD25 correction proposal — 2026-12-09

Owner accepts the development-agent handoff, suspends the P08 retry and authorizes a
bounded TD25 investigation, correction proposal and prospective validation plan only.
The defect mechanism, evidence impact classification, alternatives and the recommended
one-sided-lock protocol with exact certificate and post-verification are recorded in
[report046](../research/046-phase07-td25-reference-protocol-correction.md). No correction
is implemented and no native call is executed; proposed validation needs8 primary and16
secondary MILPs with revised ceilings806/816/1622. M07.9/C remains incomplete under TD25;
the suspended P08 invocation remains unspent; M07.10 and Phase08 remain unauthorized.


## Overnight implementation and stopped validation — 2026-12-10

Owner authorizes autonomous overnight execution of the approved correction. The
one-sided primary-preservation protocol, certificate, classifications, corrected
controllers and the overnight execution controller are implemented and unit-controlled
(commits b5fa802 through fbe1f95); the immutable amendment revision a72f7a4b records
ceilings806/816/1622 and the superseded presolve-disabled P08 retry. Native validation
recovered the blocked P08 case and verified five further representative historical
cases end-to-end, then stopped incomplete under the section18 rule when
certificate-inconclusive case54ffb976 classified as a numerical artifact — its historical
status0 was a tolerance artifact, confirming the class5 qualification. Actual native
consumption is344/346/690 MILPs with96 LPs; the frozen research was correctly not
admitted and its boundary is preserved exactly. M07.9/C remains incomplete; the
artifact-inconclusive disposition, the unexecuted matrix remainder and the amended
acceptance contract require owner decisions. See
[report047](../research/047-phase07-corrected-protocol-validation-disposition.md).


## Revised dispositions and environmental continuation stop — 2026-12-10

Owner amends the validation gate prospectively and authorizes completion of the
matrix and the frozen workload under non-blocking honest dispositions. The
matrix completes (14 verified, 2 artifact-inconclusive, zero counterexamples);
the P08 recovery and the second inconclusive case verify natively. The research
republish passes measured admission but stops on TD23 environmental memory
pressure (a concurrent game session); four execution-control defect classes are
remediated with full disclosure, the first republish publication is superseded
negative evidence, and the boundary is durable and resumable at cumulative
352/359/711 MILPs against ceilings806/816/1622. M07.9 remains incomplete pending
environmental recovery or owner disposition. See
[report048](../research/048-phase07-revised-dispositions-execution.md).


## Final resumption — 2026-12-10

Owner authorizes continuous completion under revised ceilings812/819/1631
after an exact-fit read-only reconciliation (460 untouched cases, zero
surplus). Environmental admission passes; eight supervised segments consume
314 primary and318 secondary MILPs, publishing the complete D00 primary Q1
evaluation (93 partitions), D01, D02 and3 D03 partitions. The launcher stops
at the accepted projection of14,567.33s against14,400 — an exact167.33s
shortfall dominated by the independent metric-reconstruction allowance; no
guard is weakened. All138 published partitions are independently
reconstructed (20,503 exact objectives, SQL cross-checks, pooled metrics and
geography), establishing the first complete-quarter results: ML03 exceeds B05
(+61,842 served, +56,841.7 J), proportional exceeds exact realized utility
under both sources, q50 exceeds q90. Reference dispositions:305 verified,
156 historical qualified,12 artifact-inconclusive,1 witnessed infeasibility.
M07.9 remains incomplete (D03-D07, S01, H01 blocked by the projection
shortfall, durably resumable); no M07.10 or Phase08. See
[report049](../research/049-phase07-final-resumption-complete-quarter.md).


## Final completion runtime amendment — 2026-12-10

Owner accepts the completed D00/D01/D02/partial-D03 results and prospectively
authorizes a revised cumulative runtime ceiling of 15,300 seconds (preserving
the historical 14,400-second ceiling and 167.33s projection-stop record), with
unchanged invocation ceilings 812/819/1631 (true cumulative 666/673/1339 + 96
LPs after correcting a four-secondary double-count, leaving 146/146/292 exact
fit for the 146 untouched cases). Immutable supplemental runtime amendment
`c17af0548ffb74e3b1dffa668fc8cdcb54cc798b7c308e3bf0fffaba450e59b4` is
published at commit `4bd189f` under `data/processed/phase07c-completion-v1/`.

Segments 33 and 34 completed D03 (21/21) and D04 (21/21) and published 3/21 of
D05 (`180/351` partitions total; `12` primary and `12` secondary MILPs).
Segment 35 stopped at `launcher-admission-block-035.json` (`15,360.11s >=
15,300s` under the unchanged projection formula; actual charge `11,833.54s`).
Independent reconstruction verified all 42 new partitions (`180` total, `25,533`
exact objectives, `317` verified / `0` counterexamples, charge `11,929.00s` of
`15,300s`). Cumulative MILPs: `678` primary / `685` secondary / `1,363` total
(`134/134` remaining for `134` untouched cases). M07.9 remains incomplete
(`D05` remainder, `D06`–`D07`, `S01`, `H01`) pending owner disposition on the
admission-projection gate; no M07.10 or Phase 08.

Progress-aware projection correction (`2fa6050`, `122` decision tests and Ruff
clean) accounts separately for remaining nested journal calls (`394.26s`),
non-overlapping forecast (`0.5263s/epoch`) and `H01` (`0.3662s/epoch`)
publication/DuckDB I/O (`1,811.69s`), and remaining reconstruction
(`461.26s` for `171` partitions), preserving the `600s` reserve and `1.25x`
multiplier. Immutable projection amendment
`c2a3c5a3a661c06918a723eb3c08183427260e5af42dc72a8913ef46553a181b` records old
vs corrected segment-35 (`15,360.11s` vs `16,101.29s`) and current-boundary
(`16,013.00s` on `11,929.00s` charged, `713.00s` shortfall) projections. Under
the unchanged `15,300s` ceiling and `1.25x`/`600s` safety margin, fresh admission
blocks honestly without estimator tuning.

Owner accepts the projection correction and prospectively authorizes a **18,000s**
cumulative runtime ceiling (`8d12ddde538cfb0eb459eb085976e44d4de1c31cee3063da9a574bd819180801`
at commit `b805216`, preserving `admission-blocked-02.json` and `600s`/`1.25x`
safeguards) to complete `D05`–`H01` and independent reconstruction.

Fresh admission passed (`16,014.00s < 18,000s`, `3.684 GiB`). Segment 35
published 5 more `D05` partitions (`185/351` total, `8/21` `D05`) and consumed
`2/2` MILPs (`680/687/1,367`, `132/132` remaining), before
`external_worker_resource_guard` terminated it at `84.08s` under TD23 host
memory pressure (`2.944 GiB < 3.0 GiB` floor; worker peak `395.3 MB`). Durable
boundary preserved (`11,934.07s` + `300s` interruption reserve on next open,
projected `~16,194.52s < 18,000s`) awaiting host memory headroom; resume at
segment 36.

## Formal Phase 07 acceptance and closure — 2026-12-10

Phase 07 (`M07.1`–`M07.10`) is **complete and formally accepted**. Remediation
(`4f3ddcd`..`eb78d1e`) resolved Checkpoint D findings `H1`, `L1`, and `L2`, passed
full local regression and hosted PR #9 Windows/Ubuntu CI (`48639140574`), merged
regularly into `main` (`0d38f33`), passed post-merge `main` CI (`48641070315`),
and completed conservative temporary/pytest cleanup (`99` roots, `101,508,391`
logical bytes removed) with all protected manifests (`280` Checkpoint C, `264`
resumption, `55/55` training ledger) re-verified exact. See
[formal acceptance052](../research/052-phase07-formal-acceptance.md) and
[retention record](phase-07-storage-retention.md); no Phase 08 implementation.

## Checkpoint D remediation and M07.10 closure — 2026-12-10

The owner accepted Checkpoint D independent review Recommendation B (accept after
narrowly scoped remediation) and authorized H1, L1, and L2 fixes, formal M07.10
acceptance, full regression and hosted Windows/Ubuntu CI, PR integration into
`main`, conservative storage cleanup, and final closure evidence under scope
freeze. Target fixes update completed final publication paths in
`apps/backend/src/flowcast_app/decision_service.py` from `phase07-final-v1/` to
`phase07-final-v4/` (H1), correct the witnessed numerical infeasibility
timestamp in [report050](../research/050-phase07-checkpoint-c-completion.md)
from `D00 P08 2026-02-08T05Z` to `D00 P08 2026-03-15T04:00:00Z` (`day-20260315-00`)
(L1), and update active status/dashboard usage documentation without claiming
TD25 still blocks Phase 07 (L2). See
[remediation051](../research/051-phase07-checkpoint-d-remediation.md). No Phase 08
implementation, new experiments, or solver calls are authorized.

## Checkpoint C completion — 2026-12-10

Host memory recovered (`5.769 GiB`). Segment 36 recorded `FileExistsError` on
uncompleted `D05/day-20260203-00`; `cleanup_interrupted_partitions` (`9643e4a`)
remediated interrupted staging recovery (`124` decision tests, `95.36%` branch
coverage, Ruff clean). Segments `37`–`44` completed `D05`–`D07`, `S01`, and
`H01` (`351/351` partitions, `812/819/1,631` MILPs, `96` LPs, `0/0` remaining).
Independent reconstruction verified all `213` remaining partitions (`351`
total, `35,380` exact objectives; final charge `13,941.07s` of `18,000s`; `451`
verified, `156` historical qualified, `12` artifact-inconclusive, `1` witnessed
infeasibility, `0` counterexamples). M07.9 and Checkpoint C are complete and
sealed under `data/processed/phase07c-completion-v1/completion-manifest.json`;
see [report050](../research/050-phase07-checkpoint-c-completion.md). Ready for
separate owner-authorized M07.10 (Checkpoint D).
