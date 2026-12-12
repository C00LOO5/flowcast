# Supplementary validation macro quantile pinball summary

**Formal acceptance,2026-12-03:** the owner accepted all Phase04 milestones including M04.10 after successful independent review, supplementary reporting and hosted Windows/Ubuntu run46993581521 at6d64a25. See [acceptance020](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/020-phase04-formal-acceptance.md). This supersedes historical pending-acceptance statements below; original scientific evidence remains unchanged. PR3 regular merge, merged-main CI and exact77-root cleanup are complete; report020 records actual outcomes. TD-16 implementation correction remains deferred; Phase05 has not started.

**Date:** 2026-12-03 (Europe/Berlin). **Status:** reporting-only supplementation for independent review Low finding TD-16. This is an implementation-session calculation, separate from the independent reviewer calculations. No model was fitted, selected or calibrated.

## Source and aggregation

Source: `data/processed/phase04-stage-b-v1/uncertainty-validation-v1/metrics.parquet`, SHA-256 `4255726f80c5d28ef4ef373669d4539f8f828060fb5b788f856a8634b0fb7668`. Its original manifest SHA-256 is `eda0da99914f11313059d003bee8f23c8bd98859b7df5be184ef64138c90a097`. Both remain unchanged. The original macro row contains six null fields despite defined per-zone values; the original publication has not been overwritten.

For each raw/final quantile field, take the **unweighted arithmetic mean of defined per-zone pinball losses** among zones with positive scoring support. This follows the accepted defined-zone macro convention, rather than pooling observations or weighting zones by activity. Exclude null values separately for each field; never replace undefined values by zero. Reject nonfinite defined losses. Here **all 263 mapped zones, IDs 1-263, are included in every field**, with **zero undefined exclusions** and 385,032 underlying scored zone-hours (1,464 per zone). Genuine zero losses remain included. Equal sample counts happen to make pooled and macro values numerically equal here; this does not change the macro definition.

Raw losses use original quantile predictions; final losses use nonnegative clipping followed by the frozen ascending rearrangement. Units are recorded pickups per zone-hour. Values are not rounded for scoring.

| Quantile | Raw macro pinball | Final macro pinball |
|---|---:|---:|
| 0.1 | 0.859955985216774 | 0.8584015024511731 |
| 0.5 | 1.8287682100833076 | 1.8288036082579298 |
| 0.9 | 0.8869701757479183 | 0.8869411867204191 |

## Calculation provenance and verification

Calculator: [scripts/supplement_phase04_uncertainty.py](../../scripts/supplement_phase04_uncertainty.py), SHA-256 `442b693636c43572528edf0d442dc0a819c922526bb6324dedbbeb6d0bb9c404`. It reads only the retained summary table, validates unique mapped-zone coverage and the original missing macro fields, and calculates `pandas.Series.mean`. A second simple numerical method, Python `math.fsum(values) / len(values)`, independently verifies each reduction. Maximum absolute difference is **1.1102230246251565e-16**; the other five differences are zero. This verifies the aggregation, not a new independent reconstruction of per-zone losses from predictions.

Executed command:

```powershell
.venv/Scripts/python.exe -B scripts/supplement_phase04_uncertainty.py --source data/processed/phase04-stage-b-v1/uncertainty-validation-v1/metrics.parquet --destination data/processed/phase04-validation-uncertainty-supplement-v1
```

The new immutable destination contains `summary.json` and a completion `manifest.json`. Summary SHA-256: `f4216a3ef311df5fbda77566ef45a6a63246c443edfd566d14668b13569cc8f1`. Publication timestamp: `2026-12-02T23:08:30.695382+00:00` (2026-12-03 locally). The JSON records source identities, all included zone IDs per field, counts, both calculations and differences, dependency/calculator identity and attribution. Destination creation is exclusive; reproduction needs a fresh destination and must not overwrite this evidence.

Frozen manifests, models, predictions, selection and freeze configuration remain unchanged. The reporting evidence is complete; the underlying implementation omission remains **Low/deferred TD-16**, to be corrected when the reporting component is next materially revised. See [independent review 018](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/018-phase04-independent-review.md), [benchmark 016](016-phase04-final-benchmark.md) and [technical debt](../technical-debt.md).
