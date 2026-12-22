# FlowCast statistical forecasting specification

Version 0.1. This document specifies the statistical baselines used in the frozen 2025 benchmark (verification record dated 2026-12-02).

## 1. Objective and information assumptions

The task is forecasting recorded Yellow Taxi pickups per mapped zone and future hour. These are observed fulfilled trips, not latent passenger demand. The primary target is the unreconciled baseline under ADR 002 across all 263 mapped zones, including inactive zones and Newark Airport.

An hourly timestamp marks the start of interval `[t, t + 1 hour)`. Forecast origin `o` marks the latest completed observation hour, so logical issuance is `o + 1 hour`. Horizon `h` targets `t = o + h hours` for `h` in `{1, 3, 6, 24}` elapsed UTC hours, with `h = 1` primary. A completed hour may still have an unavailable count; no input later than `o` is allowed.

These runs assume completed hourly observations arrive promptly after the hour ends. Monthly TLC publication doesn't prove real-time hourly availability, so this is a retrospective simulation under that assumption. `R3` also relies on retrospective monthly reconciliation, whose operational availability is unproven. Note too that full-year 2025 exploratory analysis looked at November and December, so those months are held out from model selection rather than claimed to have been totally unseen.

## 2. Canonical input contract

Inputs come from `data/processed/phase02-remediation-2025-v1`, kept unchanged. Loaders require `manifest.json` as the completion marker, manifest version 1, coverage policy `adr-010-citywide-positive`, timezone `America/New_York`, the requested policy, and all twelve 2025 months. Build explicit paths `<root>/<policy>/<YYYY-MM>/utc.parquet` rather than globbing across policies, local grids, or audits.

Logical columns are `timestamp_utc` (UTC microseconds), `timestamp_local` (naive New York label), `zone_id` (int), `pickup_count` (nullable `int64`), Booleans `target_available`, `dst_ambiguous`, and `source_coverage_available`, and string `reconciliation_policy`. Partition nullability can differ physically, so normalize it on concatenation. Available targets are nonnegative integers; unavailable targets are null. UTC ambiguity forces unavailability even when coverage is true.

Validate the file inventory, schemas, policy values, 263-zone reference contract, unique zone/UTC keys, and complete hourly grid (8,760 hours and 2,303,880 rows per policy in 2025, with baseline and `R3` keys and masks aligned). Source partitions follow local months rather than UTC months, so read across partition boundaries when constructing lags.

Never replace unavailable observations with zero, never compress missing rows before computing lags, and never split the combined autumn DST count across its two UTC hours. Calendar features read `timestamp_local` (weekday Monday = 0 to Sunday = 6; hour 0 to 23); elapsed lags use UTC. Join `zone_id` to `LocationID` in the lookup referenced by the manifest's path and SHA-256 for `Borough`, `Zone`, and `service_zone` (keeping literal `N/A`). Record manifest and consumed artifact hashes in provenance; the forecasting loader never rebuilds raw inputs.

## 3. Splits, origins, and fitting

Target-time splits use half-open `America/New_York` boundaries converted to UTC:

| Split | Local bounds | UTC bounds |
|---|---|---|
| Training | 2025-01-01 00:00 to 2025-09-01 00:00 | 2025-01-01 05:00Z to 2025-09-01 04:00Z |
| Validation | 2025-09-01 00:00 to 2025-11-01 00:00 | 2025-09-01 04:00Z to 2025-11-01 04:00Z |
| Test | 2025-11-01 00:00 to 2026-01-01 00:00 | 2025-11-01 04:00Z to 2026-01-01 05:00Z |

Membership is assigned by target timestamp, not origin. Training fits statistics; default scored schedules cover validation and test. Every eligible hourly rolling origin is evaluated across all horizons and zones on shared scheduled keys independent of model success or input policy. Keys with unavailable targets remain in prediction files and are excluded from metric denominators with explicit counts.

