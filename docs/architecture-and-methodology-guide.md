# FlowCast Architecture and Methodology Guide

A first-principles guide to how FlowCast works. The linked domain specifications
provide the mathematical proofs and provenance contracts.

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

- **Problem solved:** Forecast observed hourly Yellow Taxi pickups across `263`
  mapped NYC zones and evaluate how point and quantile forecasts drive constrained
  zone-level capacity allocation in a stylized simulation.
- **Inputs:** Monthly TLC Yellow Taxi trip Parquet files (`2025-01`–`2026-03`)
  and the `263`-zone official taxi-zone geometry (`EWR` zone `1` included; special
  unmapped IDs `264`/`265` excluded).
- **Outputs:** Regular UTC zone-hour target series, causal multi-horizon
  forecasts (`h = 1, 3, 6, 24` hours), `h1` nominal 80% intervals (`q10`/`q50`/
  `q90`), operational monitoring streams, and simulated allocation metrics.
- **Why this approach:** Hourly UTC indexing (`[t, t+1h)` with origin `o <= t - h`)
  prevents daylight-saving duplicates from corrupting lag arithmetic while
  preserving `America/New_York` calendar boundaries for daily/monthly aggregation.
- **Key files:** [config.py](../src/flowcast/config.py),
  [ingestion.py](../src/flowcast/ingestion.py),
  [validation.py](../src/flowcast/validation.py).
- **Limitations:** Recorded pickups measure fulfilled trips only, not total
  latent passenger demand; zone geometry (`taxi-zones-v1`) supports visualization
  without modeling street networks or fleet travel times.

## 2. Raw data and preprocessing

- **Problem solved:** Aggregate millions of raw trip records into a gap-free
  `zone x UTC hour` panel with explicit data-availability flags and count
  conservation.
- **Inputs:** Raw monthly trip Parquet files (e.g., `48,722,602` source rows in
  canonical 2025; `11,077,206` rows in Q1 2026) and taxi-zone lookup/shapefile.
- **Outputs:** Canonical zone-hour Parquet tables and reconciliation audits under
  [preprocessing](../src/flowcast/preprocessing/) (`48,619,345` baseline 2025
  pickups across `2,303,091` valid zone-hours; `11,059,964` Q1 2026 pickups
  across `567,817` zone-hours).
- **Why this approach:** DuckDB executes out-of-core grouped SQL scans cleanly
  inside configurable memory/spill envelopes while keeping exclusions explicit:
  zeros are assigned only where source coverage holds; ambiguous fall-back
  timestamps remain explicitly unavailable rather than interpolated.
- **Key files:** [preprocessing/pipeline.py](../src/flowcast/preprocessing/pipeline.py),
  [preprocessing/inputs.py](../src/flowcast/preprocessing/inputs.py),
  [preprocessing/temporal.py](../src/flowcast/preprocessing/temporal.py),
  [preprocessing/eligibility.py](../src/flowcast/preprocessing/eligibility.py),
  [preprocessing/reconciliation.py](../src/flowcast/preprocessing/reconciliation.py),
  [preprocessing-specification.md](preprocessing-specification.md).
- **Limitations:** Source timestamps lack UTC offsets during the November DST
  fall-back transition (`526` unavailable zone-hours); retrospective financial
  reconciliation (`R3`) is diagnostic only, never a live prediction feature.

## 3. Statistical forecasting baselines

- **Problem solved:** Establish transparent, deterministic benchmark models
  (`B00` zero, `B01` zone mean, `B02` persistence, `B03` daily naive, `B04`
  weekly naive, `B05` local weekday/hour mean, `B06` SES) before training ML.
- **Inputs:** Causal historical zone-hour pickup counts up to origin `o`.
- **Outputs:** Multi-horizon point forecasts (`h1, h3, h6, h24`) with explicit
  availability masks and fallback bookkeeping.
