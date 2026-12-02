# Phase 04 Stage B verification and selection evidence

**Reporting supplement, 2026-12-03:** see [supplement019](019-phase04-validation-uncertainty-supplement.md) for all six individual raw/final macro quantile pinball losses missing from the frozen validation summary. These are defined-zone means from retained per-zone metrics, verified with a second summation method. This leaves original validation publications, model selection and freeze unchanged. [Independent review018](018-phase04-independent-review.md) is owner-accepted; TD-16's underlying reporting correction is deferred.

**Date:** 2026-12-02, Europe/Berlin. **Scope:** M04.6-M04.8 only. Stage A was formally accepted by the owner at e4d7a7b65a63876f69dabff614b792ada6b21752. Starting checkout was clean development/phase-04 at that revision. This report distinguishes validation/development evidence from independent evaluation; no November-December ML comparison or 2026 access is authorized here.

## Architecture and implemented interfaces

The accepted global direct-horizon architecture remains unchanged: ML01 sparse Ridge, ML02 native LightGBM L1 and ML03 native LightGBM Poisson, separate estimators for elapsed UTC h1/3/6/24 across all 263 mapped zones. U01 is three native h1 quantiles. The target remains unreconciled recorded fulfilled Yellow Taxi pickups. Historical observations update causally; fitted transformations and estimator parameters remain fixed.

New Stage B modules are experiment_ledger (auditable bounded attempts), ml_evaluation (statistical references, shared support, clipping and deterministic development selection), stage_b (monthly feature cache and supervised fit worker), ml_development (equivalent cached native validation evaluation), ml_selection (hash/result/task readback), ml_reference (one statistical fit/replay across horizons), ml_ablation (five-fit selection), quantiles (inherited native quantile fits), ml_uncertainty (postprocessing/metrics), ml_analysis (bounded descriptive importance and uncertainty publication), ml_final (validation ranking/freeze), and ml_inference (verified shared library/CLI inference). Existing accepted feature, dataset, Ridge, tree, statistical and preprocessing modules were preserved. The CLI adds ml-validate/ml-predict through lazy imports, preserving existing commands. No API service or new dependency was introduced; uv.lock and pyproject.toml remain unchanged from Stage A.

## M04.6 temporal tuning and full-scale checkpoint

D1 fits January-May, exclusive cutoff 2025-06-01 04:00Z, evaluates June; D2 fits January-June, cutoff 2025-07-01 04:00Z, evaluates July. Both start 2025-01-01 05:00Z. Training targets must complete by fitting cutoff. First evaluation origin is cutoff-1h; t=o+h, issuance o+1h. Only h1/F03 is tuned. D1 has 952,586 training/189,360 evaluation rows; D2 1,141,946/195,672. Each candidate has identical fold support; pooled development denominator is 385,032.

| Family | Candidate | Pooled D1/D2 MAE |
|---|---|---:|
| ML01 | R01 alpha1 | 4.47637034 |
| ML01 | R02 alpha100 | 4.42293475 |
| ML01 | R03 alpha10000 | **4.36993901** |
| ML02 | T1 | 4.11326992 |
| ML02 | T2 | 3.94627990 |
| ML02 | T3 | **3.78969670** |
| ML03 | T1 | 3.70060386 |
| ML03 | T2 | 3.59230479 |
| ML03 | T3 | **3.50842639** |

T1/T2/T3 remain 15/31/63 leaves, minimum 500/200/100 leaf rows, L2 1/5/10. Learning rate0.05, maximum1000 rounds and50 consecutive non-improving rounds are unchanged. Strict lower constrained common-support MAE improves the incumbent; earliest minimum wins. Candidate exact ties use candidate ID. Selected L1 best iterations D1=825/D2=673 imply fixed749; Poisson T3 reached1000 in both folds, implying fixed1000. Reaching the search cap is a limitation, not permission to extend it. Ridge uses alpha10000 and the approved LSQR tolerance/2000 ceiling.