Training-fitted statistics see only available January–August observations. Parameters stay fixed during validation while `B06` compares candidate `alpha` values. The model registry, parameters, metrics, support rules, and chosen settings are frozen before test scoring: no test target may fit parameters, pick `alpha`, choose a model, or alter fallbacks. Completed validation and test observations can update causal state and lag history, which is an observation update rather than parameter fitting.

Validation origins start at `validation_start - 1 hour` so all training observations have finished by issuance; test origins start at `test_start - 1 hour` so validation choices are available. That makes the first `h - 1` target hours of each evaluation split structurally ineligible at horizon `h`. Track those boundary exclusions separately. Origins do not have to sit in the same split as their targets.

The initial benchmark does **no final refit** on training plus validation: `B01`, `B05`, and MASE scales remain training-only. Test SES state replays causally through training and validation with the frozen `alpha`, then updates through completed test hours.

## 4. Baseline registry and missing history

Fit each input policy separately on its own training observations. Predictions are nonnegative finite reals, unrounded for scoring. Keep failures visible instead of clipping or hiding them.

| ID | Native prediction at target `t`, origin `o` |
|---|---|
| `B00` | Zero (always available on a scheduled key) |
| `B01` | Arithmetic mean of available training counts for the zone |
| `B02` | Latest available count at or before `o`, searching back to dataset start |
| `B03` | Exact observation at `t - 24 elapsed hours` |
| `B04` | Exact observation at `t - 168 elapsed hours` |
| `B05` | Arithmetic mean of available training counts for the zone and target's local weekday/hour |
| `B06` | Simple exponential smoothing level after assimilating available counts through `o` |

`B02` has no staleness cutoff: record the source timestamp and age, searching across partitions and gaps but never past `o`. `B03` and `B04` require exact timestamps and fall back rather than grabbing the nearest neighbor (for the supported horizons, their lags are always at or before `o`; `B03` at `h24` references `o` itself).

Initialize `B06` with each zone's first available training count. On each later available count `y_s`, update `level = alpha * y_s + (1 - alpha) * previous_level`. Missing hours leave the level alone rather than feeding zero or a fallback into state. A zone with no available training count stays uninitialized and natively unavailable throughout the experiment. The same level predicts all four horizons at a given origin and updates only when a new hour completes.

Evaluate fixed global `alpha` candidates `{0.1, 0.3, 0.5, 0.7, 0.9, 1.0}` causally with training initialization and validation observation updates. Select one global `alpha` by baseline-input validation pooled fallback-assisted `h1` MAE on identical candidate support, breaking ties with the smaller `alpha`. Empty support fails selection explicitly. Reuse that `alpha` for `R3` sensitivity without extra tuning. AutoARIMA, MSTL, Prophet, deep learning, and broad searches are out of scope.

### Fallback resolution

Check native availability first. When `B02`, `B03`, `B04`, or `B06` misses expected history, try training-fitted `B05`, then `B01`, then mark unavailable. When `B05` misses a bucket, try `B01` only. `B01` with no training history stays unavailable; `B00` never falls back. These are direct statistic lookups, not recursive model calls. An all-zero training series is valid and has mean zero.

Never fit fallbacks on validation or test rows. In `R3` sensitivity, fallbacks use `R3` training counts. Unexpected exceptions, nonfinite outputs, and contract violations are recorded as `failed`, not masked by fallback.

Store native prediction, native availability, missing-history reason, fallback flag and ID, final prediction, final availability, and status separately. Report both native and final coverage on all scheduled keys and on target-available keys, with denominators.

## 5. Scoring and comparison support

For available **baseline** target `y_i`, finite prediction `p_i`, error `e_i = p_i - y_i` (positive means overprediction), and `N > 0` scored rows:

| Metric | Formula |
|---|---|
| MAE (primary) | `sum(abs(e_i)) / N` |
| RMSE | `sqrt(sum(e_i ** 2) / N)` |
| WAPE | `sum(abs(e_i)) / sum(y_i)` (ratio; multiply by 100 only when labeled percent) |
| Mean signed error | `sum(e_i) / N` |
| MASE | `sum(abs(e_i) / q_zone(i)) / N` over zones with defined scales |

