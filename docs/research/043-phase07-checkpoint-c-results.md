# Phase 07 Checkpoint C — incomplete research, completed application integration

Date: 2026-12-07. **Checkpoint C is incomplete.** M07.7 API and M07.8 dashboard
implementation/verification are complete; M07.9 stopped on a fixed secondary MILP
timeout at the approved five-second limit. No retry, LP, budget increase, training,
calibration, cleanup, push/merge or M07.10 occurred. This report discloses partial
evidence; it does not claim a completed quarter or final policy ranking.

## Execution and remaining blocker

Source commit `248a63c9b81eb3527a342134f4804858da1002f8`; freeze-record commit
`8b9f23c1f0abf5c4ea4b5222ae58326569a82b84`.
Freeze SHA `cb02ef3157336f5e63aefbdcf3d03af345814ef899fbec95c25c5eacafa6fa82`
was published and committed before activation, under fresh admission. See
[integration041](041-phase07-checkpoint-c-integration.md) and
[freeze042](042-phase07-final-execution-freeze.md). Starting HEAD was
`010ada837a3b16aef37eb6a8835ff59934195927`, clean `development/phase-07`.
Final descriptive report commit is recorded by the completion seal; no history rewrite.
Local main/origin-main remain `1fcde7b3f70ad9dff40db1b39d60e884efcc00e8`.

The first research worker stopped after 192.6592037 monitored seconds. Fixed case:
D00, P06 ML03 exact, origin `2026-01-10T04:00:00+00:00`, target
`2026-01-10T05:00:00+00:00` (January10 midnight New York). Case SHA
`44868b935849386187d550d37886533884713ad4609adeca874744c42895fe6d`;
decision SHA `94c04247020dcb696b6a8f21e13208f8184e63093e9db5dbfa8804c95dad6aed`.
Primary returned status0 with exact objective equality and numerical agreement.
Secondary status1: time limit reached, no incumbent; wrapper wall5.1079283s
(native options time_limit5). It is **unverified**, not an optimal/feasible success.
The blocker and exact raw binary64 response cache remain retained. No further final
allocation/reference work was admitted. Read-only partial verification followed.

New research calls:865 specialized,651 baseline,37 primary MILP,37 secondary MILP,
zero LP/retries/interrupted invocations. Thirty-six complete two-stage reference cases
passed; the37th primary passed and secondary timed out. Historical178/178/96 remains:
cumulative215 primary/215 secondary/430 MILP and96 LP. Historical LP72+accepted24
exception, original two2s secondary timeouts/two single authorized5s retries and their
limitations remain unchanged. Current C application verification adds8 specialized and6
baseline calls separately; cumulative specialized929+8+865=1802. No budget is reset.

Across74 new reference stages:73 optimal, feasible and numerically agreeing;71 exact F
equal;73 actual A equal;0 allocation-identical. Two numerically agreeing P05 primary
stages (January2 and9 midnight targets) have unequal exact F and remain classified that
way; neither exceeds the canonical exact objective. Alternative tied/numerically close
allocations are not canonical identity. The failed secondary contributes none of these
successes. These counts do not replace the mandatory complete fixed-case verification.

Retained: nine daily D00 partitions,216 epochs,1512 physical decisions/397,656 rows;
four further exact vectors cached but unpublished/unscored. All1516 vectors have independent
feasibility/exact F/A reconstruction. Every1512 published vector also has independently
reconstructed SQL served/unserved/unused/actual/adjustment/cost/utility evidence. No final
group or complete-matrix manifest was published; the API does not expose partial work as
a completed experiment. All342 remaining jobs and583 unexecuted fixed cases are enumerated
in `partial-research-analysis.json`. Remaining new allocation work:17,475 specialized,
16,389 baseline,33,864 total. Another33,868 vectors/8,907,284 rows remain to publish,
including the four cached vectors. The failed mandatory secondary slot needs owner
disposition; unused solver capacity is not permission to retry it.

## Partial comparison — January 1–10 local, 216 hours only

All216 published epochs have complete primary and separate point-only support:56,808
zone-hour keys per logical policy. No exclusion within this partial interval. Outside it,
1,943 of2,159 D00 scheduled hours remain unscored; no unsupported hours become zeros.
Partial support SHA `a8b5d3cbaeb0a23ee5be454068941e437324aabf8799e8da83f6dcb4a698ad74`.
All policies below share976,125 recorded-pickup proxies and899,208 capacity units.
P04 aliases P06; eight logical policies have seven physical vectors. Point-only support
has the same216 hours here; it remains a separate six-logical/five-physical comparison.

