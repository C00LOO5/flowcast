# FlowCast machine learning forecasting specification

Version 1.0, 2026-12-02 (`Europe/Berlin`).

This document specifies the completed Phase 04 machine learning experiments. It extends the [Phase 03 specification](forecasting-specification.md) without altering its publications. See ADRs [016](architecture-decisions.md#adr-016), [017](architecture-decisions.md#adr-017), [018](architecture-decisions.md#adr-018), and [019](architecture-decisions.md#adr-019) for the main design choices.

For execution records, verification, and the later reporting supplement, see the [execution plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-04.md), [independent review](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/018-phase04-independent-review.md), [validation macro pinball supplement](research/019-phase04-validation-uncertainty-supplement.md), and [closure record](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/020-phase04-formal-acceptance.md). The experimental fit ledger closed at 55/55 fits. `TD-13` and `TD-15` remain scoped as documented; `TD-14` and `TD-16` remain deferred.

## 1. Objective, architecture, and information boundary

The models forecast nonnegative recorded Yellow Taxi pickups per zone-hour across all 263 mapped zones (including inactive zones and Newark Airport). Recorded pickups measure fulfilled trips, not latent demand. Both inputs and targets use the unreconciled baseline policy; extending to `R3` would need a separate protocol and approval.

Global estimators train jointly across all zones, with one model per elapsed UTC horizon `H = {1, 3, 6, 24}` (`h1` is primary). Timestamp `t` labels interval `[t, t + 1h)`, origin `o` is the latest completed observation hour, logical issuance is `o + 1h`, and the target is `t = o + h`. Under the retrospective timely-observation assumption, observations with labels `s <= o` are visible and nothing later is. Completed hours can still have unavailable counts, and monthly TLC publication doesn't prove real-time hourly access.

One shared causal feature builder generates the same origin-bounded features for offline training and inference. It accepts ordered UTC observations and masks, immutable zone metadata, `o`, and `h`, with no access to future labels (target calendar labels are deterministic and allowed). Label joins live in dataset and evaluation orchestration, and fitted preprocessing stays separate from causally updated observation history.

ML code lives in small focused modules under `src/flowcast/forecasting/`, reusing existing metrics, calendars, geographical validation, baseline calculations, hashing, and publication helpers. Because the Phase 03 loader and protocol are specific to 2025, Phase 04 adds versioned interfaces instead of changing legacy defaults. There is no feature store, distributed training setup, or external experiment tracker.

## 2. Temporal protocol (`phase04-v1`)

All date boundaries are half-open `America/New_York` midnights converted to UTC (never the host timezone). Split assignment uses the target timestamp across all zones together.

| Stage | Fitting target interval | Evaluation target interval | Evaluation UTC bounds | Earliest origin |
|---|---|---|---|---|
| `D1` development fold | `[2025-01-01, 2025-06-01)` | `[2025-06-01, 2025-07-01)` | `[2025-06-01 04:00Z, 2025-07-01 04:00Z)` | `2025-06-01 03:00Z` |
| `D2` development fold | `[2025-01-01, 2025-07-01)` | `[2025-07-01, 2025-08-01)` | `[2025-07-01 04:00Z, 2025-08-01 04:00Z)` | `2025-07-01 03:00Z` |
| `A` final validation | `[2025-01-01, 2025-09-01)` | `[2025-09-01, 2025-11-01)` | `[2025-09-01 04:00Z, 2025-11-01 04:00Z)` | `2025-09-01 03:00Z` |
| `A` historical comparison | Same Jan–Aug fit (no refit) | `[2025-11-01, 2026-01-01)` | `[2025-11-01 04:00Z, 2026-01-01 05:00Z)` | `2025-11-01 03:00Z` |
| `B` generalization | `[2025-01-01, 2026-01-01)` | `[2026-01-01, 2026-04-01)` | `[2026-01-01 05:00Z, 2026-04-01 04:00Z)` | `2026-01-01 04:00Z` |

Training always starts at `2025-01-01 05:00Z`, and each fit cutoff equals the exclusive end of its fitting interval (the last fitting target completes right at the cutoff). For an evaluation starting at `S`, eligible origins satisfy `o >= S - 1h` and targets satisfy `t >= S + (h - 1)h`, which excludes the first 0, 2, 5, and 23 target hours at `h1`, `h3`, `h6`, and `h24` (0, 526, 1,315, and 6,049 zone-target keys per model, reported separately). `D1` and `D2` run `h1` tuning only.

Training rows need a target inside the fitting interval, an available target, and an origin present on the grid. At the start of January 2025, `h` leading target hours (`263 * h` potential keys) have no origin on the grid and are excluded separately from unavailable labels. No full 672-hour warm-up is required: partial history is encoded explicitly so sparse zones and early months aren't dropped. All UTC grid rows stay intact before computing lags or windows, with no random splits or shuffled cross-validation.

Each fold fits imputation, scaling, category mappings, and estimators on its own training rows only. Fixed reference zone IDs and calendar vocabularies aren't target-derived, and no evaluation target can shape transforms, activity bins, or eligibility. Unavailable labels are skipped during fitting rather than turned into zero. Historical training features still use only the history available at their own origin; during evaluation, completed observations update causal state without refitting parameters.

### Experiment A: exposed historical comparison

Experiment A keeps the January–August fit, September–October validation selection, and November–December comparison with no final refit. Because November–December 2025 was explored in Phase 01 and scored in Phase 03, it is labeled as exposed historical evaluation rather than an untouched test set. New Phase 04 choices, ablations, and uncertainty rules were still frozen before generating its scores. Internal artifact keys may keep the label `test` for compatibility.

### Experiment B: reserved Q1 2026 evaluation

On 2026-12-02, Q1 2026 was held out for prospective evaluation based on the author's reported lack of prior examination of the data and forecasting outcomes; that non-exposure was not independently verified. Configuration, features, selection rules, and evaluation metrics were frozen before downloading, inspecting, or scoring the Q1 2026 files. Schema and integrity checks during serial download did not trigger model edits.

Using the frozen hyperparameters and iteration counts, Experiment B refit all three point families at all four horizons and `U01`'s three `h1` quantiles on eligible full-2025 rows. It also refit `B01` and `B05` summaries and replayed `B06` on the full-2025 scope, keeping `alpha = 1.0` and `B05` as the preselected comparator. Experiment B computed its own baseline training-only exact-168h MASE scales from full 2025 (Experiment A kept separate January–August scales).

Forecasts read late-2025 context where needed and updated state with 2026 observations only as they became causally available. Parameters, imputation, scaling, category maps, and iteration counts never changed, with no early stopping, feature selection, or interval calibration on Q1 outcomes. Any future work informed by Experiment B must treat Q1 2026 as exposed evidence. Neither experiment proves live hourly data availability or multi-year generalization.

## 3. Feature registry (`phase04-features-v1`)

Let `y_z(s)` be the baseline count when available and missing otherwise, with all offsets in elapsed UTC hours. For a finite set `V`, `mean(V)` and population standard deviation `std0(V)` use available members (both missing if `V` is empty; `std0 = 0` for a singleton), and `n(V)` counts available members. Missing entries never become zeros. Float features use `float32` where precision checks pass, with `float64` accumulators. The maximum lookback window is 672 UTC grid hours ending at `o`: `[o - 671h, o]`. Training uses only the history actually present and never assumes 2024 data.

| Name(s) | Type / units | Formula and source time | Lookback from `o` | Missing rule / fit scope | Family |
|---|---|---|---|---|---|
| `target_hour`, `target_weekday` | `int8` categorical (0–23 / Mon=0–6) | Local hour/weekday of `t = o + h` | 0 (deterministic) | Never missing; fixed vocabularies | F01 |
| `target_weekend` | bool | `weekday(t) >= 5` | 0 | Never missing; no fit | F01 |
| `hour_sin`, `hour_cos` | `float32` | `sin/cos(2 * pi * target_hour / 24)` | 0 | Never missing; no fit | F01 |
| `weekday_sin`, `weekday_cos` | `float32` | `sin/cos(2 * pi * target_weekday / 7)` | 0 | Never missing; no fit | F01 |
| `zone_id` | `int32` categorical | Original mapped zone ID | 0 | Fixed reference universe; no target fit | F01 |
| `borough`, `service_zone` | string categorical | Lookup metadata by zone ID, keeping literal `N/A` | 0 | Incompatible reference fails; mapping fitted on train | F01 |
| `lag_origin_k`, `k in {0,1,2,3,5,23,47,167}` | `float32`, pickups/h | `y_z(o - kh)` | `k` hours | Missing if unavailable or outside grid; no fit | F02 |
| `seasonal_lag_d`, `d in {24,168}` | `float32`, pickups/h | `y_z(t - dh)` (`t - dh <= o` asserted) | `d - h` hours (max 167) | Exact timestamp only; no fit | F02 |
| `rolling_mean_w`, `rolling_std_w`, `w in {3,6,24,168}` | `float32`, pickups/h | `mean`/`std0` over available `y_z(s)`, `s in [o-(w-1)h, o]` | `w - 1` hours | Missing if no available values; no fit | F03 |
| `rolling_n_w`, `w in {3,6,24,168}` | `int16`, hours | Count of available values in that window | `w - 1` hours | Outside grid counts unobserved; no fit | F03 |
| `rolling_fraction_w`, `w in {3,6,24,168}` | `float32` | `rolling_n_w / w` | `w - 1` hours | Always defined; no fit | F03 |
| `lag_missing_k`, `seasonal_missing_d` | bool | Missing flag for every F02 lag | Same as lag | True if unavailable or outside grid; no fit | F03 |
| `observation_age_hours` | nullable `int16`, hours | `o - max{s <= o: y_z(s) available}` in `[o-671h, o]` | 671 hours | Missing if no available value; no fit | F03 |
| `no_observation_672` | bool | No available `y_z(s)` in `[o-671h, o]` | 671 hours | Always defined; separates missing age from age 0 | F03 |
| `geo_g_lag_k`, `g in {borough,city}`, `k in {0,23,167}` | `float32`, pickups/h | `G_g(o - kh)` (sum over all mapped zones or matching borough) | `k` hours | Available only if all constituent zones are available at `s`; no fit | F04 |
| `geo_g_mean_w`, `g in {borough,city}`, `w in {24,168}` | `float32`, pickups/h | Mean available `G_g(s)` over `[o-(w-1)h, o]` | `w - 1` hours | Missing if empty; no fit | F04 |
| `geo_g_n_w`, same `g`, `w` | `int16`, hours | Complete aggregate hour count in window | `w - 1` hours | Zero means none complete; no fit | F04 |
| `seasonal_four_week_mean` | `float32`, pickups/h | Mean available `y_z(t - 168*j hours)`, `j in {1,2,3,4}` | `672 - h` hours (max 671) | Missing if none available; no fit | F05 |
| `seasonal_four_week_n` | `int8` | Count of available weekly references (0–4) | Same | 0–4; no fit | F05 |

`F05` uses exact elapsed weekly offsets `t - 168 * j` hours independent of `h`, not same-local-hour matching across DST, so its longest lookback is `672 - h` (671 at `h1`). Borough aggregates keep literal `N/A` groups and Newark Airport; a past aggregate can include the zone's own past count, which is causal though correlated. Missingness follows processed target availability rather than retrospective audit flags.

### Estimator-specific preprocessing

- Ridge (`ML01`) one-hot encodes `zone_id`, `borough`, `service_zone`, `target_hour`, and `target_weekday` as sparse indicators using fixed calendar vocabularies and training-observed reference categories. Unknown categories at inference get an all-zero vector and are counted; reference IDs outside the mapped set fail contract checks. Missing numericals fill with training medians (all-missing columns fill with constant `0` in the transformed matrix, not a zero observation), then standardize using training mean and standard deviation (constant columns use scale `1`). The sparse matrix is never centered, Booleans map to `0`/`1`, and `F01`/`F02` gain no hidden missingness columns.
- LightGBM (`ML02`, `ML03`, `U01`) uses stable `int32` category codes fitted on training metadata and fixed calendar vocabularies (unknown categories stay missing). Numerical `NaN`s use native LightGBM missing handling, and real zeros remain data.

Target encodings, future coverage, retrospective `R3` or audit outputs, weather, and holiday features are excluded. Feature builders pass identical-prefix and future-perturbation checks.

## 4. Model registry and bounded search

`B00`–`B06` stay unchanged as statistical comparators (Experiment A reuses frozen `alpha = 1.0`, `B05` selection, January–August summaries and scales, and Phase 03 fallbacks). Phase 03 files are never edited to add ML outputs.

| ID | Estimator | Candidate configurations |
|---|---|---|
| `ML01` | Global Ridge, raw count target | `R01`: `alpha=1`; `R02`: `alpha=100`; `R03`: `alpha=10000` |
| `ML02` | Global LightGBM, `regression_l1` | `T1`: `num_leaves=15, min_data_in_leaf=500, lambda_l2=1`; `T2`: `31, 200, 5`; `T3`: `63, 100, 10` |
| `ML03` | Global LightGBM, `poisson` | Same `T1`/`T2`/`T3` |
| `U01` | Three global `h1` LightGBM quantile models (`alpha={0.1, 0.5, 0.9}`) | Inherit `ML02`'s selected tree config and fixed iteration count (no separate search) |

Ridge uses `fit_intercept=true`, `solver=lsqr`, `tol=1e-5`, `max_iter=2000`, `positive=false`, no target transform, no sample weights, and seed `42` for deterministic diagnostics; convergence failures are rejected.

All LightGBM fits use `boosting_type=gbdt`, `learning_rate=0.05`, `max_depth=-1`, `max_bin=127`, `feature_fraction=1`, `bagging_fraction=1`, `bagging_freq=0`, `lambda_l1=0`, `min_gain_to_split=0`, `min_sum_hessian_in_leaf=0.001`, `cat_l2=10`, `cat_smooth=10`, `max_cat_threshold=32`, `max_cat_to_onehot=4`, `feature_pre_filter=false`, `num_threads=4`, `device_type=cpu`, `deterministic=true`, `force_col_wise=true`, and seeds `42`. `ML03` sets `poisson_max_delta_step=0.7`. Unlisted options keep installed-version defaults, exported before fitting.

### Development selection (`D1`/`D2`, `h1`, `F03`)

All 9 point candidates run on both folds (18 fits). Ridge runs to convergence; trees run up to 1,000 rounds, stopping after 50 rounds without a strictly lower pooled constrained `h1` MAE on the fold's common support (`min_delta=0`), keeping the earliest minimizing iteration (see [LightGBM callback semantics](https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.early_stopping.html)).

Fold support intersects available baseline targets with final availability across all candidates and `B00`–`B06` (fold-fitted with `alpha = 1.0`). Candidates must produce valid values on every target-available fold key before selection succeeds so failures can't hide behind a shrinking intersection. Each family picks the candidate with the lowest total absolute error divided by total row count across both folds (ties break by ascending ID). Each selected tree family fixes `T = ceil(median(best_iteration_D1, best_iteration_D2))` clipped to `[1, 1000]`, reused across all four horizons with no per-horizon search.

### Validation, ablation, and freeze order

1. Fit `ML02`'s selected configuration and `T` on January–August at `h1` for cumulative sets `F01`–`F05` (5 fits, no early stopping on September–October). Pick the lowest pooled final MAE on common support (ties break by smallest ID) as the shared feature set `F*`. (Applying `ML02`-chosen features to all families caps cost and may favor `ML02`, which is disclosed.)
2. Fit `ML01` and `ML03` at `h1` with `F*` and their development-selected settings (2 fits), reusing `ML02`'s matching ablation artifact.
3. Rank `ML01`–`ML03` and `B00`–`B06` by pooled fallback-assisted validation `h1` MAE on common support (ties by ascending ID). Record both overall winner and best ML family while keeping `B05` as the preselected Phase 03 comparator.
4. Fit `U01`'s three quantiles on January–August with `F*`, `ML02`'s config, and `T` (3 fits). Validate without further tuning or calibration.
5. Fit the three ML families at `h3`, `h6`, and `h24` with `F*`, their family config, and `T` (9 fits), with no Experiment A refit.
6. Publish one immutable freeze manifest before scoring Experiment A or Experiment B.

### Fit and iteration budget

| Work | Maximum fits |
|---|---:|
| Resource/compatibility pilots (one Ridge, one L1, one Poisson; <=31 days, <=32 zones, <=100 tree rounds / 200 Ridge iterations) | 3 |
| `D1`/`D2`: 9 point candidates × 2 `h1` folds | 18 |
| `ML02` `h1` `F01`–`F05` validation ablation | 5 |
| `ML01`/`ML03` `h1` final validation | 2 |
| Three point families × remaining 3 horizons | 9 |
| `U01` `h1` quantiles (Experiment A) | 3 |
| Experiment B full-2025 refit (3 families × 4 horizons + 3 `U01` quantiles) | 15 |
| **Total ML training calls (including pilots)** | **55** |

That allows 52 nonpilot fits: up to 38,200 total tree boosting rounds (38 × 1,000 + 2 × 100) and 28,200 configured Ridge iteration ceilings (14 × 2,000 + 1 × 200). Small synthetic unit-test fits don't count toward research candidates. Any failed or aborted research fit still counts against the budget.

## 5. Point predictions, support, and failures

Store `raw_prediction` for `ML01`–`ML03`. If finite, set `native_prediction = max(0, raw_prediction)` and `clipped = (raw_prediction < 0)`. Final equals native, unrounded. Nonfinite raw values, exceptions, and schema errors stay explicit failures (never clip `NaN` or infinity into success; final and native values must be null).

ML models have **no fallback**: missing history goes through fitted imputation or native `NaN` handling, `fallback_used` is always `false`, and `fallback_id` is always `null`. Statistical fallbacks stay unchanged. Metrics (`MAE`, `RMSE`, `WAPE`, `MASE`, signed error `p - y`), null-denominator rules, common-support intersections, and own-support diagnostics match Phase 03.

Point-model common support intersects `B00`–`B06` and `ML01`–`ML03` separately by experiment, horizon, and scoring mode; `U01` never shrinks point-model support. Paired comparisons against `B05` and other baselines report `MAE_control - MAE_model` and relative change when control MAE is positive. Validation-selected winners stay clearly labeled apart from retrospective best-observed A/B models.

## 6. Uncertainty (`U01`) and interpretability

`U01` estimates `q = {0.1, 0.5, 0.9}` at `h1` only, reusing `ML02`'s config, `T`, and `F*` without extra stopping, searches, or calibration.

For residual `u = y - qhat`, pinball loss is `rho_tau(u) = u * (tau - I[u < 0])`. Report per-quantile mean loss and their equal-weight mean on shared three-quantile available-target support. Preserve raw outputs and raw crossing flags (`q0.1 > q0.5` or `q0.5 > q0.9`) plus magnitude `max(q0.1 - q0.5, 0) + max(q0.5 - q0.9, 0)`. For finite triples, clip each value to `>= 0` and sort ascending into `(0.1, 0.5, 0.9)` — a fixed rearrangement rather than outcome-fitted calibration. Any nonfinite member fails the entire triple and interval.

The nominal 80% interval is `[final_q0.1, final_q0.9]`, scored by empirical coverage `mean(I[lower <= actual <= upper])` and mean width `mean(upper - lower)` on identical valid support. Zero width and inclusive endpoints are valid for counts; nominal 80% does not guarantee calibrated coverage. Diagnostics stratify by zone, borough, and training-period mean-activity bins (`zero`, `(0, 1]`, `(1, 10]`, `>10` pickups/hour, plus `no-training-observation`), computed from January–August for A and full 2025 for B.

Interpretability exports cover Ridge coefficients (standardized and original units), LightGBM gain importance, and validation permutation importance for final `ML02` at `h1` (capped at <=20,000 evenly sampled September–October rows, <=5 feature groups keeping each missingness flag paired with its F02 lag, one permutation each, seed `42`). Results are descriptive only, with no SHAP or post-hoc feature selection.

## 7. Input scope and Q1 2026 acquisition

Phase 02 (`phase02-remediation-2025-v1`) and all four Phase 03 publications stay untouched. `phase04-input-scope-v1` lists exact publication roots, local periods, policy `baseline`, reference contract/digest, UTC paths/hashes, timezone, and protocol version, joining 2025 and 2026 without overlap or duplicates.

Official January–March 2026 Yellow Taxi Parquet files from the [TLC trip data page](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) were downloaded serially after the freeze, validated against the same schemas and 263-zone reference lookup (keeping Newark and excluding `264`/`265`), and processed baseline-only into `data/processed/phase04-baseline-2026-q1-v1`. Cross-year features assemble at least the 672 UTC positions ending at each origin from late-2025 partitions plus completed 2026 hours, while keeping full 2025 available for refits, MASE scales, and `B02`'s unbounded search.

## 8. Feature, model, inference, and publication contracts

Dataset keys are `(experiment_id, scope_version, zone_id: int32, origin_utc: timestamp[us, UTC], horizon_hours: int16)`, with checked `target_timestamp_utc` and `split`. Feature tables carry ordered registry columns without labels; labels join separately as nullable `int64` `actual` plus target flags.

Model bundles use `phase04-model-v1`: LightGBM saves native text models (only up to selected `T`, no pickle; see [Booster API](https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.Booster.html)), and Ridge saves NPZ arrays plus JSON transforms, category maps, and feature order (see [scikit-learn persistence notes](https://scikit-learn.org/stable/model_persistence.html)). Loading checks version, schema, hashes, and feature ordering; round-trip verification checks loaded vs in-memory predictions within `atol = rtol = 1e-6`.

Inference functions (`load_model`, `build_features`, `predict`) accept explicit origin-bounded views and features only, never future actuals. `phase04-predictions-v1` adds `raw_prediction`, `clipped`, `constraint_version`, and `model_bundle_sha256`; quantile rows add `quantile` and raw/constrained/rearranged values, while interval rows key the triple, availability, crossings, and bounds. Publications live under fresh ignored `data/processed/phase04-*` directories, exclusively reserved with `manifest.json` written last and never overwritten.

## 9. Source identity, portability, and dependencies

- **TD-13 (`source-identity-v1`):** Original byte fingerprints are preserved. Because line-ending conversion broke the legacy frozen reader during onboarding, `source-identity-v1` stores both raw working-byte SHA-256 and LF-normalized UTF-8 SHA-256 alongside Git revision and dirty status. Exact matches pass; LF-only matches pass visibly as portable matches. Non-line-ending edits require a new freeze.
- **TD-15 (relocated references):** Versioned input loading allows an explicit reference-path override only if the file matches the original reference SHA-256 and snapshot contract, recording both paths.
- **TD-14:** Deferred because `alpha` remained `1.0` (no new alpha search).

Runtime versions locked for Phase 04 on Python `3.12.10`: DuckDB `2.0.1`, NumPy `2.5.5`, pandas `3.1.1`, PyArrow `26.0.1`, Matplotlib `3.11.2`, requests `2.34.2`, scikit-learn `1.9.1`, LightGBM `4.7.0`, and transitive SciPy `1.18.1` (released CPU wheels, no GPU or source-build toolchains). Reference links consulted 2026-12-02: [scikit-learn installation](https://scikit-learn.org/stable/install.html), [scikit-learn PyPI metadata](https://pypi.org/pypi/scikit-learn/json), and [LightGBM PyPI metadata](https://pypi.org/pypi/lightgbm/json).

## 10. Resources and verification

The development host had 16 GB RAM, a Ryzen 7 CPU, and an RTX 5060 Laptop GPU (unused; CPU only, 4 threads, one job at a time). DuckDB started at 4 GB / 4 threads with isolated spill under `data/tmp/`. Planning envelopes set <=10 min per pilot, <=60 min per full fit, <=24 CPU-training hours total, 8 GiB RSS soft stop / 10 GiB abort, >=4 GiB free RAM before launch, <=5 GiB retained derived outputs, and <=5 GiB active spill. No paid APIs, cloud compute, Optuna, MLflow, Ray, XGBoost, deep learning, or SHAP were used.

Verification covers causal fold and issuance boundaries, missing vs zero values, DST and cross-year lags, schema and key checks, serialization round-trips, and failure modes. See the [reproduction guide](reproduction-guide.md) for runnable checks.

## 11. Stage A record

`M04.2`–`M04.5` built `features.py` (64 `F05` fields), `ml_data.py`, `ml_common.py`, `ridge.py`, and `trees.py` without changing preprocessing or Phase 03 modules. Stage A ran three bounded compatibility pilots (leaving 52 of 55 fits), verified native text and Ridge NPZ round-trips, and passed 299 tests at 96.17% coverage without touching 2026 data. See [verification report 014](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/014-phase04-stage-a-verification.md).

## 12. Stage B record and experiment freeze

All 37 Stage B fits finished cleanly (18 development, 5 ablation, 11 remaining point, 3 quantile), bringing the ledger to 40/55 and leaving 15 fits for Stage C refits. See [report 015](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/015-phase04-stage-b-verification.md) and the [storage checkpoint](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-04-stage-b-storage-retention.md).

The immutable freeze at `data/processed/phase04-stage-b-v1/experiment-freeze-v1` binds all 12 point and 3 quantile bundles and transforms (configuration SHA-256 `2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217`; completion manifest SHA-256 `157210d9de421a89d2bb4616a67b4610f4a21d34bdf06efc94a42205d7a607c4`; published `2026-12-02T15:16:48.898276Z`). Selected settings: `F04` for all horizons, Ridge `alpha = 10000`, `ML02` `T3`/749 rounds, `ML03` `T3`/1000 rounds, and `U01` inheriting `ML02` at `h1`. `ML03` won validation `h1` overall; `B05` stayed the preselected statistical comparator.

Shared library entry points are `ml_inference.load_model`, `inference_features`, `predict`, `predict_quantiles`, `load_freeze`, and `frozen_model`; CLI commands are `ml-validate` and `ml-predict`. Frozen readers enforce selection availability (`2025-11-01 04:00Z`) and reference digest matching. Cached development evaluation matched the original per-round scorer within `1e-10`. Stage B closed with 315 passing tests (93.83% combined coverage), clean Ruff, and all 15 bundles passing CLI validation.

## 13. Stage C execution record

Stage C executed the unchanged freeze (`2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217`), downloading Q1 2026 serially after freezing and writing a fresh immutable baseline publication. Experiment A reused January–August models without refitting; Experiment B ran the 15 full-2025 refits plus one full-year statistical summary/scale fit (`alpha = 1.0`, `B05` unchanged). All 55 experimental ML calls finished with zero failures or interruptions.

Stage C added `ml_stage_c_data`, the frozen-task ledger, the bounded Ridge fitter (matching exact sparse encoding within `1e-10`), and typed final publication contracts without modifying earlier modeling modules. Full metrics, clipping and quantile diagnostics, resources, and limitations appear in [report 016](research/016-phase04-final-benchmark.md). Local verification passed 327 tests at 93.00% combined coverage plus Ruff ([report 017](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/017-phase04-local-verification.md)); retention inventory and cleanup follow in the [retention plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-04-storage-retention.md) and the closure record linked at the top.
