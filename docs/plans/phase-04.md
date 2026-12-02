# Phase 04: Machine learning forecasting and uncertainty

**Status:** M04.1 formally accepted by owner. Stage A (M04.2-M04.5) locally complete with verification and three bounded pilots; Stage A formally accepted. Stage B M04.6-M04.8 authorized and in progress; M04.9 onward remain unauthorized.
**Date:** 2026-12-02 (Europe/Berlin).

## Authority and starting evidence

On 2026-12-02 the owner accepted the exact M04.1 specification at ddc81a7d27b466c7855c46c4d33f042809404426 and authorized sequential Stage A. The owner additionally confirmed no prior examination of January-March 2026 Yellow Taxi data or forecasting outcomes. Experiment B's non-exposure prerequisite is satisfied on owner testimony, not independent verification. Formally reserve that period for independent temporal generalization. No acquisition, exploration or evaluation before M04.9 authorization and a complete model/feature/selection/evaluation freeze. Authorized acquisition may validate schema/integrity; findings cannot drive performance-based adjustments. Subsequent development using B forecasting outcomes must reclassify B as exposed evidence. This current authority supersedes historical pending-acceptance statements below.

The owner accepted the read-only onboarding report and authorized M04.1, creating development/phase-04, documentation changes and one descriptive local milestone commit. Verified starting checkout: clean main at 97b553b3eea552550d781c1e5d36403e0953eba3. Phase 02 and Phase 03 remain accepted; no material blocker requires reopening them. Git branch creation initially hit the sandbox's read-only .git boundary; the authorized command succeeded through the permission mechanism, without changing scope.

The owner approved global direct horizons, approach C, baseline-only inputs/targets, the ML01/ML02/ML03/U01 registry, bounded features/ablations, nonnegative ML constraints and CPU resource direction. Exact folds/configurations/budgets in the [ML specification](../ml-forecasting-specification.md) were formally accepted at ddc81a7. ADRs [016](../decisions/016-global-ml-architecture-and-causal-features.md)-[019](../decisions/019-ml-artifacts-resources-and-source-identity.md) record related decisions. No M04.2 code, installation, lock edit, download, training, feature dataset, Phase 03 replay, push or merge is part of M04.1.

## Scope and fixed sequencing

Predict recorded Yellow Taxi pickups across all 263 mapped zones at 1/3/6/24 elapsed UTC hours using separate global estimators. Preserve latest-completed-hour origins, missing observations, baseline coverage/DST semantics and timely-observation limitations. Reuse accepted evaluation calculations without changing completed publications or architecture speculatively.

Experiment A: January-August fit; September-October final selection; exposed November-December historical comparison, no final refit. Two development folds: January-May fit/June evaluation and January-June fit/July evaluation. All fit/transform boundaries and first h-1 evaluation exclusions are specified before implementation.

Experiment B: January-March 2026 evaluation after frozen-configuration full-2025 refits, conditional on owner confirmation of outcome non-exposure and later acquisition authority. Baseline-only new publication; preserve canonical 2025 and all Phase 03 artifacts. No B tuning/calibration, and no new statistical winner selection. A/B MASE scales use their respective approved training periods and are reported separately.

Develop contracts and inference publication interfaces before final evaluation. M04.6 selects development hyperparameters; M04.7 completes feature/uncertainty experiments; M04.8 completes final validation ranking, all fitted artifacts, inference and freeze. M04.9 cannot begin outcome evaluation before that freeze. Dates and methodology are frozen before inspecting B outcomes; B outcome non-exposure is an owner prerequisite, not a claimed independent finding.

## Milestones and acceptance

All resource allocations below are maximum ML training calls; actual reuse/failures are recorded. One call trains one estimator. No implementation outcome is claimed by this table.