Compute weekly seasonal scale `q_z` per zone as the mean of `abs(y_s - y_(s-168h))` over baseline training pairs that are both available and exactly 168 elapsed UTC hours apart (never compressed row offsets). This scale stays fixed across horizons, models, and input policies. Zero or empty-pair scales are undefined, WAPE is undefined when actuals sum to zero, and every metric is undefined on empty support. Always return null plus a reason instead of epsilon substitutes or infinity.

Report per-zone and pooled metrics separately by split, horizon, model, and input policy. Pooled WAPE is a ratio of sums, not an average of zone WAPEs. Pooled MASE averages scaled errors over zones with positive training scales and reports the subset's zone and row counts. Macro metrics average defined per-zone values equally, reporting excluded-zone counts and reasons; never label macro RMSE as pooled RMSE. Zero-demand zones still contribute to MAE and RMSE even when their WAPE and MASE are undefined.

The primary all-model comparison for each split and horizon intersects final prediction availability across `B00`–`B06` on target-available scheduled keys. Report native-only scores on their own intersection, and own-support diagnostics separately. Failures never shrink the scheduled population silently, and unresolved implementation failures block acceptance even if an intersection hides them.

Rank models by pooled fallback-assisted validation `h1` MAE on common support, breaking ties by ascending model ID. Report other horizons and metrics without picking a different winner from test. MASE's scale-valid subset must match across compared models, and native scores are never compared directly to fallback-assisted scores as if their supports matched.

## 6. R3 sensitivity

The primary run feeds baseline history and scores against baseline targets. The secondary `R3` run feeds retrospective `R3` history and scores against the **same baseline targets**, keeping input and target policy in separate fields. Run `B00`–`B06` on identical horizons, origins, training windows, fallback rules, and frozen baseline `alpha`, refitting statistics and replaying states on `R3` while keeping baseline MASE scales.

Paired comparisons intersect valid support across both policies and the compared models, separately for native and fallback-assisted modes, reporting support loss and MAE/RMSE changes. Don't claim that different-target scores measure the same task, that `R3` proves physical trip cancellation, or that `R3` inputs were available operationally.

## 7. Package layout

`src/flowcast/forecasting/` holds:

| Module | Responsibility |
|---|---|
| `settings.py` | Immutable run config, registry, horizons, paths, resource and protocol checks |
| `data.py` | Manifest validation, explicit UTC file loading, logical schemas, masks, lookup metadata |
| `protocol.py` | UTC/local split bounds, target assignment, eligible origins, scheduled keys |
| `models.py` | Fit/predict/update contracts, training stats, and `B00`–`B06` (no CLI or file I/O) |
| `backtesting.py` | Causal replay, immutable forecast snapshots, fallback resolution, status capture |
| `metrics.py` | Training scales, support construction, formulas, aggregations |
| `analysis.py` | Zone, calendar, and horizon error/coverage summaries |
| `artifacts.py` | Arrow schemas, immutable publication, hashes, completion marker, provenance |

Models take only training observations and an origin-bounded history/state; scoring targets stay in evaluation orchestration. Frozen fitted statistics and mutable causal state stay separate, and every prediction records its origin so later state updates can't mutate earlier outputs. Forecasting reads preprocessing partitions through explicit paths under its own resource settings.

## 8. Artifact contracts

Timestamps are UTC microseconds unless marked local. Row tables use Parquet; manifests, configs, and small summaries use JSON or CSV.

### Predictions

One row per `(experiment_id, input_policy, model_id, zone_id, origin_utc, horizon_hours)`:

- Identity: `experiment_id`, `input_policy`, `target_policy` (always baseline), `model_id`, `zone_id` (`int32`), `split`, `origin_utc`, `target_timestamp_utc`, `horizon_hours`.
- Values: nullable `float64` `native_prediction` and `prediction`, Booleans `native_prediction_available`, `fallback_used`, and `prediction_available`, nullable `fallback_id` (`B05`/`B01`).
- Status: `prediction_status` (`native`, `fallback`, `unavailable`, or `failed`), nullable `native_unavailable_reason`, nullable `failure_code`.
- History: nullable `history_timestamp_utc` and `history_age_hours` describing native history only (`B00`, `B01`, and `B05` leave them null).

