# Phase 07 Checkpoint C completion: complete frozen decision research and independent reconstruction

Date: 2026-12-10. **Status: M07.9 and Checkpoint C are complete — all 10 frozen
experiment groups (`D00`–`D07`, `S01`, `H01`) and all 351 partitions (35,380
physical policy-epoch decisions) are published and independently reconstructed
within the owner-authorized 18,000-second cumulative runtime ceiling and
unchanged 812/819/1,631 MILP ceilings.** No M07.10 independent review, Phase 08,
new training, recalibration, cleanup, push or merge occurred.

## 1. Final execution, runtime, and invocation accounting

Following the progress-aware projection correction (`2fa6050`, amendment
`c2a3c5a3...`) and owner authorization of the 18,000-second (5-hour) cumulative
runtime ceiling (`8d12ddde...` at commit `b805216`), fresh admission passed at
`16,014.00s < 18,000s` (`3.684 GiB` available). Segment 35 advanced `D05` to
8/21 partitions and consumed `2/2` MILPs before `external_worker_resource_guard`
terminated it cleanly at `84.08s` under TD23 host memory pressure (`2.944 GiB <
3.0 GiB` floor). After host memory recovered (`5.769 GiB`), segment 36 hit
`FileExistsError` on the uncompleted `D05/day-20260203-00` staging directory;
`cleanup_interrupted_partitions` (`9643e4a`) cleared the incomplete staging
without losing any invocation or scientific state. Segments `37`–`44` then
completed `D05`–`D07`, `S01`, and `H01` with zero guard breaches (`minimum_available >= 5.26 GiB`, peak worker tree RSS `412.1 MB`).

| Scope | Primary | Secondary | Total MILP | LP |
|---|---:|---:|---:|---:|
| Historical before corrected-protocol arc | 338 | 339 | 677 | 96 |
| Validation matrix (`phase07c-overnight-v1`) | 14 | 16 | 30 | 0 |
| Successor research (`phase07-final-v4`, incl. 4 seg-20 boundary secondaries) | 460 | 464 | 924 | 0 |
| **Final cumulative actual** | **812** | **819** | **1,631** | **96** |
| **Owner-approved cumulative ceilings** | **812** | **819** | **1,631** | **96** |

- **Remaining invocation authorization:** `0` primary / `0` secondary / `0` LP (exact fit with zero surplus).
- **Final cumulative guard charge:** **`13,941.07s` of `18,000s`** (leaving `4,058.93s` unused), covering all research execution, `300s` interruption reserve from segment 35, and independent metric reconstruction across all 351 partitions (`221.81 + 170.88 + 1.39 + 91.45 + ~197s`).

## 2. Independent metric reconstruction

All `351` published partitions (`138` previously reconstructed in
`phase07c-final-execution-v1/independent-metrics` whose partition SHA-256 hashes
were verified without repetition + `213` newly reconstructed in
`phase07c-completion-v1/independent-metrics`) passed independent verification:
exact integer feasibility, capacity conservation, adjustment bounds, **`35,380`
exact rational objective reconstructions**, SQL cross-checks against canonical
observations, pooled per-policy totals, zone/borough geography, and complete
620-case reference-disposition accounting (`final-experiment-metrics.json`, zero
solver or optimization calls).

## 3. Complete Q1 primary results (`D00`, 2,159 epochs, 263 zones)

Exact denominator: `11,059,964` recorded-pickup proxies (`567,817` zone-hour
keys per logical policy). Separate point-only support matches on all `2,159`
epochs for `P01`–`P06`.

| Policy | Served | Coverage | Adjustment | Realized Utility J |
|---|---:|---:|---:|---:|
| `P01` static historical | 6,507,342 | 58.8369% | 0 | 6,507,342.0 |
| `P02` B05 proportional | 6,932,297 | 62.6792% | 1,483,614 | 6,783,935.6 |
| `P03` ML03 proportional | 6,957,062 | 62.9031% | 1,584,722 | 6,798,589.8 |
| `P05` B05 exact | 6,757,416 | 61.0980% | 461,950 | 6,711,221.0 |
| `P06` ML03 exact (`P04` alias) | 6,819,258 | 61.6571% | 511,953 | 6,768,062.7 |
| `P07` U01 q50 | 6,804,432 | 61.5231% | 494,685 | 6,754,963.5 |
| `P08` U01 q90 | 6,721,834 | 60.7763% | 507,334 | 6,671,100.6 |
| `H01` hindsight (noncausal) | 7,087,468 | 64.0822% | 580,126 | 7,029,455.4 |

## 4. Sensitivity experiments (`D01`–`D07`, 503 epochs each)

| Scenario | Parameters (Cap / Budget / Penalty) | `ML03 − B05` Exact (Served / J) | Exact − Prop B05 (Served / J) | Exact − Prop ML03 (Served / J) |
|---|---|---:|---:|---:|
| `D01` scarce capacity | 2,775 / 693 / 0.1 | +3,967 / +3,739.8 | −19,813 / −3,188.8 | **−15,759 / +2,204.3** |
| `D02` expanded capacity | 5,550 / 1,387 / 0.1 | +34,222 / +31,078.0 | −64,926 / −36,115.5 | −40,345 / −11,489.8 |
| `D03` high capacity | 6,938 / 1,734 / 0.1 | +33,788 / +31,641.4 | −58,062 / −22,081.8 | −44,318 / −6,506.6 |
| `D04` zero adjustment | 4,163 / 0 / 0.1 | 0 / 0.0 | 0 / 0.0 | 0 / 0.0 |
| `D05` loose budget | 4,163 / 2,081 / 0.1 | +13,644 / +12,374.3 | −49,109 / −21,033.5 | −38,059 / −8,004.8 |
| `D06` zero penalty | 4,163 / 1,040 / 0.0 | +12,672 / +12,672.0 | −44,529 / −44,529.0 | −32,696 / −32,696.0 |
| `D07` high penalty | 4,163 / 1,040 / 0.5 | +11,429 / +5,184.0 | **−47,908 / +78,945.5** | **−37,318 / +95,212.0** |