| Physical policy | Served proxies | Pooled coverage | Realized J | Adjustment A | Cost |
|---|---:|---:|---:|---:|---:|
| P01 static | 640,405 | 65.6069% | 640,405 | 0 | 0 |
| P02 B05 proportional | 679,590 | 69.6212% | 664,814.8 | 147,752 | 14,775.2 |
| P03 ML03 proportional | 687,330 | 70.4141% | 671,699.6 | 156,304 | 15,630.4 |
| P05 B05 exact | 656,554 | 67.2613% | 652,136.8 | 44,172 | 4,417.2 |
| P06 ML03 exact | 671,017 | 68.7429% | 665,440.9 | 55,761 | 5,576.1 |
| P07 U01 q50 exact | 668,742 | 68.5099% | 663,392.1 | 53,499 | 5,349.9 |
| P08 U01 q90 exact | 663,344 | 67.9569% | 657,461.4 | 58,826 | 5,882.6 |

Percentages are approximate presentation; exact numerator/denominator and rational utility
remain in the analysis artifact. Unserved is976,125 minus served; unused is899,208 minus
served; utilization is served/899,208. Zero-denominator/null handling remains unchanged.
These are descriptive fulfilled-trip service proxies under synthetic capacity, not latent
demand, physical dispatch, causal transportation benefit or fresh forecasting evaluation.

Paired ML03-minus-B05 contribution: proportional +7,740 served/+6,884.8 J; exact
+14,463 served/+13,304.1 J. Paired exact-minus-proportional: B05 −23,036 served/−12,678 J;
ML03 −16,313 served/−6,258.7 J. Exact allocation spends less adjustment, yet lower realized
service dominates the cost saving here. q90-minus-q50: −5,398 served/−5,930.7 J with
+5,327 adjustment. Forecast-objective optimality does not imply realized optimality;
forecast-error/spatial-allocation explanations remain hypotheses. Frozen development
findings (ML03 proportional +10,278 served/+2,014.4 J over exact; q90 below q50) remain.

D01–D07 sensitivity, S01 q10 and H01 hindsight were not reached. No capacity/budget/penalty
sensitivity conclusion, q10 comparison or verified regret is available. Do not extrapolate
partial rankings to the complete quarter. H01 has not independently passed its fixed cases,
so hindsight regret is unavailable rather than an invented zero.

Geographical evidence contains all263 zones and borough aggregates per physical policy on
the same partial support. For P06: Manhattan564,524/818,204 served/actual; Queens
73,657/106,703; Brooklyn27,170/40,159; Bronx5,566/10,739; EWR99/200; Staten Island1/120.
Low-count denominators constrain interpretation; no demographic fairness inference.
Exact zone/borough numerator/denominator arrays are retained in the analysis artifact.

## Resource, integrity and retention evidence

Conservative cumulative guard charge:1152.591702000209s/14,400s, including historical
carry, nested invocation timing, applicable measured verification and explicit overhead
reserves. Known monitored wall total911.7869228000236s is a separate counter: historical
448.3165502, C preparation/browser/compression231.3139198, postfreeze232.1564528.
Unknown import/close tails are covered conservatively by explicit reserves, not invented
measurements. Regression, integrity hashing and documentation are separately recorded
under the accepted B accounting contract. Failed solve/worker timing is retained.

Research worker native peak312,131,584 bytes; minimum available5,514,670,080; no memory,
storage, disk or300s worker guard breach. Independent metrics32.1645027s, native peak
261,545,984/minimum available5,145,374,720; summary and unpublished checks likewise
pass. Frozen admission retained projection527,578,209 bytes fits separate1GiB; projected
guard13,971.2568203s fits14,400 with accepted future margin. A solver timeout is still a
verification blocker despite resource headroom. All accepted limits remain unchanged.

Final-small-record snapshot:51,115,992 Phase07 retained bytes;244,630,125 temporary;
60,268,359,680 free disk. Read-only repository inventory:19,434,728,646 logical bytes,
118,269 regular files,8,458 skipped links/junctions, no errors; snapshot precedes final
small documentation/seal. Exact generated paths/sizes and23 candidate paths are in
`storage-inventory-final.json`; estimated candidate savings147,094,522 bytes, actual
removed0. The snapshot bootstrap source is copied into retained C evidence. Regeneration
uses the recorded regression commands with fresh ignored basetemps. No cleanup is approved.

Git separately reports three temporary garbage files (not a cleanup authorization):
`.git/objects/6e/tmp_obj_TeFhpn`253,386,752 bytes;
`.git/objects/85/tmp_obj_HjccDO`138,641,408;
`.git/objects/a3/tmp_obj_YoOvhc`338,862,080. Total730,890,240 bytes requires separate
explicit owner approval before any removal. Environments, raw/reference data, all historical
reports/evidence, models, locks, publications and Git history are retained.

