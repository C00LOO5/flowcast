# FlowCast architecture and methodology guide

This guide walks through each part of FlowCast and how the pieces fit together. For mathematical proofs, exact schemas, and provenance rules, follow the linked specifications.

## System overview

```mermaid
flowchart LR
    Raw["TLC Raw Parquet + Taxi Zone Shapefile"] --> Prep["Preprocessing (DuckDB) -> Hourly Zone Counts"]
    Prep --> Stat["Statistical Baselines (B00-B06)"]
    Prep --> ML["Feature Engineering + ML Point/Quantile (ML01-ML03, U01)"]
    Stat --> Eval["Temporal Evaluation & Leakage Guards"]
    ML --> Eval
    Eval --> Ops["Operational Replay & Drift Monitoring (SQLite + Worker)"]
    Eval --> Dec["Decision Allocation Optimizer (P01-P08, H01)"]
    Prep --> API["FastAPI Loopback Service (flowcast_app)"]
    Eval --> API
    Ops --> API
    Dec --> API
    API --> UI["React + Vite 5-View Workspace (MapLibre + ECharts)"]
```

## 1. Problem formulation

FlowCast forecasts recorded hourly Yellow Taxi pickups across 263 mapped taxi zones, then asks how point and quantile forecasts affect a stylized hourly capacity-allocation problem. It takes monthly TLC Yellow Taxi Parquet files (January 2025 through March 2026) and the official 263-zone geometry (Newark Airport zone 1 included; unmapped IDs 264 and 265 excluded). It produces regular UTC zone-hour series, direct forecasts at horizons 1, 3, 6, and 24 hours, nominal 80% one-hour intervals (`q10`, `q50`, `q90`), operational monitoring logs, and simulated allocation metrics.

Indexing hours in UTC (`[t, t+1h)` with origin `o <= t - h`) keeps daylight-saving transitions from duplicating or skipping lag offsets, while `America/New_York` calendar boundaries still drive daily and monthly labels. Recorded pickups reflect fulfilled trips only, not latent demand, and the taxi-zone shapes support map display rather than road networks or travel times.

Main files: [config.py](../src/flowcast/config.py), [ingestion.py](../src/flowcast/ingestion.py), and [validation.py](../src/flowcast/validation.py).

## 2. Raw data and preprocessing

Preprocessing turns millions of trip rows into a regular `zone × UTC hour` panel with explicit availability flags and row-count conservation. The canonical 2025 run read 48,722,602 source rows and produced 48,619,345 baseline pickups across 2,303,091 valid zone-hours. Q1 2026 read 11,077,206 rows and produced 11,059,964 pickups across 567,817 valid zone-hours.

DuckDB runs grouped SQL scans out of core inside configured memory and spill limits. Zeros appear only where source coverage holds; missing coverage stays null, and the 526 ambiguous fall-back DST zone-hours in November stay unavailable because the raw timestamps omit UTC offsets. The financial reconciliation variant (`R3`) is kept for diagnostic sensitivity only and never feeds forecasts.

Main files: [preprocessing/](../src/flowcast/preprocessing/) ([pipeline.py](../src/flowcast/preprocessing/pipeline.py), [inputs.py](../src/flowcast/preprocessing/inputs.py), [temporal.py](../src/flowcast/preprocessing/temporal.py), [eligibility.py](../src/flowcast/preprocessing/eligibility.py), [reconciliation.py](../src/flowcast/preprocessing/reconciliation.py)) and [preprocessing-specification.md](preprocessing-specification.md).

## 3. Statistical forecasting baselines

Seven deterministic baselines (`B00` zero, `B01` zone mean, `B02` persistence, `B03` daily naive, `B04` weekly naive, `B05` local weekday/hour mean, and `B06` simple exponential smoothing) establish transparent comparators before fitting ML models. Each reads only causal zone-hour history through origin `o` and outputs `h1`, `h3`, `h6`, and `h24` forecasts with availability masks and fallback records.

`B05` keeps fixed training means by zone, local weekday, and hour without updating them during replay. At the validation-selected `alpha = 1.0`, `B06` matches persistence for every zone with initialized training history.

Main files: [forecasting/models.py](../src/flowcast/forecasting/models.py), [forecasting/backtesting.py](../src/flowcast/forecasting/backtesting.py), and [forecasting-specification.md](forecasting-specification.md).

## 4. Machine learning and feature engineering

Global models share patterns across all 263 zones for each horizon `1, 3, 6, 24` using strictly causal lookback windows of up to 672 UTC hours (`[o - 671h, o]`) plus target calendar features (`F04`). The three point families are Ridge (`ML01`), L1 LightGBM (`ML02`), and Poisson LightGBM (`ML03`), paired with three independent one-hour LightGBM quantile models (`U01` at 0.1, 0.5, and 0.9). Outputs retain raw predictions alongside nonnegative-clipped and monotone-sorted values.