| Milestone | Dependencies | Expected outputs | Acceptance criteria | Resource allocation |
|---|---|---|---|---|
| M04.1 Architecture and methodology specification | Accepted onboarding; clean accepted main | This plan, ML specification, ADRs 016-019, README/roadmap/log/debt updates, local commit | Coherent exact folds/features/models/selection/uncertainty/contracts/budgets; documentation/link/whitespace/scope checks; no implementation or data/environment changes; owner formally accepted at ddc81a7 | 0 fits/downloads/installations; documentation only |
| M04.2 Leakage-safe feature engineering | M04.1 acceptance and explicit implementation authorization | Shared bounded feature builder; compact registry and meaningful synthetic tests | Real DuckDB where relevant; exact UTC lags/windows/seasonal/aggregate formulas; prefix equivalence/future perturbation; missing-zero distinction; DST, sparse/all-missing/constant zones and cross-month/year boundaries; no scoring labels exposed to builder | 0 fits; bounded synthetic inputs; 4GB/four-thread managed connection |
| M04.3 Feature contracts and training datasets | M04.2 | phase04-features-v1 and input-scope/dataset contracts; A datasets and provenance | Unique origin/horizon/zone keys, available-label filtering with counts, fold-local transforms, no target leakage, explicit source hashes and 672-position context; physical schema readback; bounded versioned loader/reference portability extension if needed | 0 fits; one feature base, sequential horizon materialization; <=5 GiB derived and <=5 GiB active intermediates |
| M04.4 Ridge regression baseline | M04.3; explicit dependency/lock authorization and compatible resolution | ML01 adapter, sparse transforms, NPZ/JSON serialization, resource pilot | Python 3.12 import/sparse/convergence/constraint/round-trip tests; training-only imputation/scaling/categories; no fallback concealment; preserve lock versions unless approved conflict resolution | <=1 pilot, <=31 days/32 zones, <=200 iterations, <=10 minutes |
| M04.5 LightGBM forecasting models | M04.3; dependency gate; resource evidence | ML02/ML03 and shared U01 adapter contracts, categorical maps/native serialization; tree pilots | CPU four-thread fits, exact objective/configuration export, category/missing handling, constraints/failures and round-trip tests; resource evidence before scaling | <=2 pilots, each <=100 rounds, <=31 days/32 zones, <=10 minutes |
| M04.6 Temporal tuning and candidate evaluation | M04.4-M04.5; successful resource gates | D1/D2 scores/support, 9 candidate configurations, family selections and fixed iterations | Exactly two timestamp folds, h1 F03; fold-specific fitting; combined-sample MAE and deterministic ties; 50-round early stopping only in development; all failures disclosed/resolved | <=18 fits; <=1000 tree rounds/2000 Ridge iterations per fit; no extra candidates |
| M04.7 Feature ablation, interpretability and uncertainty | M04.6 | Five cumulative ML02 feature comparisons, F*, h1 U01 models/validation diagnostics, coefficient/gain/permutation analysis | Fixed development-selected ML02 config/T; deterministic F* choice; shared feature set limitation disclosed; q0.1/0.5/0.9 raw/constrained/rearranged values, pinball/coverage/width and training strata; bounded descriptive importance; no new search/calibration | <=8 fits (5 ablation + 3 quantiles); <=20,000 permutation rows, <=5 groups, 1 repeat; no extra fit |
| M04.8 Final selection, inference CLI and model publication | M04.7 | ML01/ML03 h1 validation, all point horizons, final ranking, model bundles/CLI and freeze manifest | Existing commands preserved; schemas/round-trips/failure publications; all choices fixed and reviewable; h1 overall/ML rankings distinguished from preselected B05; no A refit; B refit/date/metric protocol frozen | <=11 fits (2 h1 + 9 remaining horizons); inference/permutation/serialization do not retrain |
| M04.9 Historical comparison and 2026 generalization | M04.8 freeze; owner B non-exposure confirmation; explicit acquisition authority; validated new publication | A historical comparison, serial 2026 acquisition/preprocessing, B full-2025 models and A/B forecasts/metrics/uncertainty | No post-freeze selection; same keys/baseline targets and declared support; B baselines/scales refitted on full 2025 with alpha1/B05 fixed; boundary/context/DST checks; raw/reference/canonical/Phase03 preserved; separate MASE and honest exposure claims | <=15 B ML refits (12 point + 3 quantile); A scores existing fits; B00-B06 separately bounded; Q1 sources serial only |
| M04.10 Final research report, verification and acceptance | M04.9; all material findings remediated | Reproducible research report, one independent review and targeted remediation, final checks/retention inventory | Full tests/Ruff and >=90% combined coverage; current Windows/Ubuntu hosted checks via separately authorized external actions; scientific/contract verification; failures resolved; negative results retained; owner acceptance | 0 new model fits/searches by default; exact cleanup proposal only, deletion requires approval |

Implementation milestone verification includes the full pytest suite, Ruff lint/format and unchanged 90% combined statement/branch gate. Use .venv/Scripts/python.exe and .venv/Scripts/ruff.exe with unique --basetemp paths under ignored data/tmp/. No cosmetic tests for prose. Hosted CI, push/merge and independent-review coordination need the appropriate later authorization; the milestone table is not authority for external actions.

## Budget ledger and resource gates

Total <=55 experimental ML training calls: 3 pilots + 18 development + 5 ablations + 2 final h1 + 9 other horizons + 3 A quantiles + 15 B refits. This is 15 Ridge calls including one pilot and 40 tree calls including two pilots. At configured ceilings: 28,200 Ridge iterations and 38,200 boosting rounds. These are maximum algorithm iterations, not time estimates. Small network-free synthetic test fits are separately reported verification, never canonical-data tuning outside this ledger. Identical artifacts are reused; failed/aborted attempts count, and further retry/search allocation needs an owner-approved amendment. B00-B06 fit/replay once per D1/D2/A/B scope, without alpha search; reuse accepted A evidence when feasible.

CPU four threads, one training/search job, sequential horizons, controlled BLAS/OpenMP pools. Pilot before scaling; <=60 minutes/full fit and <=24 cumulative CPU-training wall hours. Soft process-memory stop 8 GiB, abort threshold 10 GiB, >=4 GiB available system RAM before starting. Sampling limitations must be recorded. DuckDB's configurable 4GB limit is not a process cap. Resource failures suspend expansion rather than prompting hidden subsampling or new configurations.

