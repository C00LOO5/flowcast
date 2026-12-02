# FlowCast forecasting specification

**Version:** 0.1
**Status:** Accepted by the owner after M03.1; autonomous M03.2-M03.10 implementation authorized. Phase 03 and M03.10 are formally accepted on 2026-12-02 following independent review and verified hosted Windows/Ubuntu CI at 088d2c9.

## 1. Objective and information assumptions

Forecast recorded Yellow Taxi pickups per mapped zone and future hour. These are observed fulfilled trips, not latent passenger demand. The primary target is the unreconciled baseline under ADR 002. All 263 mapped zones remain in scope, including inactive zones and Newark Airport.

An hourly timestamp labels the start of interval `[t, t + 1 hour)`. Forecast origin `o` labels the latest completed observation hour; issuance is at its completion, `o + 1 hour`. A horizon `h` forecasts the interval labelled `t = o + h hours`, for `h` in `{1, 3, 6, 24}` elapsed UTC hours. Horizon 1 is primary. A completed hour can still have an unavailable observation. No input later than `o` is admissible.

Assume historical hourly observations become available promptly after completion. TLC monthly publication does not establish operational real-time availability. This is a retrospective forecasting simulation under that assumption. R3 additionally uses retrospective monthly reconciliation; its operational availability is unproven.

The full-year 2025 EDA included November and December. These months are reserved from forecasting model selection, not claimed to have been entirely unseen during exploration.

## 2. Canonical input contract

Use `data/processed/phase02-remediation-2025-v1`, preserving its original contents and provenance. Require `manifest.json` as the completion marker, manifest version 1, coverage policy `adr-010-citywide-positive`, timezone `America/New_York`, requested policy and all twelve expected 2025 periods. Build explicit paths `<root>/<policy>/<YYYY-MM>/utc.parquet` from the requested scope. Do not glob recursively across policies, local grids or audits.

Logical fields are `timestamp_utc` (UTC microsecond timestamp), `timestamp_local` (naive New York label), `zone_id` (integer), `pickup_count` (nullable int64), `target_available`, `dst_ambiguous`, `source_coverage_available` (Booleans), and `reconciliation_policy` (string). Physical partition nullability can differ; preserve logical nullability on concatenation. Counts are nonnegative integers when available. Available targets must be non-null; unavailable targets must be null. UTC ambiguity forces unavailability even when coverage is true.

Validate the requested inventory, schemas, policy values, 263-zone reference contract, unique zone/UTC keys and complete hourly grid. Preserve masks and original identifiers; explicitly order temporal computations by zone and UTC timestamp. The 2025 UTC grid has 8,760 hours and 2,303,880 rows per policy. The baseline and R3 keys/masks must align. Source partitions are local months, not UTC calendar months. Read context across partition boundaries when constructing lags.

Coverage is an operational citywide-positive proxy, not verified reporting completeness. Never replace unavailable observations with zero. Preserve both autumn ambiguous UTC rows; never compress time by dropping missing rows before lags. Do not allocate the combined local fall count to UTC hours. Calendar features use the preserved local label; elapsed lags use UTC. Local weekday is Monday=0 through Sunday=6, and hour is 0 through 23.

Use the manifest's reference path and SHA-256 to identify the lookup. Join `zone_id` to `LocationID` for `Borough`, `Zone` and `service_zone`, preserving literal `N/A`. No polygon geometry is implied. Record canonical manifest and consumed artifact hashes in experiment provenance; the forecasting loader must not reconstruct raw sources. The existing source-derived verifier is an acceptance tool, not a loader.

## 3. Splits, origins and fitting

Half-open target-time periods use New York calendar boundaries converted to UTC:

| Split | Local bounds | UTC bounds |
|---|---|---|
| Training | 2025-01-01 00:00 to 2025-09-01 00:00 | 2025-01-01 05:00Z to 2025-09-01 04:00Z |
| Validation | 2025-09-01 00:00 to 2025-11-01 00:00 | 2025-09-01 04:00Z to 2025-11-01 04:00Z |
| Test | 2025-11-01 00:00 to 2026-01-01 00:00 | 2025-11-01 04:00Z to 2026-01-01 05:00Z |

