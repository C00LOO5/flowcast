# FlowCast Consolidated Final Research Report

**Scope and provenance:** This report synthesizes the accepted empirical results
across FlowCast Phases 01–07 (`2025-01` through `2026-03`). Every quantitative
figure comes directly from retained immutable publications in Phases 02–07; no
new experiments, model fits, or solver runs were executed for this report.

## Abstract

Across `59,799,808` NYC Yellow Taxi trip records spanning `15` months
(`2025-01`–`2026-03`) and `263` mapped taxi zones, FlowCast evaluates three
connected empirical questions: (1) causal multi-horizon demand forecasting under
timezone-safe UTC accounting, (2) operational drift and delayed-outcome
monitoring via deterministic replay, and (3) whether improved point and quantile
forecasts yield higher realized utility in a stylized constrained zone-capacity
allocation problem. On separately reserved Q1 2026 generalization (`Experiment B`,
`567,817` zone-hours), Poisson LightGBM (`ML03`) reduced pooled `1`-hour MAE by
`32.48%` (`3.249910` vs `4.813456`) relative to the preselected weekday/hour
statistical baseline (`B05`), with smaller gains at `3h` (`17.92%`), `6h`
(`10.91%`), and `24h` (`7.77%`). Uncalibrated quantile intervals (`U01`) achieved
`85.66%` pooled empirical `[q0.1, q0.9]` coverage in Q1 2026 but undercovered
high-activity zones (`79.01%` for `>10` pickups/hour). Downstream across `35,380`
simulated hourly capacity allocations (`10` experimental groups), `ML03` improved
exact-allocator realized utility over `B05` in every nonzero-transfer scenario
(`+56,841.7 J` on Q1 `D00`). However, proportional allocation (`P03`) outperformed
exact allocation under low penalty (`D00`, `D02`, `D03`, `D05`, `D06`), while
exact allocation outperformed proportional only under scarce `ML03` capacity
(`D01`: `+2,204.3 J` despite `-15,759` served) and high reallocation penalty
(`D07`: `+95,212.0 J` `ML03`, `+78,945.5 J` `B05`). Median planning (`q50`)
outperformed both `q10` and `q90` on matched sensitivity support.

## 1. Research motivation

Urban mobility prediction benchmarks typically stop at point accuracy (`MAE`,
`RMSE`) and assume real-time, clean data streams. In practice, operational
systems confront delayed arrivals, daylight-saving transitions, calibration drift
across spatial activity regimes, delayed ground truth, and downstream integer
resource constraints with adjustment penalties. FlowCast separates observed
fulfilled pickups from unobserved latent passenger demand, connects forecasting
to operational replay and simulated allocation, and tests where forecast accuracy
actually translates into simulated utility.

## 2. Dataset and preprocessing

Source data consists of monthly NYC Taxi and Limousine Commission (TLC) Yellow
Taxi Parquet trip records paired with official `263`-zone geometry (`taxi-zones-v1`,
retaining Newark Airport `EWR` zone `1` and excluding special unmapped IDs
`264` and `265`). Out-of-core DuckDB aggregation maps local pickup timestamps onto
strict consecutive UTC hourly bins `[t, t+1h)` while preserving `America/New_York`
calendar rules and explicit coverage masks:

| Period | Input rows | Excluded rows | Canonical baseline pickups | Valid zone-hours | Special temporal disposition |
|---|---:|---:|---:|---:|---|
| 2025 Full Year | 48,722,602 | 103,257 | 48,619,345 | 2,303,091 (h1 train) | `526` fall DST ambiguous zone-hours kept unavailable |
| Q1 2026 | 11,077,206 | 17,242 | 11,059,964 | 567,817 | Spring DST `02:00` local gap continuous in UTC |

Retrospective financial transaction reconciliation (`R3`, removing `683,579`
pickups in 2025) was retained purely as sensitivity evidence and worsened
selected `B05` `1h` held-out test MAE (`6.085223` vs `6.015756`).

## 3. Forecasting methodology