Protected final pass31.1253294s:1128/1154 snapshot files exact;24 authorized source/docs
verified from original Git identities; two transient index sidecars absent after normal
SQLite shutdown (original empty WAL and32KiB SHM). Durable index SHA
`fdc92d669702361d32ef478694245d5177fbd19066bd3cded78bd9ba331eaa77` and all run databases,
parked R02, scientific inputs/models/catalog/locks/geography remain exact. No snapshot or
historical seal was edited to hide sidecar lifecycle. Phase06:246 current+15 original Git
identities=261; A:3 current+10 original source identities and11 evidence members; original
B189/189 and supplement20/20 exact, unchanged full seals. Training ledger remains55/55,
SHA `293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.

Fresh final gates:411 scientific+256 backend tests,92.53119124935908% combined statement/
branch coverage (unchanged90% gate);37 frontend tests; strict TypeScript/build;14 browser
tests; actual four-size browser screenshots/parity; Ruff/format/Prettier, actual OpenAPI,
documentation links/whitespace and exact dependency locks. Existing chunk-size/upstream
deprecation warnings remain. Windows execution is fresh; hosted Ubuntu CI was not run.
TD23 shared-system pressure and live remote verification remain debt, not silently resolved.

## Required checkpoint disposition index

| Item | Disposition/evidence |
|---|---|
| 1 Overall | Incomplete: fixed5s secondary timeout. |
| 2 Repository | Clean start010ada8; final clean branch/index and HEAD recorded by seal. |
| 3 Commits |248a63c implementation;8b9f23c freeze; final descriptive report commit in seal. |
| 4 Milestones | M07.7/M07.8 implemented/verified; M07.9 blocked. |
| 5 API | Strict bounded compute/read/provenance, exact parity and native cancellation tests; report041. |
| 6 Dashboard | Fifth offline simulation view; actual four-size screenshots, eight verification specialized calls. |
| 7 Ownership/admission | Bidirectional replay exclusion, lock held until native work ends, fresh unchanged guards. |
| 8 Freeze | cb02ef31…afa6fa82, committed before activation; exact full SHA above. |
| 9 Periods/scenarios | Fixed Q1/503h sensitivity/D00–D07/S01/H01;216 D00 hours scored. |
| 10 Policies | Eight logical/seven physical primary; P04=P06. |
| 11 Specialized |865 research+8 app verification; historical929 retained. |
| 12 New MILP |37 primary/37 secondary; no retries. |
| 13 Cumulative |215/215/430 MILP;96 historical LP, zero new. |
| 14 Agreement |73/74 numerical;71/74 exact F;0 allocation identity;73 actual A equal. |
| 15 Failures | One secondary5s timeout, no incumbent; no interrupted/unfinished attempts. |
| 16 Support |216 complete epochs,56,808 keys/logical policy;1943 D00 hours not scored. |
| 17 Primary results | Partial table above; full-quarter conclusion unavailable. |
| 18 Forecast contribution | Partial ML03 positive under both methods; exact paired values above. |
| 19 Algorithm contribution | Partial exact lower realized service/J despite lower adjustment. |
| 20 Quantiles | Partial q90 below q50; q10 not executed. |
| 21 Sensitivities | Not executed; no inferred results. |
| 22 Hindsight/regret | Not executed/unverified; regret unavailable. |
| 23 Geography | Exact263-zone/borough evidence on partial support; no fairness claim. |
| 24 Negatives | Forecast objective differs from realized quality; partial/exposed historical support. |
| 25 Runtime | Guard1152.591702s; known monitored wall911.786923s, distinct accounting. |
| 26 Memory/storage | Measured above; final seal records final small-record inventory. |
| 27 Guards | No resource breach; solver verification timeout correctly stopped execution. |
| 28 Publications/metrics |9 immutable parts;1516 objective checks/1512 SQL outcome checks; no complete manifest. |
| 29 Regression |667 tests/92.5312%;37 frontend/14 browser and formatting/contracts passed. |
| 30 Protection | Durable protected artifacts exact; authorized Git originals and transient sidecars disclosed. |
| 31 Ledger |55/55 and unchanged SHA above. |
| 32 Paths | Evidence `data/processed/phase07c-verification-v1`; partial `data/processed/phase07-final-v1`; reports041–043. |
| 33 Seal | `completion-manifest.json` created last after clean report commit; exact member count/SHA returned with checkpoint handoff. |
| 34 Remaining | Mandatory secondary verification blocker; no automatic retry/cap change; owner disposition needed before research continuation. |
| 35 Active work | All assignment workers collected; existing host lock available; no owned active jobs. |
| 36 Checkpoint D | Not ready; C incomplete. M07.10 requires explicit owner authorization. |

The evidence seal records a completed **incomplete-status handoff**, not completed scientific
experiments or acceptance. Preserve all partial/cache/failure evidence for owner disposition.
