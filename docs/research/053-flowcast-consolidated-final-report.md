This report was revised for clarity and technical accuracy after
the original project release. The experimental results remain
unchanged. The [original archived revision](https://github.com/C00LOO5/flowcast/blob/cff8199f0040381a27ee7d261f0beb6ceed91eb7/docs/research/053-flowcast-consolidated-final-report.md)
preserves the version recorded in the original completion manifest.

# FlowCast consolidated final research report

This report pulls together the accepted results from FlowCast Phases 01–07 (`2025-01` through `2026-03`). Every figure comes directly from the retained publications in those phases; writing this summary involved no new experiments, model fits, or solver calls.

## Summary

Using 59,799,808 NYC Yellow Taxi trip rows from January 2025 through March 2026 across 263 mapped zones, FlowCast tests three linked questions: how accurately causal multi-horizon models forecast recorded pickups on a UTC hourly grid, how delayed outcomes and drift behave in a deterministic replay, and whether better point and quantile forecasts earn higher realized utility in a stylized capacity-allocation simulation.

On the reserved Q1 2026 evaluation (Experiment B, 567,817 zone-hours), Poisson LightGBM (`ML03`) cut pooled 1-hour MAE by 32.48% relative to the preselected weekday/hour baseline (`B05`): 3.249910 versus 4.813456. Gains tapered off at longer horizons: 17.92% at 3h, 10.91% at 6h, and 7.77% at 24h. Uncalibrated quantile intervals (`U01`) reached 85.66% pooled `[q0.1, q0.9]` coverage in Q1 2026, though zones averaging more than 10 pickups/hour fell just below nominal 80% at 79.01%.

Across 35,380 simulated hourly allocations in 10 experimental groups, `ML03` beat `B05` on exact-allocator realized utility in every scenario with a nonzero transfer budget (`+56,841.7 J` on Q1 `D00`). Under low transfer penalties (`D00`, `D02`, `D03`, `D05`, `D06`), however, the simpler proportional heuristic (`P03`) beat exact optimization. Exact optimization came out ahead only under scarce `ML03` capacity (`D01`, `+2,204.3 J` despite 15,759 fewer simulated pickups served) and under the high reallocation penalty (`D07`, `+95,212.0 J` with `ML03` and `+78,945.5 J` with `B05`). On matched sensitivity support, median planning (`q50`) beat both `q10` and `q90`.

## 1. Motivation

Most urban mobility benchmarks stop at point error metrics (`MAE`, `RMSE`) and assume clean, instantaneous data. Real pipelines deal with late arrivals, daylight-saving transitions, uneven calibration across busy and quiet zones, delayed ground truth, and downstream integer capacity limits with transfer costs. FlowCast keeps recorded fulfilled pickups separate from unobserved latent demand, carries the forecasts into replay and simulated allocation, and checks where forecast accuracy actually translates into simulated utility.

## 2. Dataset and preprocessing

The dataset pairs monthly NYC Taxi and Limousine Commission (TLC) Yellow Taxi Parquet trip files with official 263-zone geometry (`taxi-zones-v1`), keeping Newark Airport (`EWR`, zone 1) and excluding special unmapped IDs 264 and 265. DuckDB aggregates local pickup timestamps out of core onto regular UTC hourly bins `[t, t+1h)`, keeping `America/New_York` calendar labels and explicit source-coverage masks:

| Period | Input rows | Excluded rows | Canonical baseline pickups | Valid zone-hours | Special temporal disposition |
|---|---:|---:|---:|---:|---|
| 2025 full year | 48,722,602 | 103,257 | 48,619,345 | 2,303,091 (h1 train) | 526 fall DST ambiguous zone-hours kept unavailable |
| Q1 2026 | 11,077,206 | 17,242 | 11,059,964 | 567,817 | Spring DST `02:00` local gap continuous in UTC |

Retrospective financial reconciliation (`R3`, removing 683,579 pickups in 2025) was run as a sensitivity check only. It made the preselected `B05` 1-hour late-2025 MAE worse (6.085223 vs 6.015756).

## 3. Forecasting setup

Seven deterministic statistical baselines (`B00` zero, `B01` zone mean, `B02` persistence, `B03` daily naive, `B04` weekly naive, `B05` local weekday/hour mean, `B06` simple exponential smoothing at fixed `alpha = 1.0`) sit alongside three ML families (`ML01` Ridge with `alpha = 10,000`, `ML02` L1 LightGBM with 749 rounds, `ML03` Poisson LightGBM with 1,000 rounds and 63 leaves). All models produce direct forecasts for horizons `h in {1, 3, 6, 24}` from shared causal lag, rolling, and calendar features (`F04`, looking back at most 672 hours over `[o - 671h, o]`). Three separate `h1` LightGBM quantile models (`U01` at 0.1, 0.5, and 0.9) produce marginal intervals using nonnegative clipping and monotone rearrangement.

## 4. Evaluation splits

All evaluation uses chronological splits with no random shuffling, grouped into three regimes:

1. **Validation and Nov–Dec 2025 (Experiment A):** Models trained on `2025-01` through `2025-08`. November–December 2025 (384,769 scored `h1` zone-hours) had already been inspected during development, so it counts as exposed historical evaluation rather than an untouched test set.
2. **Q1 2026 evaluation (Experiment B):** Fifteen full-2025 refits (`2025-01` through `2025-12`, cutoff `2026-01-01T05:00Z`; 1,788.79 s sequential wall time, 3.65 GiB peak RSS) scored on Q1 2026 (567,817 `h1` common-support zone-hours). Q1 2026 was reserved before acquisition and scoring based on the author's reported lack of prior look at the data or outcomes; that non-exposure was not independently verified.
3. **Downstream decision experiments (Phase 07):** Reused the completed Q1 2026 forecasts and outcomes retrospectively (`D00`–`D07`, `S01`, `H01`), so Phase 07 sits on exposed historical data rather than a second held-out quarter.

## 5. Forecasting results

`B05` led the statistical baselines on validation (4.278308 `h1` MAE) and stayed the preselected comparator. On Nov–Dec 2025 (Experiment A), however, persistence (`B02`/`B06`, 5.738318) beat `B05` (6.015756), showing how a seasonal shift reversed the validation pick. Across both ML evaluations, Poisson LightGBM (`ML03`) had the lowest pooled MAE at every horizon and produced zero negative raw predictions, while Ridge (`ML01`) clipped 24.53% of raw predictions in Experiment A and 23.64% in Experiment B:

| Model | Val h1 MAE | Hist A h1 MAE | Q1 2026 B h1 MAE | Q1 2026 B h3 MAE | Q1 2026 B h6 MAE | Q1 2026 B h24 MAE | Q1 2026 B h1 MASE |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B02` Persistence / `B06` SES | 5.930819 | 5.738318 | 5.484432 | 10.737576 | 16.749685 | 6.822156 | — |
| `B05` Weekday/hour mean | 4.278308 | 6.015756 | 4.813456 | 4.789379 | 4.766643 | 4.687010 | 0.918278 |
| `ML01` Ridge | 4.326373 | 4.639715 | 4.346320 | 5.087723 | 5.315141 | 5.417101 | 8.332598 |
| `ML02` LightGBM L1 | 3.645317 | 3.902589 | 3.616078 | 4.366153 | 4.512000 | 4.533665 | 0.734737 |
| `ML03` LightGBM Poisson | **3.392986** | **3.590038** | **3.249910** | **3.931014** | **4.246401** | **4.322620** | 0.812274 |

Compared with `B05` on Q1 2026 Experiment B, `ML03` lowered paired MAE by 32.48% at `h1` (`-1.563546`), 17.92% at `h3`, 10.91% at `h6`, and 7.77% at `h24`. The gap shrinks monotonically with horizon. Ridge (`ML01`) fell behind `B05` at `h3`, `h6`, and `h24` and had poor `h1` MASE (8.332598).

![Pooled MAE across chronological periods and horizons](../assets/figures/mae-by-period-horizon.png)

## 6. Uncertainty intervals

The independent quantile models (`U01`) returned valid `h1` intervals on 100% of scheduled keys. Pooled `[q0.1, q0.9]` coverage sat above the nominal 80% line across all three periods: 87.22% on validation, 85.81% on Historical A, and 85.66% on Q1 2026 B (mean width 11.88, with a 3.17% raw crossing rate before monotone sorting).

Breaking coverage down by training-period zone activity shows uneven calibration. In Q1 2026, busy zones averaging over 10 pickups/hour hit 79.01% coverage (mean width 39.47), while sparse zones stayed above 80%. These intervals capture marginal zone-hour uncertainty only, not joint uncertainty across zones.

![Empirical interval coverage by activity regime](../assets/figures/interval-coverage-by-activity.png)

## 7. Operational replay and monitoring

Phase 06 ran a bounded streaming replay (`R02`, 355 of 672 origins, 840,285 immutable prediction rows in SQLite WAL storage) with base-2 Jensen-Shannon drift distances and a 7-day delayed outcome window. At finalized window `E9` (`2026-02-09 00Z`), replayed `ML03` `h1` MAE (3.219617) stayed below `B05` (4.256802), with `U01` coverage at 86.40% and `ML03` JS drift at 0.735663. All 13 controlled fault and recovery experiments (duplicates, delays, outages, drops, invalid rows, crash boundaries, and restart idempotency) met their integrity checks. Because the replay reads saved Parquet on a single host with no live broker or vehicle telemetry, it validates determinism and alert atomicity rather than production latency SLAs.

## 8. Decision-allocation setup

At each hourly epoch across the 263 zones, capacity allocation `x` (with `sum(x) = C`, reference `b`, adjustment volume `A(x) = sum(|x - b|) / 2 <= B`, and penalty `lambda`) maximizes `sum_i min(x_i, v_i) - lambda * A(x)`, then gets scored ex post on recorded pickups `y` via `sum_i min(x_i, y_i) - lambda * A(x)`.

The policies compare the unadjusted reference `b` (`P01`), heuristic proportional allocations (`P02` for `B05`, `P03` for `ML03`), exact optimization (`P05` for `B05`, `P06` for `ML03`), exact optimization on `U01` quantiles (`P07` for `q50`, `P08` for `q90`, `S01` for `q10`), and the noncausal hindsight benchmark (`H01`).

Across 351 independently reconstructed partitions (35,380 physical decisions, 9,304,940 rows) and a 620-case reference census against HiGHS MILP/LP (812 primary, 819 secondary, and 96 historical LP calls), 451 cases verified under the one-sided primary-preservation protocol, 156 stayed historically qualified, 12 were numerical-artifact inconclusive, 1 hit solver numerical infeasibility (`D00 P08 2026-03-15T04:00:00Z`), and 0 produced genuine counterexamples.

## 9. Primary decision results (`D00`, 2,159 epochs, 11,059,964 pickups)

| Policy | Description | Served proxies | Realized net utility (J) |
|---|---|---:|---:|
| `P01` | Unadjusted reference `b` | 6,507,342 | 6,507,342.0 |
| `P02` | Proportional (`B05`) | 6,932,297 | 6,783,935.6 |
| `P03` | Proportional (`ML03`) | **6,957,062** | **6,798,589.8** |
| `P05` | Exact (`B05`) | 6,757,416 | 6,711,221.0 |
| `P06` | Exact (`ML03`) | 6,819,258 | 6,768,062.7 |
| `P07` | Exact (`U01 q50`) | 6,804,432 | 6,754,963.5 |
| `P08` | Exact (`U01 q90`) | 6,721,834 | 6,671,100.6 |

Swapping `B05` for `ML03` inside exact optimization (`P06 - P05`) served 61,842 more proxy pickups and added `+56,841.7 J` of realized utility. Yet at the `D00` baseline penalty (`lambda = 0.1`), exact optimization trailed proportional allocation for both models: `P05 - P02 = -72,714.6 J` (`-174,881` served) and `P06 - P03 = -30,527.1 J` (`-137,804` served). Exact optimization maximizes the forecast-based objective `F(x)`, which does not guarantee higher realized utility `J(x)` on recorded pickups.

## 10. Sensitivity and quantile results (`D01`–`D07`, `S01`, 503 epochs)

Primary `D00` sets `(rho, beta, lambda) = (0.75, 0.25, 0.10)`, giving hourly capacity `C = 4,163` and transfer budget `B = 1,040`. Capacity multiplier `rho` scales historical mean hourly volume (`C = floor(rho * M + 1/2)`), not `D00`'s capacity; budget fraction `beta` sets `B = floor(beta * C)`.

| Experiment | Scenario parameter (`C / B / lambda`) | Change relative to `D00` | `ML03 - B05` exact util (J) | Exact - Prop `ML03` util (J) | Exact - Prop `B05` util (J) |
|---|---|---|---:|---:|---:|
| `D01` | `rho = 0.50` (`2,775 / 693 / 0.10`) | Scarce capacity (`2/3` of `D00` `rho`; `B` scales with `C`) | +3,739.8 | **+2,204.3** (-15,759 served) | -3,188.8 |
| `D02` | `rho = 1.00` (`5,550 / 1,387 / 0.10`) | Expanded capacity (`4/3` of `D00` `rho`; `B` scales with `C`) | +31,078.0 | -11,489.8 | -36,115.5 |
| `D03` | `rho = 1.25` (`6,938 / 1,734 / 0.10`) | High capacity (`5/3` of `D00` `rho`; `B` scales with `C`) | +31,641.4 | -6,506.6 | -22,081.8 |
| `D04` | `beta = 0` (`4,163 / 0 / 0.10`) | Zero transfer budget | 0.0 | 0.0 | 0.0 |
| `D05` | `beta = 0.50` (`4,163 / 2,081 / 0.10`) | Loose transfer budget (`2x` `D00` `beta`) | +12,374.3 | -8,004.8 | -21,033.5 |
| `D06` | `lambda = 0` (`4,163 / 1,040 / 0.00`) | Zero adjustment penalty | +12,672.0 | -32,696.0 | -44,529.0 |
| `D07` | `lambda = 0.50` (`4,163 / 1,040 / 0.50`) | High adjustment penalty (`5x` `D00` `lambda`) | +5,184.0 | **+95,212.0** (-37,318 served) | **+78,945.5** |

Under reduced `ML03` capacity (`D01`), exact allocation earned `+2,204.3 J` more realized utility than proportional allocation while serving 15,759 fewer simulated pickups (proportional allocation moved roughly `3x`–`3.8x` more adjustment volume across the sensitivity scenarios). Under the high penalty (`D07`), the proportional rule does not factor in `lambda` when moving units toward the Hamilton target, whereas exact optimization penalizes transfers by `lambda`; exact optimization led by `+95,212.0 J` with `ML03` and `+78,945.5 J` with `B05`. On the matched 503-epoch `S01` support, `q50` (`P07`) beat `q10` (`S01`) by `+12,253` served and `+15,321.3 J`, and beat `q90` (`P08`) by `+23,108` served and `+22,413.3 J`. `q90` trailed `q10` by `-10,855` served and `-7,092.0 J`.

![Decision utility differences across Q1 and sensitivity groups](../assets/figures/decision-sensitivity-utility.png)

## 11. Hindsight benchmark (`H01`) and regret

Noncausal `H01` sees realized pickups directly and serves only as an upper bound. Across all 2,159 `D00` epochs, `H01` served 7,087,468 pickups (64.0822%, 7,029,455.4 J), leaving the lowest full-support regret at `P03` (230,865.6 J), ahead of `P06` (261,392.7 J) and `P05` (318,234.4 J). Only 115 of the 2,159 `H01` epochs were cross-checked by native HiGHS MILP, so the remaining 2,044 rely on the exact optimizer's proof of global optimality. On that strictly MILP-verified 115-epoch subset (337,369 served, 332,511.0 J), `P03` still had the lowest regret (15,402.9 J), followed by `P02` (16,934.1 J) and `P06` (19,073.8 J).

## 12. Limits of the evidence

- Month-to-month and policy differences come from observational historical periods without randomized assignment, hypothesis tests, or fairness claims.
- Recorded pickups cover fulfilled trips only. Zero pickups can hide unmet demand, and simulated capacity does not model real vehicles, travel times, congestion, or dollar costs.
- Only Phase 04's Experiment B froze models prior to acquiring Q1 2026 outcomes. Phase 07 reused that completed quarter retrospectively.
- Reference MILP checks found zero mathematical contradictions, though 12 cases stayed inconclusive within float tolerances and 1 hit solver numerical infeasibility.

## 13. Takeaway

On this dataset, regular UTC time accounting and a count-appropriate Poisson loss (`ML03`) lowered forecasting error across every horizon and raised exact-allocator realized utility whenever transfers were allowed. Optimality on the forecast-based objective `F(x)` did not match realized utility everywhere: proportional allocation scored higher on realized utility in `D00`, `D02`, `D03`, `D05`, and `D06`, while exact optimization scored higher under scarce `ML03` capacity (`D01`) and the high adjustment penalty (`D07`).