Direct per-horizon models avoid feeding predicted errors forward through recursive steps. Poisson loss (`ML03`) matches nonnegative counts well and produced zero negative raw predictions in both the late-2025 and Q1 2026 evaluations. Chunked CSR matrix assembly lets Ridge fit within tight host RAM limits. One limitation is that the same `F04` feature set and `h1`-tuned setup are carried across all four horizons, and the quantile models are trained separately and sorted afterward without conformal recalibration.

Main files: [forecasting/features.py](../src/flowcast/forecasting/features.py), [forecasting/trees.py](../src/flowcast/forecasting/trees.py), [forecasting/ridge.py](../src/flowcast/forecasting/ridge.py), [forecasting/ml_final.py](../src/flowcast/forecasting/ml_final.py), [forecasting/ml_inference.py](../src/flowcast/forecasting/ml_inference.py), and [ml-forecasting-specification.md](ml-forecasting-specification.md).

## 5. Temporal evaluation and uncertainty

All comparisons align chronologically on exact common support to avoid temporal leakage and sampling-bias artifacts. Validation, exposed late-2025 evaluation (Experiment A), and the full-2025-refit Q1 2026 evaluation (Experiment B) produce pooled and per-zone MAE, RMSE, WAPE, MASE, signed error, and `[q0.1, q0.9]` coverage, width, pinball, and crossing metrics.

Where a denominator is zero (such as WAPE or MASE on inactive zones), the metric stays null with a reason instead of substituting an epsilon. Common-support intersections are reported separately from fallback-assisted scores so sparse-zone effects stay visible. Because `U01` intervals are marginal and uncalibrated, coverage varies sharply across activity tiers: in Q1 2026, zones averaging more than 10 pickups/hour hit 79.01% coverage against 85.66% pooled.

Main files: [forecasting/metrics.py](../src/flowcast/forecasting/metrics.py), [forecasting/ml_evaluation.py](../src/flowcast/forecasting/ml_evaluation.py), and [forecasting/quantiles.py](../src/flowcast/forecasting/quantiles.py).

## 6. API and frontend architecture

One local FastAPI process reads the verified `runtime-catalog.json`, SQLite operational run databases, and frozen ML bundles, serving both `/api/v1/...` (plus `/health/...`) and the compiled five-view React + Vite dashboard (`/explore`, `/forecast`, `/evidence`, `/operations`, `/decisions`) from the same origin. Retained replay reads saved predictions; computed inference runs frozen models using only history available at the selected origin under the timely completed-hour assumption. Both modes are retrospective.

MapLibre GeoJSON and ECharts render locally without external tiles, API keys, or cloud services. A host admission lock keeps heavy reads and inference from overlapping in RAM, returning HTTP 429 or 503 under contention rather than queuing background workers. The server targets single-user loopback research (`127.0.0.1`).

Main files: [http.py](../apps/backend/src/flowcast_app/http.py), [catalog.py](../apps/backend/src/flowcast_app/catalog.py), [decision_http.py](../apps/backend/src/flowcast_app/decision_http.py), [decision_service.py](../apps/backend/src/flowcast_app/decision_service.py), [App.tsx](../apps/frontend/src/App.tsx), [Decisions.tsx](../apps/frontend/src/views/Decisions.tsx), and [api-specification.md](api-specification.md).

## 7. Operational replay and monitoring

The operational runner replays Q1 2026 zone-hour arrivals on a virtual clock with controlled duplicates, delays, drops, and invalid rows. Each run keeps its state in SQLite WAL storage (`index.sqlite` plus per-run DBs), along with prediction ledgers, rolling evaluations, base-2 Jensen-Shannon drift distances, and pending, open, or resolved alert episodes (operator acknowledgements are tracked separately from episode state). A seven-day outcome window (`target_end + 7d`) governs delayed-evidence eligibility and finalizes monitoring windows permanently; it does not impose a mandatory seven-day delay on every outcome (in the timely default simulation, outcomes can match right after target completion).

Deterministic arrival ordering and per-phase WAL commits let crash and restart tests resume at the exact logical cursor without leaking later deliveries into earlier snapshots. The retained R02 replay is bounded at 355 of 672 origins (`E9` finalized, `E10`–`E15` provisional), so it checks replay determinism and alert atomicity rather than live message brokers or production latency SLAs.

