# FlowCast decision evaluation specification

Version `phase07-evaluation-v1`, 2026-12-06.

This document specifies the completed retrospective evaluation of simulated capacity allocation. See the [formal acceptance report](research/052-phase07-formal-acceptance.md) and [reporting erratum](research/phase07-reporting-erratum.md) for final results and corrected summaries, and the [December 7 verification record](research/040-phase07-checkpoint-b-completion-review.md) for the one-time historical LP exception (which left methodology, supports, and results intact).

## 1. Inputs, epochs, and causality

Inputs are retained `h1` `ML03`, `B05`, and `U01` predictions, canonical baseline UTC observations, saved model-version `B01` summaries, original zone IDs, and explicit source/catalog digests. Original Jan–Aug 2025 models cover November development; `full-2025` models cover Q1 2026. All periods are exposed historical evidence, not fresh forecasting tests or live TLC feeds.

At origin `o`, logical issuance is `I = o + 1h` and target is `t = o + 1h`, using only history with labels `<= o`. Valid policy inputs require 263 unique zones, one exact UTC epoch, `h1`, matching identities, and finite nonnegative forecasts (`U01` requires the complete rearranged triple even when only one quantile is used). Missing inputs reject the policy epoch explicitly rather than falling back to `B05` or zero.

The immutable decision record excludes `y`, `target_available`, and outcome-support flags. It holds `x`, exact planning `F`/`A`, method/status, scenario, input digest, algorithm version, runtimes, and resource stats. Hindsight `H01` runs in its own noncausal namespace and reads outcomes only after release. Evaluation runs separately at `cutoff >= release` (`release = target_end` in timely simulation) after decisions are fixed.

## 2. Identities and immutable publications

Canonical decision IDs hash a versioned prefix plus sorted compact UTF-8 JSON containing scenario ID, policy/algorithm identity, model version, origin/issuance/target, horizon, ordered zones, exact forecast/reference digests, and source IDs (rationals encoded as integer numerator/denominator strings). Outcome evaluation IDs add the decision ID, outcome source/rows, masks, cutoff, and support rule so outcomes never alter decision IDs. `P04` points to `P06`'s physical allocation while keeping its logical label.

Immutable Parquet outputs partition by scenario and bounded time blocks under fresh ignored `data/processed/phase07-*` directories (reserved exclusively, `manifest.json` written last, never overwritten):

- `allocations`: `(scenario_id, physical_policy_id, origin_utc, zone_id)`, `x: int64`, reference `b: int64` or reference ID.
- `epochs`: logical keys, physical/alias IDs, status/reason, exact rational and display planning `F`/`A`, solver/algorithm ID, runtime, and constraint checks.
- `outcomes`/`support`: outcome reference, availability reasons, complete-epoch flags, and comparison membership.
- `evaluation`: per-epoch sums, bounded zone summaries, counts, numerators/denominators, realized utility, cost, status, and support IDs.
- `reference-verification`: MILP/LP/enumeration case IDs, exact comparisons, feasibility, numerical agreement, alternative vectors, and failure evidence.

Restarts verify completed immutable partitions and input digests, writing only fresh missing partitions without modifying sealed output.

## 3. Complete-epoch comparison support

All epochs and logical policies are scheduled up front regardless of prediction success. Primary `P01`–`P08` support requires valid forecasts, verified feasible allocations, and available `y` for **all 263 zones** (`P04`/`P06` aliased once). Point-only `P01`–`P06` support publishes separately so `U01` gaps never hide point comparisons.

If even one zone lacks `y`, the whole epoch is excluded from primary realized scoring without reallocating over the remaining zones. Observed zeros stay valid; missing values stay null. Overlapping diagnostic flags accompany one primary exclusion in this precedence: `outside_schedule`, `identity_or_contract_invalid`, `required_forecast_unavailable`, `policy_execution_failed`, `allocation_infeasible`, `outcome_not_released`, `canonical_outcome_unavailable`, `included`. Resource stops stay marked pending/unexecuted rather than failed. Implementation failures block acceptance even when excluded by intersection, and own-policy diagnostic supports are reported separately rather than as rankings.

Support IDs bind protocol, scenario, comparison mode, target bounds, cutoff, ordered epoch keys, zone universe, and exclusion rules alongside saved membership and reasons. Paired contrasts use identical epochs; cross-scenario contrasts intersect supports. Empty support yields null metrics and no ranking with reason `empty_support`. Do not search for favorable periods, scenarios, subsets, or denominators after inspecting outcomes.

## 4. Metrics and undefined cases

