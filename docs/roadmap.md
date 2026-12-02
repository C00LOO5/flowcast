# FlowCast roadmap

FlowCast develops a reproducible urban mobility forecasting system around recorded Yellow Taxi pickups per zone-hour. These counts describe fulfilled trips. In later phases, any simulated demand or allocation assumptions need to be documented separately.

| Phase | Scope | Status |
|---|---|---|
| 00 | Project initialization and engineering foundation | Complete |
| 01 | Data acquisition and exploratory data analysis | Complete |
| 02 | Data engineering and reproducible preprocessing | Complete. M02.1–M02.10 accepted on 2026-12-01 following targeted verification and successful Windows/Ubuntu CI. |
| 03 | Statistical forecasting baselines and evaluation methodology | Complete. M03.1-M03.10 accepted on 2026-12-02 following independent review and successful current Windows/Ubuntu CI at 088d2c9. |
| 04 | ML forecasting, uncertainty estimation, and experimental comparison | M04.1 accepted; Stage A M04.2-M04.5 locally complete; M04.6 onward awaiting authorization. |
| 05 | Prediction API, visualization, and analytical dashboard | Directional |
| 06 | Streaming simulation, monitoring, drift detection, and MLOps | Directional |
| 07 | Simulated resource allocation and optimization | Directional |
| 08 | Consolidated research evaluation, technical report, reproducibility, and portfolio presentation | Directional |

Phase 03 follows the [execution plan](plans/phase-03.md), [forecasting specification](forecasting-specification.md) and ADRs 013-015. The owner authorized M03.2-M03.10 local implementation. See the [benchmark report](research/010-phase03-final-benchmark.md) for measured results and the [formal acceptance record](research/013-phase03-formal-acceptance.md) for CI and cleanup evidence.

Phase 04 now follows the [M04.1 plan](plans/phase-04.md), [ML specification](ml-forecasting-specification.md) and ADRs 016-019: global direct-horizon Ridge/LightGBM, causal features, bounded h1 uncertainty, exposed 2025 historical comparison and a separately gated 2026 generalization experiment. M04.1 is formally accepted and Stage A implementation/three bounded pilots are locally verified; see [report 014](research/014-phase04-stage-a-verification.md). M04.6 onward remains gated, and owner-confirmed January-March 2026 non-exposure does not authorize acquisition before M04.9 and freezing. Phases 05 onward remain directional with technology/method choices deferred.

See the [Phase 02 execution plan](plans/phase-02.md), [development log](development-log.md), and [technical debt register](technical-debt.md).