Key sensitivity observations on identical support:
- **Forecast contribution:** `ML03` improves realized net utility over `B05` across every nonzero-budget scenario (`D00`–`D03`, `D05`–`D07`).
- **Exact vs proportional allocation:** Proportional allocation uses roughly `3x`–`3.8x` more adjustment volume (`345k`–`615k` vs `64k`–`237k` in sensitivities) to serve more pickups; under `penalty = 0.0` (`D06`) or `0.1` (`D00`, `D02`, `D03`, `D05`) it outperforms exact in realized utility (a confirmed negative finding for exact optimization's forecast-objective mismatch), whereas under **scarce capacity with `ML03` (`D01`: `+2,204.3 J`)** and **high adjustment penalty (`D07`: `+78,945.5 J` B05, `+95,212.0 J` ML03)** exact optimization outperforms proportional in realized utility by avoiding large adjustment costs.

## 5. Marginal-quantile comparison (`S01` vs `D00` on identical 503-epoch support)

| Policy | Served | Coverage | Adjustment | Realized Utility J |
|---|---:|---:|---:|---:|
| `P07` (`q50`) | 1,614,208 | 60.8120% | 119,449 | 1,602,263.1 |
| `S01` (`q10`) | 1,601,955 | 60.3504% | 150,132 | 1,586,941.8 |
| `P08` (`q90`) | 1,591,100 | 59.9415% | 112,502 | 1,579,849.8 |

`q50` outperforms both `q10` (`+12,253` served, `+15,321.3 J`) and `q90`
(`+23,108` served, `+22,413.3 J`), while `q10` outperforms `q90` (`+10,855`
served, `+7,092.0 J`). Marginal quantiles remain non-simultaneous; no joint
spatial protection is claimed.

## 6. Hindsight benchmark (`H01`) and valid regret

On the full `2,159`-epoch support (where `H01` uses the mathematically proven
globally optimal exact specialized algorithm, additionally verified by the
independent MILP reference on all `115` fixed `H01` reference epochs and
reconstructed rationally on all `2,159` epochs; `2,044` epochs were not
reference-checked): `H01` serves `7,087,468` (`64.0822%`) with `580,126`
adjustment and `7,029,455.4` realized J. Causal regret (`H01 − policy` utility)
ranks `P03` (`230,865.6 J`) < `P02` (`245,519.8 J`) < `P06` (`261,392.7 J`) <
`P07` (`274,491.9 J`) < `P05` (`318,234.4 J`) < `P08` (`358,354.8 J`) < `P01`
(`522,113.4 J`). On the strictly MILP-verified `115`-epoch `H01` subset (`115/115`
verified, `0` unverified), `H01` attains `337,369` served (`332,511.0 J`) with the
exact same policy ranking (`P03` `15,402.9 J` < `P02` `16,934.1 J` < `P06`
`19,073.8 J` < `P07` `21,089.0 J` < `P05` `25,011.1 J` < `P08` `26,229.4 J` <
`P01` `43,722.0 J`).

## 7. Geographical distribution and reference-verification census

- **Borough totals (`D00`, `11,059,964` actual pickups):** `Manhattan` `1,265,257` (`P05` `887,613`, `P06` `915,947`, `H01` `1,024,529`), `Bronx` `1,232,240` (`800,278` / `819,428` / `867,251`), `Brooklyn` `4,019,448` (`2,417,345` / `2,430,638` / `2,497,856`), `Queens` `4,054,656` (`2,376,157` / `2,376,997` / `2,415,651`), `EWR` `4,326` (`1,748` / `1,949` / `2,371`), `Staten Island` `484,037` (`274,275` / `274,299` / `279,810`). No demographic fairness inference is made.
- **Complete 620-case reference-verification census:**
  - `451` corrected-protocol **verified** (`D00`: 294, `D01`: 3, `D02`–`D07`: 6 each, `S01`: 3, `H01`: 115)
  - `156` historical qualified (`D00` inherited partitions)
  - `12` numerical-artifact inconclusive (`D00`: 9, `D01`: 3)
  - `1` witnessed numerical infeasibility (`D00` `P08` `2026-03-15T04:00:00Z`, `day-20260315-00`, non-blocking preserved; the earlier `2026-02-08T05Z` case was recovered and verified under the corrected protocol)
  - **`0` genuine counterexamples, `0` native timeouts.**

## 8. Limitations and Checkpoint D readiness

Residual floating-point MILP tolerance artifacts (`12` inconclusive, `1`
witnessed numerical infeasibility), historical qualified secondaries (`156`),
`2,044` non-reference-checked `H01` epochs, TD23 host shared-memory pressure,
and non-simultaneous marginal quantiles remain explicitly documented limitations.
**M07.9 and Checkpoint C are complete and sealed; ready for separate
owner-authorized M07.10 independent verification (Checkpoint D).**
