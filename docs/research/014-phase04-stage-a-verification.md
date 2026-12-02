# Phase 04 Stage A implementation verification

**Date:** 2026-12-02 (Europe/Berlin). **Scope:** M04.2-M04.5 local implementation and bounded pilots. This is implementation-agent verification, not an independent review, final benchmark or owner acceptance of Stage A.

## Authority and scope

Started from clean development/phase-04 at ddc81a7d27b466c7855c46c4d33f042809404426 after formal M04.1 acceptance. The owner authorized Stage A, necessary dependencies, tests, documentation and descriptive local milestone commits. The owner confirmed no prior examination of January-March 2026 data or forecasting outcomes; that quarter is reserved independently on owner testimony. No 2026 source was acquired, explored or evaluated. Cross-year tests use synthetic observations only.

No M04.6 search, final feature ablations/selection, quantile benchmark training, November-December Phase 04 comparison, full-2025 refit or final evaluation was executed. Phase 02/03 remain accepted and unchanged; the original negative Phase 03 generalization finding is preserved. No push, merge, GPU/cloud work or cleanup occurred.

## Implemented interfaces

| Module | Public responsibilities |
|---|---|
| forecasting/features.py | registry/feature_contract; build_features for single-origin inference and bounded batches, 64 F05 fields, cumulative F01-F05 |
| forecasting/ml_data.py | InputScope/load_ml_panel, FOLDS/Dataset/dataset_batches, immutable publish_dataset/read_dataset, source_identity/verify_identity |
| forecasting/ml_common.py | Explicit training-fitted Transform, constrained prediction rows, immutable bundle/hash/version contracts and round-trip checks |
| forecasting/ridge.py | RidgeConfig/fit_ridge/RidgeModel.predict/save/load_ridge |
| forecasting/trees.py | TreeConfig/fit_tree/TreeModel.predict/save/load_tree for L1 and Poisson, approved candidate maps and bounded pilot/development/fixed modes |
| forecasting/ml_resources.py | Native available-memory/RSS inspection and bounded subprocess supervision |

scripts/measure_ml_features.py provides a January-only feature measurement. scripts/run_ml_pilot.py records per-family allocation/history and launches one supervised pilot. There is no ML inference CLI/API service yet; M04.8 owns that work.

## Scientific and contract controls

Features are calculated from exact UTC positions with SQL windows ending at each origin; the largest window is [origin-671h,origin], 672 positions. Target calendar values use America/New_York. An observation labelled 03:00 cannot be issued before 04:00. Label joins are outside the feature builder. Partial geographical sums are not complete aggregates; complete-hour counts accompany their rolling means. No unavailable observations become zero counts.

Tests cover hand values, zero/missing distinctions, window/age boundaries, exact daily/weekly references, causal four-week summaries, future perturbations, independent-prefix/batch equality, DST, month/year changes and aggregate completeness. Input scopes require original manifest/reference/consumed hashes and physical schemas. D1/D2/A dataset cutoffs, first h-1 evaluation exclusions, label availability, unique keys, ordered types, cross-part consistency and inventory/corruption failures are tested. Fitting never receives evaluation-role data; category maps and numerical median/scale parameters are training-fitted.

Ridge categories are sparse and never continuous zone measurements. F03 includes explicit approved missing flags; F01/F02 acquire no hidden indicators. Tree categories use explicit int32 mappings, NaNs remain missing and zero_as_missing is false. Both return raw values and constrained finite nonnegative native/final predictions, clipping fields and explicit nonfinite failures. No initial ML fallback is used. Numerical/schema errors are not disguised as successful forecasts.

Native LightGBM Booster initialization and updates form one estimator fit. Complete native default parameters are dumped before its first boosting update; no second estimator is constructed for default inspection. Development mode requires D1/D2 F03, explicit common-support membership and at most 1000 rounds with the accepted 50-round rule. Fixed mode checks ceil(median(D1,D2 best iterations)); actual Stage A runs used only pilot mode. Full temporal selection/support publication remains M04.6 work. U01 was not trained.

