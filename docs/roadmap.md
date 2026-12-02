# FlowCast roadmap

FlowCast develops a reproducible urban mobility forecasting system around recorded Yellow Taxi pickups per zone-hour. These counts describe fulfilled trips. In later phases, any simulated demand or allocation assumptions need to be documented separately.

| Phase | Scope | Status |
|---|---|---|
| 00 | Project initialization and engineering foundation | Complete |
| 01 | Data acquisition and exploratory data analysis | Complete |
| 02 | Data engineering and reproducible preprocessing | Complete. M02.1–M02.10 accepted on 2026-12-01 following targeted verification and successful Windows/Ubuntu CI. |
| 03 | Statistical forecasting baselines and evaluation methodology | Complete. M03.1-M03.10 accepted on 2026-12-02 following independent review and successful current Windows/Ubuntu CI at 088d2c9. |
| 04 | ML forecasting, uncertainty estimation, and experimental comparison | M04.1/Stage A accepted; Stage B M04.6-M04.8 locally complete and frozen. Stage C authorization pending. |
| 05 | Prediction API, visualization, and analytical dashboard | Directional |
| 06 | Streaming simulation, monitoring, drift detection, and MLOps | Directional |
| 07 | Simulated resource allocation and optimization | Directional |
| 08 | Consolidated research evaluation, technical report, reproducibility, and portfolio presentation | Directional |

Phase 03 follows the [execution plan](plans/phase-03.md), [forecasting specification](forecasting-specification.md) and ADRs 013-015. The owner authorized M03.2-M03.10 local implementation. See the [benchmark report](research/010-phase03-final-benchmark.md) for measured results and the [formal acceptance record](research/013-phase03-formal-acceptance.md) for CI and cleanup evidence.

Phase 04 follows the [plan](plans/phase-04.md), [ML specification](ml-forecasting-specification.md) and ADRs 016-019. M04.1 and Stage A are formally accepted. Stage B completed bounded tuning, ablation/uncertainty, validation selection, inference and immutable freezing; see [report 015](research/015-phase04-stage-b-verification.md). Exactly40/55 experimental calls are consumed, with15 full-2025 refits reserved. The validation-selected winner is ML03 Poisson; B05 remains preselected comparator. M04.9-M04.10 remain gated, and owner-confirmed January-March 2026 non-exposure does not authorize acquisition before M04.9. Phases 05 onward remain directional.

See the [Phase 02 execution plan](plans/phase-02.md), [development log](development-log.md), and [technical debt register](technical-debt.md).
