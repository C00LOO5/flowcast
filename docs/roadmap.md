# FlowCast roadmap

FlowCast develops a reproducible urban mobility forecasting system around recorded Yellow Taxi pickups per zone-hour. These counts describe fulfilled trips. In later phases, any simulated demand or allocation assumptions need to be documented separately.

| Phase | Scope | Status |
|---|---|---|
| 00 | Project initialization and engineering foundation | Complete |
| 01 | Data acquisition and exploratory data analysis | Complete |
| 02 | Data engineering and reproducible preprocessing | Complete. M02.1–M02.10 accepted on 2026-12-01 following targeted verification and successful Windows/Ubuntu CI. |
| 03 | Statistical forecasting baselines and evaluation methodology | M03.1 accepted; M03.2-M03.9 and local benchmark verification complete. Independent review accepted at 8e45da5; M03.10/phase acceptance await current Windows/Ubuntu hosted CI. |
| 04 | ML forecasting, uncertainty estimation, and experimental comparison | Directional |
| 05 | Prediction API, visualization, and analytical dashboard | Directional |
| 06 | Streaming simulation, monitoring, drift detection, and MLOps | Directional |
| 07 | Simulated resource allocation and optimization | Directional |
| 08 | Consolidated research evaluation, technical report, reproducibility, and portfolio presentation | Directional |

Phase 03 follows the [execution plan](plans/phase-03.md), [forecasting specification](forecasting-specification.md) and ADRs 013-015. The owner authorized M03.2-M03.10 local implementation. See the [benchmark report](research/010-phase03-final-benchmark.md) for measured results and remaining acceptance gates. Phases 04 onward describe intended outcomes; their scope, technologies and research methods remain deferred until evidence and requirements are available.

See the [Phase 02 execution plan](plans/phase-02.md), [development log](development-log.md), and [technical debt register](technical-debt.md).
