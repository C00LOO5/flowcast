# Phase 03 validation and selection freeze

**Date:** 2026-12-02. Development/validation evidence only; test scoring has not occurred at this checkpoint.

## Protocol and execution

The accepted specification uses all 263 mapped zones, January-August training, September-October validation and elapsed horizons 1/3/6/24. Scores below use baseline inputs against baseline targets, pooled all-model common support, fallback-assisted predictions. Full-year EDA included the reserved test months; timely completed-hour observations remain an assumption.

Executed `.venv/Scripts/python.exe -B scripts/run_forecasting_validation.py data/processed/phase03-validation-v1`. The loader read explicit baseline partitions through October only. Execution took **15.5824623 seconds**; Windows process peak working set was **356,544,512 bytes**, including imports/loading and sequential analyses. This is process-lifetime resident peak, not a process memory cap or committed-memory measurement. No DuckDB spill connection was used.

The original ignored evidence directory retains metrics CSV, per-zone geographical Parquet, coverage CSV, local weekday/hour error CSV, the inspected `validation-mae.png`, execution metadata and `frozen-configuration.json`. The frozen configuration SHA-256 is `60cbff2cfbeaba46e3aa31f42f13856719bb08df0e57a9506189bb5a7b08979b`. It records the input manifest digest, consumed partition hashes, source hashes and historical code revision/dirty state. The uncommitted analysis implementation is committed by M03.7; its file hashes bind the execution to that source without inventing a clean execution revision.

## Results

| Model | MAE h1 | MAE h3 | MAE h6 | MAE h24 |
|---|---:|---:|---:|---:|
| B00 zero | 22.499265 | 22.510621 | 22.545879 | 22.610956 |
| B01 zone mean | 13.495549 | 13.495564 | 13.490029 | 13.538696 |
| B02 persistence | 5.930819 | 11.798932 | 18.684716 | 6.853682 |
| B03 daily naive | 6.832128 | 6.827457 | 6.829703 | 6.853682 |
| B04 weekly naive | 5.053061 | 5.048132 | 5.050383 | 5.031162 |
| B05 local weekday/hour mean | 4.278308 | 4.272568 | 4.273664 | 4.220759 |
| B06 SES | 5.930819 | 11.798932 | 18.684716 | 6.853682 |

Common scored counts are respectively **385,032**, **384,506**, **383,717** and **378,983**, with boundary exclusions of 0, 526, 1,315 and 6,049 zone-hours. Every model has 100% native/final coverage on scheduled validation keys, zero fallback uses and zero failures. Different horizons have different boundary support; the table is not a controlled comparison of horizon difficulty on identical target keys.

Six global SES candidate h1 MAEs were 12.858834 (0.1), 9.926467 (0.3), 7.835927 (0.5), 6.704369 (0.7), 6.105339 (0.9) and **5.930819 (1.0)**, each on 385,032 available targets. The frozen alpha is **1.0**. SES equals persistence for this retained canonical experiment because every zone has training observations; smoothing did not improve this validation objective. This is not universal for zones first observed during evaluation: persistence can use those observations while SES remains uninitialized under the accepted rule. This supersedes the bounded resource diagnostic's alpha 0.9, which was never a selection decision.

The frozen selected model is **B05**, by h1 MAE. Its h1 RMSE is **13.389362**, WAPE **0.190153** (ratio), pooled MASE **0.869810**, and signed forecast error **-1.987333** pickups per zone-hour (negative denotes underprediction). MASE uses 380,640 samples from 260 zones. Zones **103, 104 and 110** have undefined training scales; their MAE/RMSE remain reported. Complete native/final, own/common, per-zone and macro results remain in the evidence files.

## Interpretation and next steps

The local-calendar mean outperformed the single-week reference on the primary validation metric. This is selection evidence, not an unbiased held-out claim. Persistence's six-hour degradation and 24-hour recovery are measured patterns; a daily activity explanation is a hypothesis, not a proven causal finding. R3 sensitivity will reuse the frozen alpha and baseline scoring targets, without additional tuning. Test evaluation follows artifact publication/failure verification and cannot change the selected configuration.