- **Why this approach:** Separates genuine ML lift from daily/weekly calendar
  regularity and seasonal drift; exposes whether simple recency (`B02`/`B06`) or
  historical averages (`B05`) generalize across chronological shifts.
- **Key files:** [forecasting/models.py](../src/flowcast/forecasting/models.py),
  [forecasting/backtesting.py](../src/flowcast/forecasting/backtesting.py),
  [forecasting-specification.md](forecasting-specification.md).
- **Limitations:** `B05` minimizes historical variance across static weekday/hour
  bins and adapts slowly to level shifts; fixed `alpha = 1.0` collapses `B06` SES
  to persistence wherever training history is non-empty.

## 4. Machine learning and feature engineering

- **Problem solved:** Capture recency lags, rolling statistics, calendar cycles,
  and zone identity jointly across all `263` zones for horizons `1, 3, 6, 24`.
- **Inputs:** Strictly causal lookback windows (`<= 672` UTC hours `[o - 671h, o]`)
  of zone-hour observations plus calendar features (`F04`).
- **Outputs:** Fitted direct-horizon models per target horizon (`ML01` Ridge,
  `ML02` L1 LightGBM, `ML03` Poisson LightGBM) and `h1` quantile models
  (`U01` at `0.1`, `0.5`, `0.9`), plus raw/nonnegative-clipped/monotone-sorted
  predictions.
- **Why this approach:** Direct horizon modeling avoids recursive multi-step error
  accumulation; Poisson loss (`ML03`) matches nonnegative count scale cleanly
  (zero negative raw predictions across both 2025 historical and Q1 2026
  evaluations) and chunked CSR assembly fits linear Ridge within strict host
  RAM budgets.
- **Key files:** [forecasting/features.py](../src/flowcast/forecasting/features.py),
  [forecasting/trees.py](../src/flowcast/forecasting/trees.py),
  [forecasting/ridge.py](../src/flowcast/forecasting/ridge.py),
  [forecasting/ml_final.py](../src/flowcast/forecasting/ml_final.py),
  [forecasting/ml_inference.py](../src/flowcast/forecasting/ml_inference.py),
  [ml-forecasting-specification.md](ml-forecasting-specification.md).
- **Limitations:** Shared `F04` features and `h1` hyperparameter structure
  transfer identically across horizons; quantile estimators (`U01`) are trained
  independently per quantile and post-sorted without conformal recalibration.

## 5. Temporal evaluation and uncertainty

- **Problem solved:** Compare models on exact common support without temporal or
  target leakage and quantify empirical prediction interval behavior.
- **Inputs:** Chronological validation, historical Nov–Dec 2025 (`Experiment A`),
  and full-2025-refit Q1 2026 generalization (`Experiment B`) forecasts paired
  with realized zone-hour pickups.
- **Outputs:** Pooled and per-zone MAE, RMSE, WAPE, MASE (undefined where scale
  is zero), signed error, and `[q0.1, q0.9]` coverage/width/pinball/crossing
  diagnostics.
- **Why this approach:** Preserves null/undefined denominators (`no epsilon
  substitution`) and reports common-support intersections separately from
  fallback-assisted scores so sampling bias or sparse-zone artifacts stay visible.
- **Key files:** [forecasting/metrics.py](../src/flowcast/forecasting/metrics.py),
  [forecasting/ml_evaluation.py](../src/flowcast/forecasting/ml_evaluation.py),
  [forecasting/quantiles.py](../src/flowcast/forecasting/quantiles.py).
- **Limitations:** Empirical `U01` coverage varies strongly by activity tier
  (e.g., `79.01%` in `>10` pickups/hour vs `85.66%` pooled in Q1 2026) and
  represents marginal, not spatial-joint, uncertainty.

## 6. API and frontend architecture

- **Problem solved:** Expose interactive inspection of zone observations, live vs
  retained forecasts, evaluation tables, operational replay runs, and decision
  allocations from a single local process.