## Dependencies

Constrained Python 3.12 compatibility solve and project lock comparison succeeded. Installed scikit-learn 1.9.1, LightGBM 4.7.0, SciPy 1.18.1, joblib 1.6.0, threadpoolctl 3.8.0, narwhals 2.30.0 and cloudpickle 3.1.3. All prior locked versions are unchanged, including NumPy 2.5.5, pandas 3.1.1, DuckDB 2.0.1 and PyArrow 26.0.1. uv rebuilt the editable FlowCast package. No unrelated upgrade or GPU dependency.

uv add --dry-run is unsupported in installed uv 0.13.10; the rejected command changed nothing. A supported uv pip compile with all existing locked versions constrained performed the compatibility solve. Sandbox DNS failed first; authorized network execution succeeded. uv add with --no-sync updated the lock, comparison verified no prior-version changes, then uv sync --locked installed. Evidence is under data/tmp/phase04-stage-a and the committed dependency diff. Windows imports/native objectives/sparse fits/serialization were exercised. New Ubuntu execution is unverified; hosted CI was neither triggered nor claimed.

## Measured bounded data and resources

January 2025 baseline only, all 263 mapped zones, h1, F05, 168-hour chunks: **195,409 rows, 64 fields, five parts, 6,932,453 bytes**. Final v3 measurement: load 0.0610751s, feature generation/publication 2.1755701s, total 2.2366455s, peak RSS **280,756,224 bytes**. Source grid has 195,672 zone-hours; h1 training excludes the first 263 keys without origin context. All published rows were read back with source/artifact identities and contract validation.

Keep data/processed/phase04-stage-a-january-v3 and data/tmp/phase04-stage-a/phase04-stage-a-january-v3-measurement.json. v1/v2 are superseded implementation evidence retained pending deletion approval. v1's measurement wrapper originally wrote a diagnostic after the completion manifest; the corrected wrapper writes diagnostics outside the publication. v3 adds the final cross-part/inventory/Git/version provenance checks. These were bounded feature transformations, not model fits or benchmark reruns.

All three pilots used January 1-15 available training labels, the first 32 mapped zones, F03/h1 and four CPU threads. Geographical feature measurement/production used the full mapped universe before any pilot-zone filtering. No accuracy-based selection was made.

| Pilot | Configuration | Rows | Fit seconds | Native lifetime peak RSS bytes | Clipped / rows | Final coverage |
|---|---|---:|---:|---:|---:|---:|
| ML01 | alpha1, <=200 LSQR iterations | 11,488 | 0.2740456 | 280,092,672 | 3,733 / 11,488 | 100% |
| ML02 | L1 T1, 100 rounds | 11,488 | 0.2729321 | 274,616,320 | 3,292 / 11,488 | 100% |
| ML03 | Poisson T1, 100 rounds | 11,488 | 0.2575393 | 279,465,984 | 0 / 11,488 | 100% |

Ridge sparse matrix: 11,488x115, 418,720 nonzeros; 67 LSQR iterations. Both trees completed 100 updates. Raw ranges: Ridge -6.0295648..132.1517142, L1 -0.02208465..16.9813959, Poisson 0.1727584..69.7499530. Clipping is about 32.49%, 28.66% and 0% respectively. These are training diagnostics, not comparative validation accuracy. No candidate or feature definition changed because of them.

Worker totals including data preparation/serialization were 0.9744739/1.0057295/0.9352619s; parent/import-inclusive wall times were 4.7374237/4.7678515/4.7705141s. Native Windows peak working set is process-lifetime resident memory, including imports/preparation; it is not committed memory, an isolated fit peak or a full-scale estimate. The original matrix-size estimates remain estimates. No extrapolated full-year training result is claimed.