For scoreable epochs `H`, `K = H × Z`, reference `b`, and allocation `x`:

```text
S_zt = min(x_zt, y_zt),  U_zt = max(y_zt - x_zt, 0),  V_zt = max(x_zt - y_zt, 0)
A_t = sum_z |x_zt - b_z| / 2,  cost_t = lambda * A_t,  J_t = sum_z S_zt - cost_t
```

Primary pooled metrics are service-proxy coverage (`sum_K S / sum_K y`) and realized net utility (`sum_H J`). Secondary totals are `served`, `unserved`, `unused`, `adjustment`, `adjustment cost`, and utilization (`sum S / (|H| * C)`). On complete support, `served + unserved = sum y` and `served + unused = |H| * C`. Utility is in service-proxy units, not dollars or miles.

Paired difference for `p` vs `q` sums `J_t^p - J_t^q` over identical `H` (no significance tests, p-values, or causal claims; correlated zone-hours aren't independent samples). Runtime stats cover every attempt with nearest-rank p95, median, max, total, solver-only, and end-to-end times, counting alias pairs once.

Denominators: coverage uses actual proxy requests; utilization uses allocated capacity; feasibility and verified-optimality completion rates use all scheduled relevant policy epochs, reporting executed, skipped, and failed counts (conditional rates among executed attempts are labeled separately). Zero denominators return null with reason (`zero_requests`, `zero_capacity`, or `empty_support`), never epsilons. Pooled coverage is a ratio of sums; borough/zone totals use matching sums on the same epoch support (preserving Newark/`EWR` and literal metadata; maps imply no demographic fairness claims).

Hindsight regret (`J_H01 - J_policy`) is reported only when `H01` optimality is established. Distinguish proof-backed canonical optimality (the exact rational algorithm's global-optimality proof with completed implementation checks, covering all 2,159 `H01` epochs) from native reference verification (bounded `float64` HiGHS MILP cross-checks, covering 115 of the 2,159 `H01` epochs; the remaining 2,044 were not reference-checked). A time-limited feasible MILP incumbent alone cannot establish optimality or verified regret, and a numerical near-optimum stays labeled accordingly with regret null.

## 5. Marginal-quantile planning

`P07` (`q50`), `P08` (`q90`), and `S01` (`q10`) test rearranged marginal `U01` quantiles under identical scenario constraints. `q50` vs `q90` isolates planning posture; `U01 q50` vs `ML03` isolates the estimator. Because `U01` intervals are uncalibrated and marginal, they are never summed into citywide bands or tuned after scoring.

## 6. Verification and execution record

The [protocol](research/038-phase07-prospective-decision-protocol.md) fixes periods, cases, counts, scenarios, and pilots. Automated tests check temporal mutation, separate target masks, missingness vs zeros, fractional forecasts, rejected stats, DST, version mismatches, aliasing, supports, denominators, failures, publication readback, and restart consistency.

The frozen matrix ran `full-2025` models over Q1 `[2026-01-01T05Z, 2026-04-01T04Z)` (2,159 hours) and 503 sensitivity hours across three local weeks (`D00`–`D07` one factor at a time, `S01` using `q10`, `H01` noncausal hindsight, `P04`/`P06` aliased). The 620 reference cases span 460 `D00`, 42 sensitivity, 3 `S01`, and 115 `H01` cases chosen without outcomes. The planned matrix totaled 18,340 specialized calls and 9,304,940 physical rows; final outcomes and numerical qualifications appear in the [completion report](research/050-phase07-checkpoint-c-completion.md).

Opt-in publication `v2` writes deterministic gzip JSON and zstd Parquet while keeping `v1` readable, preserving rational strings, nulls, aliasing, and member hashes, with fsynced recovery journals binding starts before solver calls ([integration report 041](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/041-phase07-checkpoint-c-integration.md)).

Earlier partial runs kept for provenance:

- The first execution stopped on a 5 s secondary timeout after 216 `D00` epochs (56,808 keys/policy), with no final manifest, sensitivity, `q10`, `H01`, or verified regret ([report 043](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/043-phase07-checkpoint-c-results.md)).
- The next continuation reached 912 `D00` epochs (239,856 keys/policy; 9 original + 29 daily parts in `phase07-final-v2`, 3,652 specialized calls) before the `P08` secondary status `2` halt ([report 044](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/044-phase07-checkpoint-c-continuation.md)).
- The 2026-12-08 inspection kept all 912 epochs and 38 parts intact while blocking further runs until the strict floating `primary.fun` lock defect was corrected ([report 045](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/045-phase07-p08-objective-lock-inspection.md)).