Assign every sample to a split by target timestamp, not origin. Training is for fitting; the default scored schedules cover validation and test only. Evaluate every hourly rolling origin eligible under the information boundary, for each horizon and zone. Shared scheduled keys are independent of model success and input policy. Retain unavailable-target keys in prediction artifacts; exclude them from score denominators with explicit counts.

Training-fitted statistics use only available January-August observations. Parameters are fixed during validation; B06 candidate alpha values are compared on validation. Freeze the model registry, parameters, metric rules, support and selected configuration before test evaluation. No test target may fit parameters, choose alpha, select models or alter fallbacks. Previously completed validation/test observations may update causal state and history; that is an observation update, not parameter fitting.

Validation origins must be at least `validation_start - 1 hour`, so all training observations used for fitting have completed by issuance. Test origins must be at least `test_start - 1 hour`, so validation-based choices have become available. Consequently the first `h - 1` target hours of each evaluation split are structurally ineligible at horizon `h`. Count these boundary exclusions separately; do not generate forecasts using parameters selected after their origin. No requirement imposes an origin in the same split as its target.

The initial benchmark performs **no final parameter refit** on training plus validation. B01/B05 and MASE scales stay training-only. Test SES state is replayed causally through training and validation with frozen alpha, then updated through completed test hours. A future final-refit experiment needs a separate protocol approved and frozen before viewing its test results.

## 4. Baseline registry and missing history

Fit each input policy separately using its training observations. Predictions are nonnegative finite real values; do not round them for scoring. Preserve failures rather than clipping or concealing them.

| ID | Native prediction at target `t`, origin `o` |
|---|---|
| B00 | Zero, always available on a scheduled key |
| B01 | Arithmetic mean of available training observations for the zone |
| B02 | Latest available observation at or before `o`, searching backward to dataset start |
| B03 | Observation at exactly `t - 24 elapsed hours` |
| B04 | Observation at exactly `t - 168 elapsed hours` |
| B05 | Arithmetic mean of available training observations for zone and target's local weekday/hour |
| B06 | Simple exponential smoothing level after assimilating available observations through `o` |

B02 has no arbitrary staleness cutoff: record the source observation timestamp and age. It may search across partitions and missing hours, but never beyond `o`. B03/B04 do not substitute a different seasonal lag; missing exact history invokes fallback. Their lag timestamps must be at or before origin. For the approved horizons this holds, including B03 at horizon 24, whose reference is origin itself.

For B06 initialize the level with the first available training observation of that zone. Thereafter, for each available observation `y_s`, update `level = alpha * y_s + (1 - alpha) * previous_level`. Missing hours leave state unchanged; do not inject zero or a fallback prediction into state. A zone without any available training observation has no initialized SES model and remains natively unavailable for that experiment; do not initialize it using evaluation-period observations. The same level predicts each horizon at a fixed origin. It updates only when a new observation completes, never with future observations inside a multi-step forecast.

Use the fixed alpha candidates `{0.1, 0.3, 0.5, 0.7, 0.9, 1.0}`. Evaluate each candidate causally with training initialization and validation observation updates. Select one global alpha, not per-zone alpha, by baseline-input validation pooled fallback-assisted MAE at horizon 1 on identical candidate support. Resolve an exact tie by the smaller alpha. Empty support is an explicit selection failure. Validation performance of the selected candidate is selection evidence, not an unbiased final estimate. Reuse this alpha for R3 sensitivity; no additional R3 tuning or broad searches. Record every candidate score and support size. No AutoARIMA, MSTL, Prophet, deep learning or broad statistical searches are in scope.

### Fallback resolution

Compute native availability first. For B02, B03, B04 and B06 with expected missing history, try the training-fitted B05 statistic, then the training-fitted B01 statistic, then return unavailable. B05 with a missing bucket tries B01 only. B01 with no available training observations returns unavailable. B00 requires no fallback. These are direct statistic lookups, not recursive model calls. All-zero training histories are valid fitted histories with mean zero.

Never fit fallback values on validation/test observations. In R3 sensitivity, fallback fits use R3 training observations. Unexpected model exceptions, nonfinite results and contract violations are `failed`, not ordinary missing history; do not mask them with fallback. Persist the failure and report its effect on comparison support.