Seven deterministic statistical baselines (`B00` zero, `B01` zone mean, `B02`
persistence, `B03` daily naive, `B04` weekly naive, `B05` local weekday/hour
mean, `B06` simple exponential smoothing with fixed `alpha = 1.0`) and three ML
families (`ML01` Ridge regression `alpha = 10,000`, `ML02` L1 LightGBM `749`
rounds, `ML03` Poisson LightGBM `1,000` rounds with `63` leaves) generate
direct forecasts for horizons `h in {1, 3, 6, 24}` using shared causal lag/
rolling/calendar features (`F04`, `<= 672h` lookback `[o - 671h, o]`). Three
separate `h1` LightGBM quantile estimators (`U01` at `0.1`, `0.5`, `0.9`)
provide marginal prediction intervals via nonnegative clipping and monotone
rearrangement.

## 4. Temporal evaluation design

Chronological evaluation avoids random shuffling and separates three regimes:

1. **Validation & Nov–Dec 2025 (`Experiment A`):** Models fit on `2025-01`–
   `2025-08`; November–December 2025 (`384,769` scored `h1` zone-hours) was
   previously inspected during development and is classified explicitly as exposed
   historical evaluation.
2. **Q1 2026 temporal generalization (`Experiment B`):** Fifteen frozen full-2025
   refits (`2025-01`–`2025-12`, strict `2026-01-01T05:00Z` cutoff; `1,788.79s`
   summed sequential wall time, `3.65 GiB` max RSS) evaluated on previously
   unseen Q1 2026 (`567,817` `h1` common-support zone-hours).
3. **Downstream decision experiments (Phase 07):** Executed retrospectively over
   the completed Q1 2026 forecasts and outcomes (`D00`–`D07`, `S01`, `H01`);
   thus Phase 07 uses exposed historical Q1 2026 data rather than a second
   uninspected quarter.

## 5. Forecasting results

On chronological validation, `B05` led statistical baselines (`4.278308` `h1` MAE)
and remained preselected comparator. On November–December 2025 (`Experiment A`),
however, persistence (`B02`/`B06`, `5.738318`) outperformed `B05` (`6.015756`),
establishing a negative baseline-selection reversal under seasonal shift. Across
both ML experiments, Poisson LightGBM (`ML03`) recorded the lowest pooled MAE at
all horizons and clipped zero raw predictions (`24.53%`/`23.64%` raw negative
rate in Ridge `ML01`):