The first Ridge attempt was blocked before worker launch at the 4 GiB headroom gate; follow-up available memory was 4,211,589,120 bytes versus 4,294,967,296 required. The owner freed memory and authorized retry under unchanged limits. This consumed zero training calls. Keep Ridge v1 preflight and ledger history. The successful Ridge run's initial parent RSS figure (4,943,872 bytes) measured the venv launcher, not its worker; it is not a valid fit-memory estimate. Native worker peak above remains valid. Supervision was corrected to an atomic self-reported worker PID; synthetic allocation and RSS-limit termination tests verify it without another model fit. Corrected sampled L1/Poisson peaks: 261,451,776/266,350,592 bytes. Sampling may miss transients. No approved limit was relaxed.

## Serialization and fit accounting

Ridge uses NPZ coefficients/intercept plus explicit JSON transformations/maps. Trees use native LightGBM text models plus the same versioned mapping contract. Bundles preserve source/data/configuration/fit/dependency/hash provenance and completion manifests. Original/loaded predictions matched at atol=rtol=1e-6 with maximum absolute difference **0.0 for every pilot**. A separate final readback predicted 512 bounded rows from each retained bundle, all available. Hash, version, inventory, source and ordering checks remain active.

Experimental ledger: **3 completed training calls, 0 failed or interrupted fits, 1 blocked preflight with no fit**. Stage A pilot allocations are exhausted; **52 of 55 total experimental fits remain**. No Ridge pilot was repeated after the monitor correction. Synthetic tests separately execute five successful Ridge and eight successful tree fits per corresponding test-module execution, plus a small native initialization API probe; targeted/regression repetitions are verification rather than research candidates. An initial native API probe passed a Python range as label and failed before construction; list/array labels resolved that scratch issue without affecting production inputs.

Actual pilot commands used fresh destinations:

```powershell
.venv/Scripts/python.exe -B scripts/run_ml_pilot.py ML01 data/processed/phase04-stage-a-ridge-pilot-v2
.venv/Scripts/python.exe -B scripts/run_ml_pilot.py ML02 data/processed/phase04-stage-a-l1-pilot-v1
.venv/Scripts/python.exe -B scripts/run_ml_pilot.py ML03 data/processed/phase04-stage-a-poisson-pilot-v1
```

These are historical commands, not authorization to rerun consumed allocations. Retain the three directories and data/tmp/phase04-stage-a/pilot-ledger.json.

## Regression and retained limitations

Final full command used .venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/stage-a-final-01 -o cache_dir=data/tmp/stage-a-cache-final --cov --cov-report=term -q with COVERAGE_FILE=data/tmp/.coverage-stage-a-final: **299 passed in 59.96s**, **96.17% combined statement/branch coverage**, unchanged 90% gate. Ruff lint and formatting passed; final formatting check reported 124 files already formatted. A subsequent resource-limit test strengthening passed both resource tests in 1.13s. Its first scratch command used an incorrect escaped Windows path replacement; correcting the test command resolved it. Production code did not change after the final full regression.

Earlier checkpoints and genuine corrections remain in the development log. In particular, round-trip verification now rejects nonfinite raw values explicitly; equality of infinities is not valid evidence. Fixture discovery and pandas day-of-week spelling corrections are test/compatibility work, not new scientific results. No test threshold or existing scientific check was weakened.

Final integrity checks matched all **108 canonical Phase 02** and **120 Phase 03 test** artifact hashes. Original manifest/configuration hashes remain unchanged. Existing forecasting/preprocessing implementation modules and CLI were not modified. TD-13 new source identity and TD-15 new loader override are implemented only in Phase 04 interfaces; legacy replay limitations remain, original manifests/fingerprints are preserved, and TD-14 is deferred with alpha1 unchanged.

No material Stage A blocker remains. Full-fold convergence/runtime/memory, performance comparisons, quantile uncertainty and fresh Ubuntu execution remain unverified. Shared h1 tuning, ML02-led future ablation and the timely-observation/coverage/DST limitations remain as accepted. [Storage retention](../plans/phase-04-stage-a-storage-retention.md) records exact candidate paths/sizes and retained evidence; no deletion is authorized or performed. Stage A is ready for owner review and later M04.6-M04.8 authorization, not automatic continuation.