Retain candidate configurations/scores/support/resource/failure records, freeze manifests, fitted transformations/models, final predictions/evaluations and uncertainty diagnostics. Avoid unnecessary full-year/horizon copies and per-zone/origin file partitions. Newly retained derived files <=5 GiB, active temporary/spill files <=5 GiB; new raw-source sizes are not estimated before acquisition and require capacity review. These are planning controls, not measured feasibility. Preserve historical evidence and dependency environments. Inventory exact outputs and propose deletion only at the phase boundary under AGENTS.md.

## Dependency, data and debt gates

- Stage A installed approved scikit-learn 1.9.1/LightGBM 4.7.0 and necessary transitives after a constrained compatibility solve. All prior lock versions are unchanged; Windows sparse/native-objective/serialization checks passed. New Ubuntu execution remains unverified.
- No 2026 data download in M04.1. Later acquisition is serial from the official source; reject unsupported schema changes rather than silently altering target semantics. New baseline-only Q1 publication is immutable with complete source/reference/exclusion/grid/coverage/DST provenance.
- TD-13: new explicitly versioned exact-plus-CRLF-normalized source identity for Phase 04 only; preserve legacy byte fingerprints and reader behavior. Exact frozen replay is not required merely to compare saved accepted results.
- TD-15: bounded explicit reference override with mandatory original digest/snapshot checks when required; no manifest mutation.
- TD-14: defer while alpha remains 1.0; another alpha would require independent recurrence verification before claims.

## Accepted authority and remaining gates

The architecture direction is authorized. Exact folds, candidates, selection/fallback/quantile policies, resource envelopes and ADR contract details are formally accepted. Owner confirmation of 2026 non-exposure is recorded above; access remains gated on M04.9 and freezing. Stage A implementation/installation authority is fulfilled; M04.6 onward and 2026 acquisition remain unauthorized. No material inconsistency currently requires reopening Phase 02/03.

M04.1 was documentation only. Stage A subsequently implemented the approved interfaces and measured bounded January features/pilots. Full-fold feasibility, performance comparisons and new Ubuntu execution remain unverified. Stop after the Stage A completion report and local milestone commit; await approval before M04.6.

## Stage A execution progress

- M04.1 formally accepted; owner non-exposure confirmation recorded above.
- M04.2 complete: 64-field causal registry/builder; 265 tests, 97.32% coverage in 61.31s; Ruff passed. Experimental fits 0/55. M04.3 next.

- M04.3 complete: versioned scopes/folds/datasets/source identity/reference override; full 283-test checkpoint (97.38%) plus 18 targeted final-contract tests and canonical readback; January v3 evidence 195,409 rows/64 features, 2.2366455s, peak RSS 280,756,224 bytes. Experimental fits 0/55. M04.4 next.

- M04.4 complete: approved dependencies resolved/installed with all previous locks preserved; sparse Ridge/NPZ/JSON interfaces, one completed pilot (11,488 rows, 0.2740456s fit, native peak RSS 280,092,672 bytes), worker PID guard corrected. 291 tests in 55.93s, 96.57% coverage; Ruff passed. Fits 1/55; M04.5 next.

- M04.5 complete: native L1/Poisson adapters, approved candidate maps, declared development support/fixed-iteration guards and text serialization. Two T1/F03/h1 pilots completed at 100 rounds: L1 fit 0.2729321s/peak RSS 274,616,320 bytes; Poisson 0.2575393s/279,465,984 bytes. Final full suite 299 tests in 59.96s, 96.17% coverage; Ruff passed (final formatting check: 124 files already formatted), followed by two targeted resource-limit tests. All 108 Phase 02 and 120 Phase 03 test artifact hashes match. Experimental fits 3 completed/55 total, 52 remaining; one blocked preflight consumed no fit. Stage A stops here.

See [Stage A verification report](../research/014-phase04-stage-a-verification.md) for implemented interfaces, real commands/results, scratch corrections and limitations, and [storage retention](phase-04-stage-a-storage-retention.md) for exact generated paths/sizes. M04.6-M04.8 need owner authorization; no final evaluation or 2026 access has occurred.

## Stage B owner authority

On 2026-12-02 the owner formally accepted Stage A at e4d7a7b65a63876f69dabff614b792ada6b21752 and authorized M04.6-M04.8 sequential implementation, verification, up to 37 additional experimental fits and local milestone commits. Three Stage A fits are consumed; 15 calls remain reserved for Stage C. First scheduled D1 Ridge alpha1 fit is the full-scale checkpoint, not an extra pilot. No 2026 access, November-December ML comparison, full-2025 refit, cleanup, push or merge is authorized. This supersedes historical pending-Stage-B statements above.

- M04.6 complete: 18/18 scheduled fits, zero failures/interruptions. R03/alpha10000, ML02 T3/749 rounds, ML03 T3/1000 rounds selected by pooled two-fold h1 F03 MAE. 304-test full regression (64.04s, 92.04%) and targeted readback controls passed; max native peak RSS 3,405,111,296 bytes. Immutable development-selection-v1 and auditable fit ledger retained. Calls consumed 21/55, with 19 Stage B and 15 Stage C remaining. M04.7 next.