| Model | Val h1 MAE | Hist A h1 MAE | Q1 2026 B h1 MAE | Q1 2026 B h3 MAE | Q1 2026 B h6 MAE | Q1 2026 B h24 MAE | Q1 2026 B h1 MASE |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B02` Persistence / `B06` SES | 5.930819 | 5.738318 | 5.484432 | 10.737576 | 16.749685 | 6.822156 | — |
| `B05` Weekday/hour mean | 4.278308 | 6.015756 | 4.813456 | 4.789379 | 4.766643 | 4.687010 | 0.918278 |
| `ML01` Ridge | 4.326373 | 4.639715 | 4.346320 | 5.087723 | 5.315141 | 5.417101 | 8.332598 |
| `ML02` LightGBM L1 | 3.645317 | 3.902589 | 3.616078 | 4.366153 | 4.512000 | 4.533665 | 0.734737 |
| `ML03` LightGBM Poisson | **3.392986** | **3.590038** | **3.249910** | **3.931014** | **4.246401** | **4.322620** | 0.812274 |

Relative to `B05` on Q1 2026 `Experiment B`, paired `ML03` MAE improvements are
`32.48%` (`h1`, `-1.563546`), `17.92%` (`h3`), `10.91%` (`h6`), and `7.77%`
(`h24`). Gains decline monotonically with forecast horizon, and Ridge (`ML01`)
underperformed `B05` at `h3`/`h6`/`h24` with poor `h1` MASE (`8.332598`).

![Pooled MAE across chronological periods and horizons](../assets/figures/mae-by-period-horizon.png)

## 6. Uncertainty estimation

Independent quantile estimators (`U01`) produced `100%` available intervals on
`h1`. Pooled empirical `[q0.1, q0.9]` coverage exceeded the nominal `80%`
reference (`87.22%` validation, `85.81%` Historical `A`, `85.66%` Q1 2026 `B` at
mean width `11.88` and `3.17%` raw crossing rate before monotone sorting).
However, stratification by training-period zone activity shows systematic
heterogeneity: in Q1 2026, active `>10` pickups/hour zones reached only `79.01%`
empirical coverage (mean width `39.47`), whereas sparse zones exceeded nominal
`80%`. Intervals describe marginal zone-hour distributions only.

![Empirical interval coverage by activity regime](../assets/figures/interval-coverage-by-activity.png)

## 7. Operational replay and monitoring

Phase 06 evaluated the streaming replay engine (`R02`, bounded at `355/672`
origins across `840,285` immutable prediction records in SQLite WAL storage with
Base-2 Jensen–Shannon drift distance and a `7`-day delayed outcome finalization
window). At finalized `E9` (`2026-02-09 00Z`), replayed `ML03` `h1` MAE (`3.219617`)
tracked below `B05` (`4.256802`), with `U01` coverage `86.40%` (`ML03` JS drift
`0.735663`). Thirteen fault/control experiments (`duplicates`, `delays`, `outages`,
`drops`, `invalid`, crash boundaries, and restart idempotency) passed operational
integrity criteria. Because replay executes historically from saved Parquet on
one host without live event brokers or vehicle telemetry, these checks establish
replay determinism and alert atomicity rather than production SLA compliance.

## 8. Decision-allocation methodology

At each hourly epoch across `263` zones, capacity allocation `x` (`sum(x) = C`,
reference `b`, adjustment volume `A(x) = sum(|x - b|) / 2 <= B`, penalty
`lambda`) maximizes `sum_i min(x_i, v_i) - lambda * A(x)`, evaluated ex post on
realized pickups `y` via `sum_i min(x_i, y_i) - lambda * A(x)`. Policies compare:
`P01` reference `b`, `P02`/`P03` heuristic proportional allocations (`B05`/`ML03`),
`P05`/`P06` exact optimization (`B05`/`ML03`), `P07`/`P08`/`S01` exact optimization
under `U01` quantiles (`q50`, `q90`, `q10`), and noncausal hindsight benchmark
`H01`. Across `351` independently reconstructed partitions (`35,380` physical
decisions, `9,304,940` rows) and `620` fixed reference cross-checks against
HiGHS MILP/LP (`812` primary + `819` secondary + `96` historical LP calls), `451`
verified under the one-sided primary-preservation protocol, `156` remained
historical qualified, `12` were numerical-artifact inconclusive, `1` witnessed
numerical infeasibility (`D00 P08 2026-03-15T04:00:00Z`), and `0` genuine
counterexamples were found.

## 9. Primary decision results (`D00`, `2,159` epochs, `11,059,964` pickups)

| Policy | Description | Served proxies | Realized net utility (J) |
|---|---|---:|---:|
| `P01` | Unadjusted reference `b` | 6,507,342 | 6,507,342.0 |
| `P02` | Proportional (`B05`) | 6,932,297 | 6,783,935.6 |
| `P03` | Proportional (`ML03`) | **6,957,062** | **6,798,589.8** |
| `P05` | Exact (`B05`) | 6,757,416 | 6,711,221.0 |
| `P06` | Exact (`ML03`) | 6,819,258 | 6,768,062.7 |
| `P07` | Exact (`U01 q50`) | 6,804,432 | 6,754,963.5 |
| `P08` | Exact (`U01 q90`) | 6,721,834 | 6,671,100.6 |

Paired `ML03 - B05` under exact optimization (`P06 - P05`) increases served
proxies by `+61,842` and realized net utility by `+56,841.7 J`. Conversely,
exact optimization trails proportional spreading under the `D00` baseline
parameters (`lambda = 0.1`): `P05 - P02 = -72,714.6 J` (`-174,881` served) and
`P06 - P03 = -30,527.1 J` (`-137,804` served), because low transfer costs reward
risk-diversifying proportional smoothing when point forecasts carry unmodeled
error.

## 10. Sensitivity and quantile findings (`D01`–`D07`, `S01`, `503` epochs)

| Experiment | Manipulation | `ML03 - B05` exact util (J) | Exact - Prop `ML03` util (J) | Exact - Prop `B05` util (J) |
|---|---|---:|---:|---:|
| `D01` | Capacity `0.75x` | +3,739.8 | **+2,204.3** (`-15,759` served) | -3,188.8 |
| `D02` | Budget `0.15x` | +31,078.0 | -11,489.8 | -36,115.5 |
| `D03` | Budget `0.35x` | +31,641.4 | -6,506.6 | -22,081.8 |
| `D04` | Budget `0.0x` | 0.0 | 0.0 | 0.0 |
| `D05` | Penalty `0.25` | +12,374.3 | -8,004.8 | -21,033.5 |
| `D06` | Penalty `0.0` | +12,672.0 | -32,696.0 | -44,529.0 |
| `D07` | Penalty `0.50` | +5,184.0 | **+95,212.0** (`-37,318` served) | **+78,945.5** |

Under reduced capacity `D01` with `ML03`, exact allocation shifts capacity away
from uncertain low-penalty reallocations to gain `+2,204.3 J` realized net
utility despite `15,759` fewer served pickups. Under high transfer penalty `D07`,
proportional heuristic over-adjusts regardless of marginal cost, letting exact
optimization win decisively (`+95,212.0 J` `ML03`, `+78,945.5 J` `B05`). On the
matched `503`-epoch `S01` support, `q50` (`P07`) beat `q10` (`S01`) by `+12,253`
served / `+15,321.3 J` and `q90` (`P08`) by `+23,108` served / `+22,413.3 J`,
while `q90` trailed `q10` (`-10,855` served / `-7,092.0 J`).

![Decision utility differences across Q1 and sensitivity groups](../assets/figures/decision-sensitivity-utility.png)

## 11. Hindsight benchmark (`H01`) and valid regret

Noncausal `H01` receives realized pickups ex post and must not inform causal
policies. Across all `2,159` `D00` epochs, `H01` serves `7,087,468` pickups
(`64.0822%`, `7,029,455.4 J`), leaving lowest causal full-support regret at
`P03` (`230,865.6 J`) vs `P06` (`261,392.7 J`) and `P05` (`318,234.4 J`);
because only `115` of `2,159` `H01` epochs underwent native MILP verification,
`2,044` epochs rely on the proven global optimality of the specialized optimizer
alone. Across the strictly MILP-verified `115`-epoch `H01` subset (`337,369`
served, `332,511.0 J`), `P03` again records lowest regret (`15,402.9 J`),
followed by `P02` (`16,934.1 J`) and `P06` (`19,073.8 J`).

## 12. Limitations and scope qualifications

- **No statistical significance, causal, or fairness claims:** Multi-month
  differences reflect observational temporal periods without randomized assignment
  or hypothesis testing.
- **Fulfilled pickups vs latent demand:** Zero pickups may reflect unserved or
  unmet demand outside TLC records, and simulated served capacity does not model
  real vehicles, dispatching travel times, congestion, or fleet cost savings.
- **Separate evaluation histories:** Only `Experiment B` (`Phase 04`) pre-froze
  models before Q1 2026 outcome acquisition; `Phase 07` experiments reused that
  same completed quarter retrospectively.
- **Numerical verification tolerance:** While `0` mathematical contradictions
  occurred, `12` MILP checks hit tolerance ambiguity and `1` hit solver
  numerical infeasibility.

## 13. Conclusions

FlowCast demonstrates that clean temporal accounting and count-appropriate loss
functions (`ML03` Poisson) yield consistent forecasting lift across horizons
and translate into downstream simulated utility whenever transfer budgets are
nonzero—yet exact point-forecast optimization only outperforms simple
proportional heuristics when capacity constraints or reallocation penalties make
hedging costly.
