# Phase 07 final resumption: complete Q1 primary evaluation and reconstructed metrics

Date: 2026-12-10. Owner-authorized final resumption under revised cumulative
ceilings 812 primary/819 secondary/1631 total with96 LPs. **Status: the
complete D00 primary Q1 evaluation is published and independently
reconstructed for the first time; D01 and D02 sensitivities are complete and
verified; the remaining D03–D07, S01 and H01 groups are blocked by an exact
runtime-projection shortfall under the accepted admission method, with the
boundary durably resumable.** No M07.10, Phase08, training, cleanup, push or
merge occurred.

Started clean `development/phase-07` HEAD `2ca1774b...`; main and local
origin/main remain `1fcde7b3...`. All prior seals verified byte-identical,
including the revised-disposition continuation seal
`5a24f8d5...` (77 members).

## 1. Budget reconciliation and immutable amendment

An independent read-only reconciliation from the persistent ledgers and
caches confirmed actual352/359/711 with96 LPs,160 attempted fixed cases and
**460 untouched**, leaving exactly460 primary and460 secondary under the new
ceilings — an exact fit with zero surplus, so no invocation could be consumed
unnecessarily. The immutable budget amendment revision
`88f312e77816cf297ba6b703f9180705b4e6cea33c856f915371f461b4d5d16f` at commit
`fca606d` was published and committed before further native execution
(superseding the unactivated first publication `bff6d8e9`, preserved with its
conservative stale projection disclosed). Two further execution-control
defects were remediated en route with zero native waste: a carry
double-count (the budget amendment's carried value already contains the
predecessor charge; the carry now reads the live journal) and publication
identity instability (group configurations now pin the protocol-defining
disposition amendment rather than each transitive budget revision).

## 2. Research execution

Environmental admission passed after the owner closed the concurrent game
session (3.53GiB available, floor unchanged). Eight supervised segments
(~28 minutes, every worker exit0, peak sampled tree RSS432.6MB, minimum
available4.18GiB, zero guard breaches) consumed **314 primary and 318
secondary MILPs**, completing the D00 group (all93 partitions — the full
Q1 primary evaluation), D01 and D02 (21 partitions each) and publishing the
first3 D03 partitions. Corrected-protocol reference verification ran
throughout with the accepted non-blocking dispositions; every allocation and
evaluation was reused from the layered caches with no scientific
recomputation.

## 3. The runtime-projection stop

The launcher stopped at segment33 when the accepted projection reached
**14,567.33s against the14,400 allowance** with146 primary and146 secondary
reference invocations remaining. The dominant term is the accepted
independent-metric-reconstruction allowance (2,364.23s measured basis,
2,024.10s scaled to the remaining population) plus the remaining references
(~219s) and reserve — an exact shortfall of167.33s under the unchanged
method. No limit was increased, no guard weakened, no projection refined to
force a fit. The remaining boundary is durable and resumable: five
sensitivity groups (D03 remainder and D04–D07), S01 and H01 with146
reference verifications.

## 4. Independent metric reconstruction

All138 published partitions were independently reconstructed (three
verification segments, zero solver or optimization calls, charged to the
journal now at11,413.18s of14,400): per-partition exact integer feasibility,
capacity conservation, adjustment bounds, exact rational objective
reconstruction (20,503 decisions), SQL cross-checks against canonical
observations, pooled per-policy totals and zone-level geography, with
published-evaluation agreement asserted row by row. The aggregate
(completed-groups-metrics.json) covers the completed groups only.

## 5. Complete Q1 primary results (D00, 2,159 epochs, 263 zones)

Denominators exact: 11,059,964 recorded-pickup proxies; 2,159 complete
epochs on common support; separate point-only comparison retained.

| Policy | Served | Coverage | Adjustment | Realized J |
|---|---:|---:|---:|---:|
| P01 static historical | 6,507,342 | 58.8369% | 0 | 6,507,342.0 |
| P02 B05 proportional | 6,932,297 | 62.6792% | 1,483,614 | 6,783,935.6 |
| P03 ML03 proportional | 6,957,062 | 62.9031% | 1,584,722 | 6,798,589.8 |
| P05 B05 exact | 6,757,416 | 61.0980% | 461,950 | 6,711,221.0 |
| P06 ML03 exact | 6,819,258 | 61.6571% | 511,953 | 6,768,062.7 |
| P07 U01 q50 | 6,804,432 | 61.5231% | 494,685 | 6,754,963.5 |
| P08 U01 q90 | 6,721,834 | 60.7763% | 507,334 | 6,671,100.6 |

Paired full-quarter findings on identical support:

- **Forecast contribution (exact algorithm, ML03 minus B05): +61,842 served
  and +56,841.7 realized utility** — the accepted ML03 primary forecast
  outperforms B05 across the complete quarter.
- **Allocation algorithm (exact minus proportional): B05 −174,881 served /
  −72,714.6 J; ML03 −137,804 served / −30,527.1 J.** Proportional allocation
  achieves higher realized utility than exact optimization under both
  forecast sources on the complete quarter — the previously partial negative
  finding is confirmed on complete support. Exact allocations do attain
  higher same-source forecast-objective values (planning column), confirming
  that forecast-objective optimality does not imply realized optimality.
- **Quantile (q50 minus q90): +82,598 served / +83,862.9 J** — marginal q90
  planning underperforms q50, as previously observed on partial support.
  Marginal quantiles remain non-simultaneous; no joint protection is claimed.

Geographical service distribution (zone and borough aggregates for all
policies) is retained in the aggregation record; no demographic fairness
inference is made.

## 6. Reference-verification dispositions across reconstructed partitions

| Disposition | Cases |
|---|---:|
| Corrected-protocol verified (exact F, exact adjustment, certified or recorded certificate) | 305 |
| Historical qualified rows in inherited partitions | 156 |
| Numerical-artifact inconclusive | 12 |
| Witnessed numerical infeasibility (non-blocking, preserved) | 1 |

Cumulative native execution: **666 primary / 677 secondary / 1,343 total
MILPs with96 LPs** against ceilings812/819/1631, leaving146/142/288 for the
remaining146 untouched cases (D03 remainder, D04–D07, S01, H01).

## 7. Remaining owner decisions

1. Authorize completion of the remaining five sensitivity groups, S01 and
   H01 — either a runtime allowance amendment covering the167.33s projected
   shortfall or an explicitly incomplete disposition for those groups.
2. On completion, the remaining comparative analyses (scenario sensitivity
   summary, q10 on its approved support, hindsight regret only where the
   required optimality evidence is established) follow from the same
   verified reconstruction machinery.

Stop heavy execution here under the projection guard with the completed
quarter's results published, verified and honestly reported.