Record native prediction, native availability, missing-history reason, fallback usage/identity, final prediction, final availability and status separately. Native coverage is available native predictions divided by scheduled keys; final coverage uses final predictions. Report both on all scheduled keys and on keys with available scoring targets, with denominators. Do not overwrite native results with fallback values.

## 5. Scoring and comparison support

Let `y_i` be the available **baseline** target, `p_i` a finite prediction, `e_i = p_i - y_i`, and `N` the number of scored samples on a declared support. Positive signed error means overprediction. For `N > 0`:

| Metric | Formula |
|---|---|
| MAE (primary) | `sum(abs(e_i)) / N` |
| RMSE | `sqrt(sum(e_i ** 2) / N)` |
| WAPE | `sum(abs(e_i)) / sum(y_i)`, a ratio; multiply by 100 only when labelled percent |
| Mean signed forecast error | `sum(e_i) / N` |
| MASE | `sum(abs(e_i) / q_zone(i)) / N` on support whose zones have defined scales |

For each zone, compute `q_z` as mean absolute baseline training difference `abs(y_s - y_(s-168h))`, using only pairs with both endpoints in training, available and exactly 168 elapsed UTC hours apart. This weekly seasonal scale is fixed for all horizons, models and input policies. Do not use compressed valid-row positions. A scale with no valid pairs or value zero is undefined, including constant-series cases. WAPE is undefined when the actual sum is zero. Every metric is undefined on empty support. Use null plus a reason, never epsilon corrections or infinity substitutes.

Report per-zone metrics and pooled metrics separately by split, horizon, model and input policy. Pooled MAE/RMSE/signed error aggregate sample errors; pooled WAPE is the ratio of global sums, not the mean of zone WAPEs. Pooled MASE averages scaled sample errors only across zones with defined positive training scales; report that subset's zone/sample counts. Macro MAE/RMSE/signed error average defined per-zone metrics equally; macro WAPE/MASE average only defined zone values, with counts and excluded-zone reasons. Do not relabel macro RMSE as pooled RMSE. Report MAE/RMSE for zero-demand zones even when their WAPE/MASE are undefined.

Base support is scheduled keys with available baseline scoring targets. For each split/horizon, the primary all-model comparison uses the intersection of final prediction availability across B00-B06. Report native-only results on the analogous native intersection, separately from fallback-assisted results. Also report each model's own-support diagnostics with explicit labels; these cannot determine the primary ranking. Model failures never redefine the scheduled population silently. Publish support membership and exclusion reasons, coverage before intersection, and the number lost to the intersection. Empty common support yields no ranking. Any unresolved implementation failure blocks final benchmark acceptance even if an intersection could hide it.

Rank by pooled fallback-assisted validation MAE at horizon 1 on common support. Break exact model-score ties by ascending model ID. Report the other horizons and metrics without selecting a separate winner from test. MASE's scale-valid subset must be identical across compared models. Never compare native scores directly with fallback-assisted scores as if their supports were equal.

## 6. R3 sensitivity

Primary: baseline historical inputs scored against baseline targets. Secondary: retrospective R3 historical inputs scored against the **same baseline targets**. Keep input policy and target policy as separate fields. Include B00-B06 with identical horizons, origin schedules, training windows, fallback rules and frozen baseline-selected alpha. Refit training statistics and replay observation states using the selected input policy; keep baseline MASE scales.

Use identical evaluation keys. For each reported paired comparison, intersect valid support across both policies and the compared models, separately for native and fallback-assisted results. Report support loss and MAE/RMSE changes by model/horizon, with limited zone/error summaries. Do not claim different-target scores measure the same task, that R3 establishes physical trip occurrence, or that R3 inputs were available operationally. Avoid additional parameter searches or large auxiliary artifacts.

## 7. Package architecture and interfaces

Planned package `src/flowcast/forecasting/`:

| Module | Responsibility |
|---|---|
| `settings.py` | Immutable run configuration, registry/horizons, paths, resource and protocol validation |
| `data.py` | Completion manifest, explicit UTC files, logical contracts, masks and reference metadata |
| `protocol.py` | UTC/local split boundaries, target assignment, eligible origins and scheduled keys |
| `models.py` | Fit/predict/update contracts, training statistics and B00-B06; no CLI/file access |
| `backtesting.py` | Causal replay, immutable forecast snapshots, fallback resolution and status capture |
| `metrics.py` | Training scales, support construction, formulas and aggregations |
| `analysis.py` | Zone/calendar/horizon error and coverage summaries |
| `artifacts.py` | Schemas, immutable publication, hashes, completion marker and provenance |

Keep model inputs explicit: training observations and an origin-bounded history/state; models must not receive unrestricted future scoring targets. Keep scoring targets in evaluation orchestration. A model exposes fit, predict and (when applicable) observation-update behavior; avoid a generic framework beyond these concrete needs. Frozen fitted statistics and mutable causal state are distinct. Every prediction records its origin so state snapshots cannot change earlier forecasts.

Reuse checkout-relative paths, logging, `file_digest`, reference contracts and managed connection patterns where useful. The existing preprocessing connection helper accepts preprocessing-specific settings and creates temporary directories; do not refactor it speculatively. A small forecasting-specific resource context is acceptable if directly needed. No preprocessing changes or raw-source orchestration belong in this phase.

## 8. Artifact contracts

All timestamps below are UTC microsecond timestamps unless explicitly local. Use Parquet for row artifacts, JSON for manifests/configuration and small tabular summaries as appropriate. Physical schemas must be tested at implementation milestones before publication.

### Predictions

One row per `(experiment_id, input_policy, model_id, zone_id, origin_utc, horizon_hours)`; target time is derived and checked. Fields:

- Identity: `experiment_id`, `input_policy`, `target_policy` (always baseline), `model_id`, `zone_id` (int32), `split`, `origin_utc`, `target_timestamp_utc`, `horizon_hours` (integer).
- Predictions: `native_prediction` and `prediction` (nullable float64), `native_prediction_available`, `fallback_used`, `fallback_id` (nullable B05/B01), `prediction_available` (Booleans).
- Status: `prediction_status` (`native`, `fallback`, `unavailable`, `failed`), `native_unavailable_reason`, `failure_code` (nullable strings). Keep bounded diagnostic details separately when needed.
- History: `history_timestamp_utc` (nullable, persistence/seasonal source or latest SES assimilation), `history_age_hours` (nullable integer, origin minus that timestamp in elapsed hours). These fields describe native history, not fallback fit data; B00/B01/B05 leave them null.

`native` means both predictions agree, no fallback; `fallback` means native unavailable and final available with B05/B01 identity; `unavailable`/`failed` require null final prediction. Native and final availability must agree with finite, nonnegative values. Fallback identity is null unless used. Failures are not fallback-assisted successes.

### Evaluation rows and support

Evaluation rows retain the prediction key and fields plus `actual` (nullable int64 baseline target), target availability/coverage/DST flags, target local label, signed/absolute/squared errors (nullable float64), `mase_scale` (nullable float64), native/final/common-support Booleans and exclusion reasons. Errors exist only for available targets and the corresponding valid prediction. Separate native errors or an explicit scoring-mode field distinguish native scoring from final scoring. Persist support membership by scheduled key, model/policy and scoring mode so intersections are reproducible; do not duplicate full predictions for every metric.

Metric summaries identify run, split, horizon, model, input/target policy, scoring mode (`native`/`fallback_assisted`), support ID, aggregation (`pooled`/`per_zone`/`macro`), optional zone, metric, nullable value, undefined reason, numerator/denominator where applicable, sample and zone counts. Coverage summaries retain scheduled, target-available, native, fallback, final, failed and common-support counts. Candidate-alpha summaries include candidate and selection support.

### Publication and provenance

Use a fresh destination under ignored `data/processed/phase03-*`. Suggested contents: `manifest.json`, frozen `configuration.json`, `predictions/`, `evaluation/`, `metrics/`, `analysis/` and bounded execution diagnostics. Partition large rows by split/input policy; avoid one file per zone/origin. Reserve destinations exclusively and write the completion manifest last, following the established non-atomic completion-marker contract. Never overwrite completed runs; failed incomplete destinations are reported and retained for approved disposition.