The first scheduled full fit, D1 Ridge R01, was the resource checkpoint, not an extra experiment: 952,586x347 sparse matrix,48 raw fields; materialization14.4745269s, fit12.7868042s, worker28.5310307s, parent/import-inclusive32.1913322s; native lifetime peak RSS2,902,323,200 bytes, sampled worker peak2,579,476,480;95 iterations, round-trip difference0. Shared cache39,488,445 bytes; no sampled/residual spill. Four CPU threads and sequential jobs throughout. Across development, estimator time1304.5637603s, parent wall1470.2161001s, maximum native peak3,405,111,296 bytes.

Original L1 T1/T2 repeated direct full-tree validation prediction each round (109.0232792/624.8279768s fits). The scheduler paused before unstarted T3, letting T2 complete; no attempt was interrupted or repeated. A separate ml_development adapter uses public native cached validation evaluation with training-reference bins, unchanged support/scoring/stopping. Synthetic objective-specific score histories, selected iterations and predictions match the original within1e-10, including partial support; canonical first-update controls passed. Original accepted source fingerprints remain intact. This is an execution optimization, not another candidate or changed method.

## M04.7 cumulative feature experiment

All five fits use January-August training (1,533,290 h1 rows), fixed ML02 T3/749, September-October validation (385,032 common rows), no validation stopping or per-feature retuning.

| Set | Fields | MAE | Fit seconds | Native peak RSS bytes |
|---|---:|---:|---:|---:|
| F01 calendar/geography | 10 | 5.11667928 | 35.5983362 | 903077888 |
| F02 adds exact lags | 20 | 3.74678542 | 52.3263697 | 1189834752 |
| F03 adds rolling/missingness | 48 | 3.72240690 | 62.0218152 | 2093256704 |
| F04 adds geographical history | 62 | **3.64531721** | 82.2965934 | 2559287296 |
| F05 adds causal seasonal summary | 64 | 3.64716529 | 83.9845418 | 2630098944 |

F04 is selected by the predefined minimum-MAE/smallest-ID tie rule and shared across all point families/horizons and quantiles. F05 worsened MAE by0.00184808. F04 improves on F03 by0.07708969 (2.07096%); RMSE11.15522822, WAPE ratio0.16201939, MASE0.72331854, signed error-0.60490359. Exact absolute/relative successive changes, dimensions, model bytes, secondary metrics, coverage and runtimes are retained in ablation-selection-v1/ablation.csv. This cumulative experiment does not identify causal effects or independently optimize each family.

## Interpretability and clipping

Development D2 Ridge coefficients retain standardized/original numerical units, categorical levels, imputation and intercept context. Final Ridge coefficients are exported without another fit in M04.8. ML02 gain ranks rolling_mean_168, rolling_mean_3, target_hour, rolling_mean_24, lag_origin_0 and lag_origin_167 highest. Gain can favor correlated/repeated split features and is not causal evidence.

Permutation uses20,000 deterministic evenly spaced validation keys, seed42, one shuffle per family, all coupled fields moving together. Lag-missing indicators move with their F02 sources. Fixed coding commutes with raw-group permutation while keys remain external. Sample baseline MAE3.63317701; F01/F02/F03/F04 shuffles increase MAE by0.95197360/24.58461346/7.59945717/0.24233489. The sample population keys/zone/target/activity counts are retained. Dependence, correlations and implausible combinations limit interpretation; importance prompted no feature search or reselection. No SHAP.

At h1, Ridge clips87,808/385,032 rows (22.8054%), L1 clips9,225 (2.3959%), Poisson clips0. Ridge total/max negative magnitude92,153.2723/24.83295; L1 270.9692/7.57784 pickups/hour. All three have100% native/final coverage and no fallback. Ridge clipping rates by training activity zero/(0,1]/(1,10]/>10 are48.1102%/40.4111%/16.1195%/2.0210%; L1 rates0%/4.6194%/1.4693%/0.1572%; Poisson0% throughout. These diagnostics do not replace the approved constrained-MAE selection rule. All horizons' magnitudes, counts, denominators and strata are retained in final-validation-v1/clipping.parquet and the fit ledger. Raw predictions remain unrounded and available.

## U01 uncertainty evidence

Three inherited T3/749/F04 h1 quantile fits completed in105.9783675/82.6089130/78.0390538s; maximum native peak RSS2,565,091,328 bytes. No additional tuning/calibration. All385,032 validation triples are available. Raw crossings10,546 (2.738993%); final ordered intervals have no crossing. Independent nonnegative clipping precedes ascending finite-triple rearrangement. Raw/constrained/final values, crossing magnitudes and individual availability are retained.

