# Phase 03 frozen held-out benchmark

**Date:** 2026-12-02 (Europe/Berlin). **Current status:** Local benchmark and verification complete; the owner accepted the [independent review](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/012-phase03-independent-review.md). Phase 03 and M03.10 are formally accepted following verified hosted Windows/Ubuntu CI at 088d2c9; see [acceptance record 013](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/013-phase03-formal-acceptance.md). The benchmark execution below predates the separately authorized pre-acceptance branch push; no merge is authorized.

## Executive findings

The validation-selected **B05 local weekday/hour mean** recorded held-out one-hour MAE **6.015756**, while persistence and SES recorded **5.738318**. This reversal is retained as a negative generalization finding. B05 remains the selected model; no test-informed reselection, alpha change or final refit occurred. With frozen alpha **1.0**, SES is equivalent to persistence for the retained canonical experiment because every zone has training observations. This is not universal for zones first observed during evaluation: persistence can use those observations while SES remains uninitialized under the accepted initialization behavior.

R3 historical inputs worsened the selected B05 one-hour MAE to **6.085223**. Improvements for some other models do not establish that reconciliation better measures physical trip occurrence or was operationally available.

## Execution and provenance

Executed once, from clean revision **588a8a7838970957d8fd1fa55a723ec1264f1a13**:

```powershell
.venv/Scripts/python.exe -B -c "from flowcast.cli import main; raise SystemExit(main())" forecast --configuration data/processed/phase03-validation-v1/frozen-configuration.json --destination data/processed/phase03-test-v1
```

Configuration SHA-256: `60cbff2cfbeaba46e3aa31f42f13856719bb08df0e57a9506189bb5a7b08979b`. The original [validation selection](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/008-phase03-validation.md) and [paired validation sensitivity](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/009-phase03-r3-validation-sensitivity.md) preceded test scoring. The output configuration and manifest preserve selection evidence, original preprocessing provenance, consumed input hashes, source hashes and installed versions. The canonical Phase 02 manifest still matches onboarding SHA-256 `d5c874baf6e344afce3bd28114d3aff2cadc23161918d40d88f6b85ec26c0525`.

The manifest records **52.0134418 seconds** of pipeline work before final manifest serialization, **824,418,304 bytes** peak working set and **709,365,760 bytes** current working set. Windows GetProcessMemoryInfo reports process-lifetime resident memory, including imports/loading/publication; this is not committed-memory usage or a process memory cap. Array forecasting ran sequentially without a DuckDB spill connection. The publication occupies **250,757,295 logical bytes**, with **120 hashed artifacts plus the completion manifest**. There are **21,466,060 prediction rows** and the same number of evaluation rows across both policies, seven models and four horizons. No forecasts were repeated during output verification.

## Statistical comparisons

All values below are pooled MAE on baseline targets, baseline inputs, fallback-assisted **paired all-model common support**. Horizon populations differ because of the accepted boundary exclusions.

| Model | h1 | h3 | h6 | h24 |
|---|---:|---:|---:|---:|
| B00 zero | 21.984892 | 21.964468 | 21.956242 | 21.878636 |
| B01 zone mean | 13.392130 | 13.382795 | 13.369394 | 13.357047 |
| B02 persistence | 5.738318 | 11.328284 | 18.004509 | 6.693082 |
| B03 daily naive | 6.728644 | 6.706372 | 6.678323 | 6.651074 |
| B04 weekly naive | 6.915988 | 6.899608 | 6.880619 | 6.897766 |
| B05 local weekday/hour mean | 6.015756 | 5.997594 | 5.975696 | 5.969613 |
| B06 SES | 5.738318 | 11.328284 | 18.004509 | 6.693082 |

For selected B05 at h1: RMSE **19.985837**, WAPE **0.273631** (ratio), pooled MASE **1.010978**, and mean signed forecast error **-1.510468** (negative is underprediction). MASE uses **380,380 samples across 260 zones**; other pooled metrics use **384,769 samples across all 263 zones**. MASE is undefined for zones 103/104/110 because training scales are zero. Test per-zone WAPE is undefined for zones 99/103/104/110 because actual sums are zero. No epsilon replacements were used.

B05 macro RMSE is **9.115815**, versus pooled RMSE 19.985837; these are distinct aggregations. Macro WAPE is **0.846973** over 259 defined zones. Macro MAE equals pooled MAE here because each zone has equal common-support sample counts. Complete metric numerators/denominators, undefined reasons, native/final own/common scores and per-zone results remain in `metrics/all.parquet` and `analysis/zone-metrics.parquet`.

The selected calendar mean generalized worse at h1 than persistence. Its MAE rose from validation 4.278308 to test 6.015756. This comparison reflects different chronological periods, not a controlled causal experiment. No significance or latent-demand claims are made. Daily naive and persistence agree at h24 when the origin observation exists; their held-out scores differ because daily naive falls back at missing exact origin history while persistence searches backward.

## Coverage and support