- **Inputs:** Verified catalog (`runtime-catalog.json`) of retained artifacts,
  SQLite operational run databases, and frozen ML bundles.
- **Outputs:** Loopback-restricted FastAPI endpoints (`/api/v1/...`, `/health/...`),
  generated OpenAPI/TypeScript contracts, and a compiled 5-view React + Vite
  frontend (`/explore`, `/forecast`, `/evidence`, `/operations`, `/decisions`)
  served from one origin.
- **Why this approach:** Bundled MapLibre GeoJSON + ECharts canvas rendering
  requires zero external map tiles, API keys, or cloud brokers; host mutex
  admission prevents concurrent heavy compute from exhausting host RAM.
- **Key files:** [http.py](../apps/backend/src/flowcast_app/http.py),
  [catalog.py](../apps/backend/src/flowcast_app/catalog.py),
  [decision_http.py](../apps/backend/src/flowcast_app/decision_http.py),
  [decision_service.py](../apps/backend/src/flowcast_app/decision_service.py),
  [App.tsx](../apps/frontend/src/App.tsx),
  [Decisions.tsx](../apps/frontend/src/views/Decisions.tsx),
  [api-specification.md](api-specification.md).
- **Limitations:** Designed for single-user loopback research (`127.0.0.1`); heavy
  compute routes return HTTP 429/503 under contention rather than queuing
  background distributed workers.

## 7. Operational replay and monitoring

- **Problem solved:** Simulate realistic event-time streaming (duplicates,
  delayed arrivals, drops, invalid rows), asynchronous inference ledgers, delayed
  7-day outcome maturation, and automated drift/quality alerting.
- **Inputs:** Historical Q1 2026 zone-hour events replayed on a configurable
  virtual clock against frozen prediction and monitoring references.
- **Outputs:** Per-run SQLite WAL state (`index.sqlite` + run DBs), prediction
  and rolling evaluation ledgers, Base-2 Jensen–Shannon drift distances, and
  alert lifecycles (`Pending` -> `Open` -> `Acknowledged` -> `Resolved`).
- **Why this approach:** Deterministic event ordering and separate WAL commits let
  crash/restart controls resume at the exact logical cursor while enforcing strict
  causal cutoffs and human-in-the-loop alert acknowledgment.
- **Key files:** [operations/controller.py](../apps/backend/src/flowcast_app/operations/controller.py),
  [operations/events.py](../apps/backend/src/flowcast_app/operations/events.py),
  [operations/evaluation.py](../apps/backend/src/flowcast_app/operations/evaluation.py),
  [operations/monitoring.py](../apps/backend/src/flowcast_app/operations/monitoring.py),
  [operations/alerts.py](../apps/backend/src/flowcast_app/operations/alerts.py),
  [operational-simulation-specification.md](operational-simulation-specification.md).
- **Limitations:** Historical replay (`R02` bounded at `355/672` origins, `E9`
  final and `E10`–`E15` provisional) does not test live network message brokers or
  physical production latency SLAs.

## 8. Decision allocation and simulation

- **Problem solved:** Translate noisy zone-level pickup forecasts into concrete
  integer capacity allocations across `263` zones under fixed total capacity and
  adjustment constraints, isolating where better forecasts actually help.
- **Inputs:** Point/quantile forecasts (`B05`, `ML03`, `U01 q10/q50/q90`) and
  saved reference allocation vector `b`, total capacity `C`, transfer budget `B`,
  and penalty `lambda`.
- **Outputs:** Integer zone allocations `x`, adjustment volumes `A(x)`, exact
  rational planning/realized utilities, sensitivity comparisons (`D00`–`D07`,
  `S01`), and noncausal hindsight regret (`H01`).

### Intuitive explanation of the decision optimizer

