# FlowCast Portfolio and Interview Guide

## Short project description (GitHub / portfolio)

FlowCast is an end-to-end urban mobility forecasting, drift-monitoring, and
constrained decision-simulation platform built on Python (DuckDB, LightGBM,
scikit-learn, FastAPI) and React/TypeScript (MapLibre GL, ECharts). Across `59.8`
million NYC Yellow Taxi trip records (`2025-01`–`2026-03`) aggregated across
`263` taxi zones, it compares causal multi-horizon forecasting models (`B00`–
`B06`, Ridge, L1, Poisson LightGBM, quantile `U01`), simulates asynchronous
event arrival and statistical drift monitoring in SQLite, and evaluates an
exact separable concave allocator (`P01`–`P08`, `H01`) cross-checked against
MILP/LP solvers.

> Clear scope boundary: FlowCast forecasts recorded fulfilled trips rather than
> total latent demand, replays historical operational data rather than live
> dispatch streams, and measures simulated zone-capacity utility rather than
> real-world fleet savings.

## Defensible resume bullet alternatives

1. **Research & ML Systems focus:** Built an end-to-end leakage-free urban
   demand forecasting and optimization platform over `59.8M` NYC taxi records
   (`263` zones, DuckDB/Parquet, LightGBM Poisson, Ridge), cutting Q1 2026
   `1h` MAE by `32.48%` (`3.25` vs `4.81`) over a preselected weekday-hour
   baseline and verifying `351` decision partitions (`35,380` exact rational
   decisions) against HiGHS MILP/LP references.
2. **Full-Stack & MLOps focus:** Engineered a reproducible FastAPI +
   React/TypeScript workspace with offline MapLibre/ECharts views, SQLite WAL
   streaming replay, Base-2 Jensen–Shannon drift alerting, and OpenAPI-typed
   contracts passing `700+` automated tests (`>92%` combined branch coverage on
   Windows/Ubuntu CI) with `37` unit and `14` Playwright browser checks.
3. **Optimization & Decision Science focus:** Derived and implemented an exact
   `O(Z log Z)` priority-queue optimizer for penalized capacity allocation across
   `263` zones (`sum(x)=C`, `L1` transfer limits), proving when `ML03` Poisson
   forecasts improve utility (`+56.8k J` Q1; `+95.2k J` vs proportional under
   high penalty) versus when proportional spreading wins (`-30.5k J` Q1 low-penalty).

## Five-minute live demonstration sequence

Start the loopback application with `uv run --project apps/backend --locked python -m flowcast_app serve --port 8000` and open `http://127.0.0.1:8000`:

1. **Explore (`/explore`, ~45s):** Point out all `263` official NYC zones
   rendered offline from local GeoJSON, pick Newark or Midtown, and inspect the
   timezone-safe UTC chart alongside missing-hour vs genuine-zero handling
   (e.g., the November DST ambiguity).
2. **Forecast and Replay (`/forecast`, ~60s):** Click `Load retained replay` for
   `ML03` vs `B05` with the independent `U01` `h1` nominal 80% interval, then click
   `Compare actuals`. Contrast retained Q1 2026 predictions against explicit
   single-origin `Compute forecast` execution.
3. **Evidence and Provenance (`/evidence`, ~45s):** Compare chronological
   validation vs November–December 2025 exposed test vs full-2025-refit Q1 2026
   (`32.48%` `1h` MAE reduction), noting calibration heterogeneity across
   activity tiers (`79.01%` in busy `>10/h` zones vs `85.66%` pooled).
4. **Operations — Simulation (`/operations`, ~60s):** Select retained replay run
   `4462215a1cc9` (`R02`, bounded at `355` origins). Show virtual-clock lag,
   delayed 7-day target finalization (`E9` final vs `E10`–`E15` provisional),
   Base-2 JS drift window charts, and durable alert state transitions.
5. **Decision Allocation — Simulation (`/decisions`, ~90s):** Select completed
   `final-D00` or `final-D01` and click `Load retrospective comparison`. Show how
   forecasts feed `P02`/`P03` (proportional) vs `P05`/`P06` (exact) and how
   scarce capacity (`D01`) or high penalty (`D07`) reverses the `D00` ranking.

## Plain-English interview explanation

