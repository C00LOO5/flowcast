# Phase 03 retrospective R3 validation sensitivity

**Date:** 2026-12-02. Validation evidence; no held-out test scoring at this checkpoint.

Executed `.venv/Scripts/python.exe -B scripts/run_forecasting_sensitivity.py data/processed/phase03-validation-v1/frozen-configuration.json data/processed/phase03-sensitivity-validation-v1`. Parameters and model registry were unchanged from the frozen baseline validation configuration. Baseline replay was repeated only to establish explicit paired common support with R3, not to retune or repeat preprocessing. Both input policies were loaded only through October. All scores use baseline targets and baseline training MASE scales.

Execution took **17.2255509 seconds**; Windows lifetime peak working set was **560,271,360 bytes**. The ignored evidence directory retains complete pooled/per-zone/macro native/final own/paired metrics, coverage and execution/input provenance. Configuration digest remains `60cbff2cfbeaba46e3aa31f42f13856719bb08df0e57a9506189bb5a7b08979b`.

| Model | Baseline-input h1 MAE | R3-input h1 MAE | R3 minus baseline |
|---|---:|---:|---:|
| B00 | 22.499265 | 22.499265 | 0.000000 |
| B01 | 13.495549 | 13.514568 | 0.019019 |
| B02 | 5.930819 | 5.918134 | -0.012685 |
| B03 | 6.832128 | 6.814504 | -0.017625 |
| B04 | 5.053061 | 5.055058 | 0.001997 |
| B05 | 4.278308 | 4.400293 | 0.121985 |
| B06 | 5.930819 | 5.918134 | -0.012685 |

Negative deltas denote improved MAE. R3 is not uniformly beneficial: the frozen selected B05 worsened at every horizon, with deltas 0.121985, 0.122058, 0.122282 and 0.124678 for 1/3/6/24 hours. Persistence/SES improved modestly, with the largest absolute improvement here at six hours (0.077940). B00 invariance confirms that changing historical inputs does not change scoring targets.

The paired h1 population is 385,032 targets across all 263 zones. Baseline and R3 share coverage/DST masks. No retuning or change of target definition follows these results. Retrospective reconciliation is not demonstrated prediction-time information; financial cancellation does not establish a physical trip. These are point comparisons on the accepted validation population, without significance claims. Held-out paired results remain deferred to the frozen final benchmark.