At each hourly epoch, total citywide capacity `sum(x) = C` and starting
reference capacity `b` are fixed; moving one unit of capacity out of a donor
zone into a recipient zone incurs adjustment cost `lambda`. Each unit `k`
allocated to zone `i` earns expected served reward equal to the zone's remaining
marginal probability of having a pickup `P(d_i >= k)` (for deterministic point/
quantile forecasts `v_i`, value is `min(v_i, k) - min(v_i, k-1)`, i.e., `1` up to
`floor(v_i)`, a fractional step at `ceil(v_i)`, and `0` above). Because
marginal value per zone is non-increasing, the specialized optimizer maintains
sorted recipient and donor priority queues and greedily pairs the highest-gain
recipient against the lowest-cost donor until `A(x) = B` or net marginal gain
falls to `<= lambda`. The concave separable objective admits a globally optimal
solution under exact rational arithmetic and deterministic zone-ID tie-breaking.
The optimizer uses `O(Z + B log Z)` comparisons, plus the cost of exact rational
arithmetic, where `Z` is the number of zones and `B` is the adjustment budget.
The fixed, 620-case reference census includes independent HiGHS comparisons,
historically qualified cases, and numerical exceptions. Full proofs sit in
[decision-optimization-specification.md](decision-optimization-specification.md).

- **Key files:** [decision/contracts.py](../src/flowcast/decision/contracts.py),
  [decision/policies.py](../src/flowcast/decision/policies.py),
  [decision/optimization.py](../src/flowcast/decision/optimization.py),
  [decision/verification.py](../src/flowcast/decision/verification.py),
  [decision/evaluation.py](../src/flowcast/decision/evaluation.py),
  [decision-evaluation-specification.md](decision-evaluation-specification.md).
- **Limitations:** Assumes independent hourly capacity renewal without vehicle
  routing, relocation travel times, or spatial cross-zone demand spillover;
  independent HiGHS float solvers face tolerance ambiguity (`12` inconclusive, `1`
  witnessed infeasibility) near tied fractional marginal steps.

## 9. Scientific findings and limitations

- Forecasts matter most where decisions can adjust smoothly: paired `ML03 - B05`
  exact allocation yields higher realized utility across every nonzero-budget
  scenario (`+56,841.7 J` on Q1 `D00`), yet proportional heuristic `P03` beats
  exact allocation under low penalty (`D00`, `D02`, `D03`, `D05`, `D06`) because
  unpenalized proportional spreading buffers realized demand errors.
- Exact optimization beats proportional allocation when misallocation or changes
  are costly: under scarce capacity (`D01` `ML03`, `+2,204.3 J` despite `-15,759`
  served) and high adjustment penalty (`D07`, `+78,945.5 J` `B05` and `+95,212.0 J`
  `ML03`).
- Median planning (`q50`) outperformed `q10` (`+15,321.3 J`) and `q90`
  (`+22,413.3 J`) on identical 503-epoch sensitivity support (`S01`).

## Recommended source-code reading order

1. **Core data & config:** `src/flowcast/config.py` -> `src/flowcast/preprocessing/pipeline.py` -> `src/flowcast/preprocessing/temporal.py`
2. **Forecasting & evaluation:** `src/flowcast/forecasting/models.py` -> `src/flowcast/forecasting/features.py` -> `src/flowcast/forecasting/ml_final.py` -> `src/flowcast/forecasting/metrics.py`
3. **Decision optimizer:** `src/flowcast/decision/contracts.py` -> `src/flowcast/decision/optimization.py` -> `src/flowcast/decision/policies.py` -> `src/flowcast/decision/verification.py` -> `src/flowcast/decision/evaluation.py`
4. **Operations & drift:** `apps/backend/src/flowcast_app/operations/events.py` -> `monitoring.py` -> `alerts.py` -> `controller.py`
5. **Backend & UI integration:** `apps/backend/src/flowcast_app/http.py` -> `decision_service.py` -> `apps/frontend/src/App.tsx` -> `apps/frontend/src/views/Decisions.tsx`