| Horizon | Scheduled keys per model/policy | Boundary exclusions | Unavailable targets | Native common scored keys | Final common scored keys |
|---|---:|---:|---:|---:|---:|
| 1 | 385,295 | 0 | 526 | 383,717 | 384,769 |
| 3 | 384,769 | 526 | 526 | 383,191 | 384,243 |
| 6 | 383,980 | 1,315 | 526 | 382,402 | 383,454 |
| 24 | 379,246 | 6,049 | 526 | 377,668 | 378,720 |

All models have **100% final prediction coverage**, both on scheduled keys and available targets. B03 and B04 each have 526 unavailable native predictions per horizon/policy because their exact historical reference hits the fall ambiguity; each uses the fitted fallback. Other models have full native coverage. Total fallback uses across the full two-policy/four-horizon registry: **8,416**. Model failures: **zero**. Unavailable targets stay null even where forecasts are available. Native/fallback-assisted comparisons are reported separately; native intersection loss is disclosed rather than silently changing the population.

## R3 sensitivity

Same frozen alpha, same baseline targets/scales and shared keys/support:

| Model | Baseline-input h1 MAE | R3-input h1 MAE |
|---|---:|---:|
| B00 | 21.984892 | 21.984892 |
| B01 | 13.392130 | 13.393409 |
| B02 | 5.738318 | 5.728926 |
| B03 | 6.728644 | 6.705855 |
| B04 | 6.915988 | 6.875091 |
| B05 | 6.015756 | 6.085223 |
| B06 | 5.738318 | 5.728926 |

For B05 the R3 MAE changes are +0.069467, +0.069403, +0.069371 and +0.067619 across h1/h3/h6/h24. R3 is not uniformly beneficial. Zero forecasts remain identical under both input policies, as expected from the fixed scoring target. R3 inputs are retrospective reconciled monthly counts, not demonstrated prediction-time information.

## Temporal/geographical error analysis and figures

The original publication contains local weekday/hour errors for every model/horizon/policy and geographical per-zone metric joins. Selected B05's largest h1 zone MAEs were Upper East Side South (74.770391), Upper East Side North (66.261023), Midtown Center (62.386109), JFK Airport (46.657485) and LaGuardia Airport (45.750641). Raw MAE depends on volume and is not a relative zone ranking. The highest local weekday/hour mean error was Thursday at 22:00 (13.563227). No causal explanation or post-test model adjustment is inferred from these summaries.

Actual-result figures were rendered and inspected. Keep:

- `data/processed/phase03-validation-v1/validation-mae.png`.
- `data/processed/phase03-test-v1/analysis/mae-by-horizon.png`.
- `data/processed/phase03-final-analysis-v1/test-h1-mae.png`.
- `data/processed/phase03-final-analysis-v1/r3-h1-mae-change.png`.
- `data/processed/phase03-final-analysis-v1/b05-local-error-heatmap.png`.

The separate final-analysis directory records source publication/configuration digests in `derived-from.json`. It was derived from saved results without modifying the completed publication or rerunning forecasts.

## Verification, limitations and acceptance

`.venv/Scripts/python.exe -B scripts/verify_forecasting.py data/processed/phase03-test-v1` passed in **10.5249658 seconds**. It checked artifact hashes/schemas/inventory, all canonical output key counts, error/support consistency, **560 pooled metric reconstructions**, and **40,710 deterministic SQL forecast/fallback samples** from processed inputs. The SQL controls do not call production model functions; selected SES alpha 1 has the independent last-available closed-form control. Numeric comparison tolerance is absolute 1e-8 for verification only, never a metric denominator correction. Integration corrections and review scope are recorded in [report 011](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/011-phase03-local-review.md). The successful stdout and file identities are retained in `data/tmp/phase03-test-verification-20261202.json`.

Final Windows regression: **255 tests in 40.04 seconds**, **97.11% combined statement/branch coverage**, unchanged 90% gate; Ruff lint/format passed; a final post-run check reported 101 Python files formatted. No hosted CI was triggered. Synthetic tests include future perturbations, exact elapsed lags, null/zero/DST boundaries, fallback/state initialization, selection restrictions, publication failure and corruption rejection. No raw-data reconstruction, Phase 02 data change, push, merge or deletion occurred.

Timely hourly observations remain assumed, citywide coverage does not prove complete reporting, source fall timestamps cannot be disambiguated, R3 remains retrospective, full-year EDA included test months, and one year provides limited seasonal evidence. No prediction intervals or significance claims are in this baseline milestone. Peak memory is measured resident process memory. [Technical debt](../technical-debt.md) retains nonblocking portability/verifier limits. [Storage retention](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-03-storage-retention.md) inventories evidence and proposes only exact synthetic/cache cleanup paths; nothing was removed.

M03.2-M03.9 and M03.8's held-out component are complete locally. M03.10's benchmark, local checks and computational verification are complete. The owner accepted the independent review of 8e45da5, satisfying that gate; see report 012 for separately attributed results. **M03.10 and Phase 03 are formally accepted by the owner on 2026-12-02**, after direct confirmation of both successful hosted jobs at 088d2c9 in run 46854041673. See report 013 for evidence. The owner authorized pushing development/phase-03 and creating a PR into main if required for CI; the owner subsequently authorized a regular merge only after both jobs also pass at the final closure PR head. Local and independently reported results remain distinguished from directly verified hosted results.