Main files: [operations/controller.py](../apps/backend/src/flowcast_app/operations/controller.py), [operations/events.py](../apps/backend/src/flowcast_app/operations/events.py), [operations/evaluation.py](../apps/backend/src/flowcast_app/operations/evaluation.py), [operations/monitoring.py](../apps/backend/src/flowcast_app/operations/monitoring.py), [operations/alerts.py](../apps/backend/src/flowcast_app/operations/alerts.py), and [operational-simulation-specification.md](operational-simulation-specification.md).

## 8. Decision allocation and simulation

The decision study tests where better forecasts actually pay off when turned into constrained integer zone allocations `x` across the 263 zones. Each hourly epoch fixes total capacity `C`, starting reference allocation `b`, transfer budget `B`, and adjustment penalty `lambda`, consuming point or quantile forecasts (`B05`, `ML03`, `U01 q10/q50/q90`). It records integer allocations, adjustment volumes `A(x)`, exact rational planning and realized utilities across `D00`–`D07` and `S01`, and noncausal hindsight regret against `H01`.

### How the exact optimizer works

With total capacity `sum(x) = C` and reference `b` fixed for the hour, moving one unit from a donor zone to a recipient zone costs `lambda`. Given a forecast `v_i`, the `k`th unit assigned to zone `i` adds `min(v_i, k) - min(v_i, k-1)` to forecast-based service: `1` up to `floor(v_i)`, the fractional remainder at `ceil(v_i)` when `v_i` is not an integer, and `0` beyond that.

Two priority queues repeatedly pair the largest recipient gain with the smallest donor loss. Their difference minus `lambda` is the net marginal gain. Transfers are accepted only while that gain is strictly positive, stopping when `A(x) = B`, the gain turns nonpositive, or either stream runs out. Exact rational arithmetic and deterministic zone-ID tie-breaking guarantee a global optimum of the forecast-based objective with minimum adjustment among its optima, in `O(Z + B log Z)` comparisons plus rational-arithmetic cost (for `Z` zones and budget `B`).

The fixed 620-case reference census cross-checks the optimizer against HiGHS MILP, preserving historically qualified cases and numerical exceptions. Full proofs sit in [decision-optimization-specification.md](decision-optimization-specification.md). Hours are modeled independently with no vehicle routing, travel times, or cross-zone spillover, and floating-point HiGHS solvers hit tolerance ambiguity near tied fractional steps (12 inconclusive cases and 1 witnessed infeasibility).

Main files: [decision/contracts.py](../src/flowcast/decision/contracts.py), [decision/policies.py](../src/flowcast/decision/policies.py), [decision/optimization.py](../src/flowcast/decision/optimization.py), [decision/verification.py](../src/flowcast/decision/verification.py), [decision/evaluation.py](../src/flowcast/decision/evaluation.py), and [decision-evaluation-specification.md](decision-evaluation-specification.md).

## 9. Main empirical findings

- With the exact allocator, `ML03` beat `B05` on realized utility in every evaluated nonzero-budget scenario (`+56,841.7 J` in Q1 `D00`). For the same forecast source, however, proportional allocation beat exact optimization when the adjustment penalty was low or zero (`D00`, `D02`, `D03`, `D05`, `D06`).
- Exact optimization pulled ahead under scarce capacity with `ML03` (`D01`, `+2,204.3 J` despite 15,759 fewer simulated pickups served) and under the high penalty with both forecasts (`D07`, `+78,945.5 J` with `B05` and `+95,212.0 J` with `ML03`). Being optimal for the forecast objective doesn't guarantee higher utility once actual pickups arrive. All comparisons are retrospective and simulated.
- On the matched 503-epoch sensitivity support (`S01`), median planning (`q50`) beat both `q10` (`+15,321.3 J`) and `q90` (`+22,413.3 J`).

## Suggested code reading order

1. Data and config: `src/flowcast/config.py` → `src/flowcast/preprocessing/pipeline.py` → `src/flowcast/preprocessing/temporal.py`
2. Forecasting and evaluation: `src/flowcast/forecasting/models.py` → `src/flowcast/forecasting/features.py` → `src/flowcast/forecasting/ml_final.py` → `src/flowcast/forecasting/metrics.py`
3. Decision optimizer: `src/flowcast/decision/contracts.py` → `src/flowcast/decision/optimization.py` → `src/flowcast/decision/policies.py` → `src/flowcast/decision/verification.py` → `src/flowcast/decision/evaluation.py`
4. Operations and drift: `apps/backend/src/flowcast_app/operations/events.py` → `monitoring.py` → `alerts.py` → `controller.py`
5. Backend and UI: `apps/backend/src/flowcast_app/http.py` → `decision_service.py` → `apps/frontend/src/App.tsx` → `apps/frontend/src/views/Decisions.tsx`