| Training activity | Rows | Empirical coverage | Mean width |
|---|---:|---:|---:|
| zero | 4392 | 1.000000 | approximately0 |
| (0,1] | 153720 | 0.923979 | 1.216608 |
| (1,10] | 134688 | 0.848650 | 5.176958 |
| >10 | 92232 | 0.814294 | 44.17942 |
| pooled | 385032 | **0.872221** | **12.879571** |

Mean final pinball1.19138210. Raw q0.1/q0.5/q0.9 pinball approximately0.859956/1.828768/0.886970; final0.858402/1.828804/0.886941. Raw negative counts5746/8935/1329. Full precise per-quantile/zone/borough/activity and macro metrics are in uncertainty-validation-v1/metrics.parquet. Nominal80% is not an empirical coverage guarantee. Validation was used for feature selection, so these are exposed diagnostics, not independent generalization evidence. Intervals are marginal, not a joint spatial demand distribution.

## Verification checkpoints and scientific limits

M04.6 full Windows regression:304 tests/64.04s/92.04% combined coverage; targeted publication-readback test also passed. M04.7:311 tests/69.40s/93.73%; Ruff lint and all138 files formatting passed. The90% gate is unchanged. Synthetic unit fits are separate network-free verification, not experimental candidates. New Ubuntu/hosted CI and the end-of-phase independent review remain later acceptance work, without external-action authorization here.

Historical limitations remain: timely hourly access is assumed; source coverage is a proxy; autumn ambiguity preserves unavailable labels; only one year informs feature development; November-December was previously exposed; h1-selected configurations/iterations and ML02-led feature selection transfer to other horizons/families without claiming optimality. No predetermined improvement threshold is required. Poisson's development iteration cap remains a reported limitation. The owner confirmed 2026 non-exposure on2026-12-02, not independently established by the implementation engineer. January-March 2026 remains reserved; later use of its forecasting outcomes requires explicit exposed-evidence reclassification.

## M04.8 final validation and selection

All eleven remaining point fits completed; ML02 h1 reuses the F04 ablation artifact. Training remains January-August, with no Experiment A refit. Training rows h1/h3/h6/h24 are 1,533,290/1,532,764/1,531,975/1,527,241. Evaluation rows are 385,032/384,506/383,717/378,983, after the predefined 0/526/1,315/6,049 boundary-key exclusions. All ten point models have 100% native/final coverage and zero fallback on these populations; common and own support coincide here. MASE has fewer scored samples where training scales are undefined (for example 380,640 at h1); null scales are preserved.

| Model | h1 MAE | h3 MAE | h6 MAE | h24 MAE |
|---|---:|---:|---:|---:|
| B00 | 22.499265 | 22.510621 | 22.545879 | 22.610956 |
| B01 | 13.495549 | 13.495564 | 13.490029 | 13.538696 |
| B02 | 5.930819 | 11.798932 | 18.684716 | 6.853682 |
| B03 | 6.832128 | 6.827457 | 6.829703 | 6.853682 |
| B04 | 5.053061 | 5.048132 | 5.050383 | 5.031162 |
| B05, preselected comparator | 4.278308 | 4.272568 | 4.273664 | 4.220759 |
| ML01, Ridge | 4.326373 | 4.890113 | 4.991995 | 4.963536 |
| ML02, L1 | 3.645317 | 4.184573 | 4.280294 | 4.239929 |
| ML03, Poisson | **3.392986** | **3.842309** | **3.998377** | **4.048597** |

ML03 is the h1 validation-selected overall and ML winner. B05 remains the preselected Phase 03 statistical comparator. Poisson's paired MAE improvements versus B05 are 0.885322/0.430259/0.275287/0.172162, or 20.6933%/10.0703%/6.4415%/4.0789%. These are validation comparisons, not independent evidence. Ridge is worse than B05 at all four horizons; L1 is slightly worse at h6/h24. At h1, Poisson has RMSE9.735438, WAPE ratio0.150804, MASE0.823898 and signed error-0.088519. L1's MASE is lower despite its higher pooled MAE; this metric tradeoff does not change the predefined primary criterion. Every family/control and horizon remains reported. final-validation-v1 retains pooled/per-zone/macro MAE/RMSE/WAPE/MASE/signed error on native/final own/common support, coverage, common keys, paired differences against each B00-B06, clipping and final Ridge coefficients.