> "FlowCast asks two linked questions using public NYC Yellow Taxi data: first,
> how accurately can we predict next-hour and multi-hour pickups per taxi zone
> without data leakage; and second, do better forecasts actually improve
> constrained capacity decisions?
> On the forecasting side, I aggregated raw trips in DuckDB onto a strict UTC
> grid so daylight savings never scrambles lag features, compared statistical
> baselines against Ridge, L1, and Poisson LightGBM models across chronological
> splits, and saw Poisson cut 1-hour MAE by 32.5% in Q1 2026. On the operations
> side, I built a deterministic SQLite replay engine and FastAPI/React app to
> watch data drift and delayed-label evaluation behave under realistic delays
> and outages. Finally, on the decision side, I solved a stylized hourly capacity
> reallocation problem exactly using marginal gain priority queues and found
> something counterintuitive: under low adjustment penalties proportional
> smoothing outperformed exact optimization because forecast uncertainty was
> buffered, whereas under tighter capacity (`D01` ML03) or higher reallocation
> costs (`D07`) exact optimization + better ML forecasts decisively pulled ahead."

## Likely technical interview questions and pointers

| Topic | Prompt | Key files & evidence |
|---|---|---|
| Temporal leakage & DST | How do you guarantee no future data enters features and avoid DST bugs? | Store timestamps in UTC `[t, t+1h)` with explicit local offset boundaries and `[o-671h, o]` lookback ([temporal.py](../src/flowcast/preprocessing/temporal.py), [features.py](../src/flowcast/forecasting/features.py)). |
| Poisson vs L1/Ridge | Why did Poisson LightGBM outperform Ridge cleanly on raw counts? | Count-scale log-link naturally prevents negative forecasts (`0` clipped values across `A` and `B` vs `23.6%`–`24.5%` clipped in Ridge) ([ml_final.py](../src/flowcast/forecasting/ml_final.py), [report 053](research/053-flowcast-consolidated-final-report.md)). |
| Validation reversal | Why did persistence beat your validation-selected `B05` baseline in late 2025? | Static historical weekday/hour means lagged level/seasonal shifts; recorded negatively rather than re-tuning post-hoc ([models.py](../src/flowcast/forecasting/models.py), [report 010](research/010-phase03-final-benchmark.md)). |
| Decision optimality | How does your custom allocator guarantee global optimality without calling MILP every hour? | Objective `sum min(x, v) - lambda*sum(|x-b|)/2` is separable and concave with unit marginal steps; greedily pairing highest-gain recipient and lowest-cost donor reaches the global exact rational optimum ([optimization.py](../src/flowcast/decision/optimization.py), [decision-optimization-specification.md](decision-optimization-specification.md)). |
| Proportional > Exact paradox | Why did proportional (`P03`) beat exact (`P06`) in `D00` (`-30,527.1 J`) yet lose under `D07` (`+95,212.0 J`)? | Exact optimization optimizes expected value under predicted deterministic demand `v` rather than realized `y` with `lambda=0.1` cheap moves; under steep penalties `lambda=0.50` or tight capacity scarcity `D01` with `ML03`, exact restraint prevents wasteful rebalancing ([report 053](research/053-flowcast-consolidated-final-report.md)). |
| Solver verification vs floats | How did you cross-check exact rational decisions against HiGHS? | Checked `620` fixed cases with a one-sided primary-preservation protocol and rational certificate (`451` verified, `12` float-tolerance inconclusive, `1` witnessed numerical infeasibility, `0` counterexamples) ([verification.py](../src/flowcast/decision/verification.py)). |
| Drift & alert atomicity | How does replay handle delayed outcomes and crash recovery? | Separate SQLite WAL commits track ingestion/prediction cursor and delayed 7-day outcomes with Jensen–Shannon window drift and human acknowledgment ([controller.py](../apps/backend/src/flowcast_app/operations/controller.py), [monitoring.py](../apps/backend/src/flowcast_app/operations/monitoring.py)). |

## Representative dashboard screenshots

1. [Explore](assets/screenshots/01-explore.png)
2. [Forecast and Replay](assets/screenshots/02-forecast-replay.png)
3. [Evidence and Provenance](assets/screenshots/03-evidence-provenance.png)
4. [Operations — Simulation](assets/screenshots/04-operations-simulation.png)
5. [Decision Allocation — Simulation](assets/screenshots/05-decision-allocation.png)