`native` means native and final values match with no fallback; `fallback` means native was unavailable and final came from `B05` or `B01`; `unavailable` and `failed` require null final predictions. Failures never masquerade as fallback successes.

### Evaluation rows and support

Evaluation rows add nullable `int64` `actual`, target flags, local target label, signed/absolute/squared errors, `mase_scale`, native/final/common-support flags, and exclusion reasons. Support membership is saved by scheduled key, model/policy, and scoring mode so intersections stay reproducible without duplicating full predictions for every metric.

Metric summaries record run, split, horizon, model, input/target policy, scoring mode (`native`/`fallback_assisted`), support ID, aggregation (`pooled`/`per_zone`/`macro`), optional zone, metric, nullable value, undefined reason, numerator/denominator where applicable, and sample/zone counts. Coverage summaries track scheduled, target-available, native, fallback, final, failed, and common-support counts; alpha summaries record each candidate and its selection support.

### Publication and provenance

Write to fresh directories under ignored `data/processed/phase03-*`, holding `manifest.json`, frozen `configuration.json`, `predictions/`, `evaluation/`, `metrics/`, `analysis/`, and bounded execution diagnostics. Partition large tables by split and input policy rather than one file per zone or origin. Reserve destinations exclusively and write `manifest.json` last; never overwrite completed runs, and leave failed incomplete directories untouched for inspection.

Record protocol version, selected `alpha` and validation evidence, model registry, split bounds, horizons, masks and support rules, input manifest digest and preprocessing provenance, consumed hashes, code revision and dirty state, package versions, settings, run times, memory measurement method and peaks, artifact schemas and hashes, failures, and limits. Record UTC execution time (user-facing dates use `Europe/Berlin`). Logical repeatability checks exclude volatile timings.

## 9. Resources and verification

Start with Python 3.12 and the existing stack; NumPy may be declared directly when imported directly without shifting locked versions. DuckDB runs with configurable limits (initially 4 GB and 4 threads) and isolated spill under `data/tmp/`; remember DuckDB's limit is not a process-wide memory cap. Fit and replay run sequentially with no nested parallelism, filtering and projecting Parquet without materializing full-year cubes. Measure wall time and peak RSS on a bounded slice before scaling. No paid APIs, cloud compute, or GPU dependencies are used.

The automated suite tests time boundaries, DST transitions, missing vs zero counts, and failure handling on synthetic inputs, while `scripts/verify_forecasting.py` checks retained canonical outputs (see the [reproduction guide](reproduction-guide.md)). Fresh destinations are required for every reproduction so Phase 02 outputs, raw files, lockfiles, and sealed records stay intact.

## 10. Implementation notes and benchmark record

Modules `M03.2`–`M03.9` implement the design above. `Panel` uses dense float arrays with `NaN` for unavailable integer targets alongside Boolean masks, while Parquet keeps nullable `int64`. `sensitivity.py` handles paired-policy comparisons, and `resources.py` samples process RSS using the standard library.

`forecast --configuration <selection-directory>/frozen-configuration.json --destination <new-path> [--split validation|test]` verifies selection evidence and recorded forecasting source hashes. Prediction and evaluation files are split by `(split, policy, model, horizon)`. `artifacts.py` defines the exact Arrow schemas; full metrics are Parquet, pooled/coverage/calendar summaries are CSV, and per-zone summaries are Parquet.

Validation report 008 and sensitivity report 009 record the early findings. `alpha = 1.0` and `B05` were frozen before scoring the late-2025 test split. The [final benchmark report](research/010-phase03-final-benchmark.md) documents the run, its verification, and the 2026-12-02 acceptance record. Persistence (`B02`/`B06`) beat `B05` on one-hour test error, and the benchmark kept the preselected baseline and methodology intact.