Frozen fitted configurations: all horizons use F04; Ridge alpha10000 (42/47/48/47 converged LSQR iterations, sparse width361); L1 T3/749 rounds; Poisson T3/1000 rounds. U01 inherits L1 T3/749/F04 at h1. No horizon-based reselection or accuracy threshold was introduced.

## Full resource and fit accounting

All37 Stage B calls completed:18 development,5 ablation,11 point and3 quantile, with zero failed/interrupted experimental attempts. Alongside three Stage A pilots this consumes40/55;15 Stage C refits remain reserved. The intentionally paused scheduler allocated no extra fit and no training population/configuration was reduced. The auditable fit-ledger.json includes task/fold/purpose/configuration, attempted/completed timestamps, resources, convergence/iterations, input/reference/model hashes and artifacts. Failed/interrupted calls would count. Small synthetic verification fits remain separate; the new end-to-end fixture uses15 tiny three-zone/80-hour model fits per fixture invocation, without canonical outcomes or search.

Measured Stage B estimator fitting totals2612.7369574s; summed supervised/import-inclusive per-fit wall3105.6110484s (not elapsed project duration). Maximum native lifetime peak RSS5,836,312,576 bytes (h3 Ridge); maximum supervised sampled worker RSS5,721,550,848. Each full fit stayed below3600s and8GiB soft stop; preflight enforced4GiB available system RAM. Maximum recorded preparation24.0043281s. Shared retained feature cache259,599,951 bytes. Sampled50ms peak/residual DuckDB spill was zero; transient sampling limitations remain. DuckDB's4GB limit is not a process cap. No GPU/cloud/paid resources or dependency/lock changes.

## Inference and immutable freeze contracts

Library interfaces load_model, inference_features, predict, predict_quantiles, load_freeze and frozen_model support later API integration without a server. Loaders validate bundle hashes, current source identities and dependencies, ordered feature/category contracts, horizon, geography and original reference digest. A reference override must match that digest. The historical view preserves the exact UTC grid and required672-position window; a prefix is sliced before feature construction. Missing historical values remain missing. Completed-hour and parameter availability are enforced. Frozen-model inference additionally enforces logical selection availability at2025-11-01 04:00Z; actual December publication time is recorded separately. Direct model loading supports explicit diagnostic replays under fitting-time availability; callers wanting selected-model availability use frozen_model.

CLI examples (the prediction example is a future authorized use, not a Stage B historical-comparison execution):

```powershell
.venv/Scripts/flowcast.exe ml-validate --freeze data/processed/phase04-stage-b-v1/experiment-freeze-v1 --reference data/raw/taxi_zone_lookup.csv
.venv/Scripts/flowcast.exe ml-predict --freeze data/processed/phase04-stage-b-v1/experiment-freeze-v1 --model ML03 --horizon 1 --history <canonical-bounded-history.parquet> --reference data/raw/taxi_zone_lookup.csv --origin <UTC-hour> --issued-at <UTC-hour-completion> --destination <new-publication>
```

Inference publishes raw/constrained/status/clipping fields and model/freeze/history/reference identities, with a completion manifest last. U01 additionally preserves independent constrained quantiles, ordered final quantiles, complete-triple failures, crossing and interval bounds. Prediction generation joins no scoring labels. Existing native LightGBM text and Ridge NPZ/JSON bundles passed round-trip prediction checks at every experimental fit; later immutable freeze references bind their original manifests/transforms without copying/retraining or editing earlier publications. All final model bundles are validated again through the CLI; synthetic tests exercise actual prediction/publication and corruption rejection. No November-December canonical ML predictions are generated for this verification.