Record specification/protocol version, selected alpha and validation evidence, model registry, split bounds, horizons, masks/support rules, input manifest digest and original preprocessing provenance, consumed file hashes/reference digest, forecasting code revision/dirty state, package versions, settings, run times, measured resource method/results, artifact schemas/hashes, failures and limitations. Hash consumed grids without rehashing/reconstructing raw data. Record platform and UTC execution time; user-facing dates follow Europe/Berlin. Logical repeatability comparisons exclude timing/volatile metadata.

## 9. Resources, verification and authority

Use Python 3.12 and the existing stack initially. NumPy may be declared directly if imported directly, preserving locked versions where possible. No other substantial dependency addition without approval. Use configurable DuckDB memory/threads (initially 4GB/four threads), isolated spill paths under `data/tmp/`, sequential model fitting/state replay and no nested parallelism. The DuckDB limit is not a process memory cap. Filter/project Parquet and avoid full-year feature/prediction cubes or unnecessary intermediate publications.

Before scaling workloads, measure representative wall time and process memory with a documented method, including sampling limitations and spill usage. Start with a bounded zone/time slice; forecast runtime and memory remain unmeasured at M03.1. No paid APIs, cloud compute or GPU dependencies.

Implementation milestones require meaningful synthetic network-free tests, real DuckDB execution where relevant, temporal/DST/missing/zero and failure controls, full pytest with the 90% combined coverage gate, and Ruff lint/format checks. Use existing `.venv/Scripts/python.exe` and `.venv/Scripts/ruff.exe`; pytest gets a unique `--basetemp` under ignored `data/tmp/`. Final acceptance includes Windows/Ubuntu checks, proportionate canonical-data verification and one comprehensive independent review followed by targeted remediation/verification. No repeated unrestricted audits without explicit justification.

Preserve Phase 02 data/evidence, raw/reference inputs, environments/lockfiles, history and research records. At phase closure inventory storage, retain reproducibility evidence and propose exact cleanup paths/sizes; deletion requires explicit approval. Major methodology/architecture changes, substantial dependencies, external actions, pushing and merging remain owner decisions. Local commits use ordinary descriptive messages. The owner accepted M03.1 and authorized M03.2-M03.10 implementation and local commits; pushing and merging remain unauthorized.

## 10. Implemented interfaces and execution evidence

M03.2-M03.9 implement the design above. `Panel` retains dense float values with NaN for logical unavailable integer targets, separate Boolean masks and original provenance; Parquet target/evaluation actual fields retain nullable int64. Models consume sequential completed observations and copied snapshots. `sensitivity.py` is a small paired-policy orchestrator; `resources.py` measures process resident memory with the standard library. These concretely support the planned backtesting/publication responsibilities. No preprocessing refactor or new statistical dependency was required.

`forecast --configuration <selection-directory>/frozen-configuration.json --destination <new-path> [--split validation|test]` verifies the selection evidence and recorded forecasting source hashes. Each prediction/evaluation file covers one split/policy/model/horizon, not individual zones/origins. `artifacts.py` declares the exact Arrow schemas, including nullable predictions/history, explicit statuses, native/final errors and common-support reasons. Full metric summaries are Parquet, pooled/coverage/calendar summaries are CSV, and geographical per-zone results are Parquet. Completion requires manifest.json; failed reserved destinations are retained for approved disposition. Memory/thread settings are recorded; array models run sequentially and do not claim a DuckDB limit caps their process.

Validation report 008 and sensitivity report 009 record actual findings. Alpha 1.0 and B05 were frozen before canonical held-out scoring. M03.10 results and verification are recorded separately.

Final local execution is recorded in research/010-phase03-final-benchmark.md and research/011-phase03-local-review.md. The held-out configuration remains the validation-frozen choice despite lower test h1 error from persistence. The owner accepted independent review 012 at 8e45da5; the owner formally accepted Phase 03 following verified hosted Windows/Ubuntu CI at 088d2c9 (acceptance record 013). No methodology change followed test inspection.