The immutable experiment-freeze-v1 configuration binds15 fitted bundles, ordered features, transformations, selected configurations/iterations, all selection evidence, logical/actual publication times, postprocessing, statistics/scales/configurations, source identities, lock/dependencies and input provenance. Experiment A remains January-August fit with no refit and exposed November-December comparison. B remains fixed-configuration full-2025 refit and reserved January-March 2026 evaluation, first h-1 boundary exclusions, late-2025 context, training-only transforms/scales and causal state updates without fitted-parameter updates. No B selection/stopping/calibration. A/B MASE scales are separate. New acquired hashes belong to a future run/input manifest, never a mutation of the model freeze. Acquisition/schema/target changes stay under the accepted M04.9 gate.

## Debt and remaining authorization

TD-13/TD-15 use the existing versioned exact-plus-CRLF-normalized identity and mandatory reference-digest override. Original byte evidence, Phase 03 fingerprints and manifests remain unchanged; legacy limitations are not silently bypassed. TD-14 remains deferred at SES alpha1. No new material architectural/methodological decision required another ADR; implementation details and selections instantiate ADRs 016-019. New Ubuntu/hosted CI and the end-of-phase independent review remain unverified. No material implementation/resource blocker was found. Stage B completion does not authorize M04.9, acquisition, full-2025 refits, final comparisons, cleanup, push or merge.

## Final verification and immutable identities

The final Windows full suite passed **315 tests in90.52s**, **93.83% combined statement/branch coverage**, unchanged90% gate. Ruff lint and formatting passed (142 files). No production source changed afterward. Command: COVERAGE_FILE=data/tmp/.coverage-stage-b-final, .venv/Scripts/python.exe -B -m pytest --basetemp=data/tmp/stage-b-final-01 -o cache_dir=data/tmp/stage-b-cache-final --cov=flowcast --cov-report=term:skip-covered. Test log: data/tmp/stage-b-final-tests.txt. Targeted tests initially caught/fixed a pandas mode-column collision in ranking and schema-validation ordering before canonical publication; the retry passed4 tests in21.24s. Tests cover registry/tie/iteration/ablation/ledger rules, fold isolation, uncertainty arithmetic/failure triples, source/artifact/reference corruption, historical context/future perturbation, DST prefix ambiguity, training/inference equivalence and publication readback. Synthetic estimator fits remain separately described verification.

All37 experimental serialization round-trip checks recorded maximum absolute prediction difference **0.0**. Real ml-validate loaded all 15 frozen bundles successfully, reading no forecasting outcomes. Hash-only protected-publication verification matched all 108 Phase 02 and 120 Phase 03 test artifact hashes, preserving their manifests. Evidence: data/tmp/stage-b-protected-integrity.json. Earlier scratch verification assumed a manifest for report-only Phase 03-validation; the corrected scope used the actual canonical/test completion manifests and passed. No evaluation rerun occurred.

| Identity | SHA-256 |
|---|---|
| Freeze configuration.json | `2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217` |
| Freeze manifest.json | `157210d9de421a89d2bb4616a67b4610f4a21d34bdf06efc94a42205d7a607c4` |
| Fit ledger and frozen snapshot | `d77dfb2437e2d13d6de5c01019b4767536872002e1d6dcc4af7c85bdf16e96b8` |
| Final validation manifest | `2d2f0013093de71fe57f8030f58fbc2aa04a933a24b43916ca6cc86bf777c1eb` |

Freeze publication completed **2026-12-02T15:16:48.898276Z**. It records exact working-file identities with parent revision/dirty-state provenance; the final local milestone commit records the implemented sources. Later documentation/commit changes do not pretend training happened on that future commit. Milestone history: 690f47c (M04.6), 25d9752 (M04.7), followed by this M04.8 source/test/report commit.

The [Stage B retention inventory](../plans/phase-04-stage-b-storage-retention.md) records **705,571,518 bytes** retained Stage B output, including259,599,951 shared-cache bytes, and workspace4,538,414,710 bytes before inventory/report/Git growth. No active spill remained. New proposed disposable fixture/cache roots total30,144,639 bytes; earlier209,874,025-byte proposals remain untouched. Exact paths, classifications, regeneration and required future approval are recorded. No data/model/environment/Git cleanup occurred; recovered space0. The final implementation is ready for M04.9-M04.10 once separately authorized, without new model/feature/uncertainty choices. Later hosted CI/independent review and real generalization outcomes remain unverified.
