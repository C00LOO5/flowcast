# Phase 07 reporting erratum

## Borough service totals

The borough table in the [Checkpoint C completion report](050-phase07-checkpoint-c-completion.md)
and the `borough_service` field in the sealed Phase 07 metrics assigned contiguous
blocks of LocationIDs to boroughs. TLC's official lookup assigns IDs across
boroughs. For example, LocationID 1 is Newark Airport (EWR), 2 is in Queens,
and 4 and 263 are both in Manhattan.

The [corrected data and source identities](phase07-borough-service-correction.json)
sum the retained independent zone-level served and actual vectors using the
official TLC `taxi_zone_lookup.csv`. The lookup covers all 263 modeled IDs exactly
once, including EWR and excluding the special IDs 264 and 265. The table covers
the 2,159 primary Q1 2026 epochs and the corresponding full-support H01
hindsight comparator. Served counts are simulated pickup proxies.

| Borough | Zones | Recorded pickups | P05 served | P06 served | H01 served |
|---|---:|---:|---:|---:|---:|
| Bronx | 43 | 111,654 | 48,327 | 55,165 | 73,160 |
| Brooklyn | 61 | 465,247 | 264,514 | 282,564 | 336,007 |
| EWR | 1 | 1,420 | 580 | 546 | 1,420 |
| Manhattan | 69 | 9,481,852 | 5,799,656 | 5,825,940 | 5,962,443 |
| Queens | 69 | 998,376 | 644,286 | 654,980 | 713,750 |
| Staten Island | 20 | 1,415 | 53 | 63 | 688 |
| **Total** | **263** | **11,059,964** | **6,757,416** | **6,819,258** | **7,087,468** |

The JSON includes all seven physical primary policies and H01. P04 shares the
P06 allocation. Each borough sum agrees exactly with the corresponding sealed
overall served and actual totals.
Forecast metrics, zone-level allocations and outcomes, overall service coverage
and realized utility, common-support populations, and hindsight and regret
results are unchanged. The dashboard reads zone-level decision publications
and the official geography. The existing figures use overall decision
utility, forecast error, and activity-tier interval coverage.

## Realized utility transcription

For `D00` and the `B05` forecast, the realized utility difference between exact
and proportional allocation (`P05 - P02`) is **−72,714.6 J** (exactly
`-363573/5`). This supersedes the `−36,357.3 J` figure in the
[formal acceptance report](052-phase07-formal-acceptance.md) and agrees with
the original sealed metric and the
[consolidated final report](053-flowcast-consolidated-final-report.md).

The two historical reports and the sealed metrics retain their original
identities. The correction used existing evidence and required zero solver,
forecast, or training calls. See the [reproduction guide](../reproduction-guide.md#workflow-c--inspect-and-verify-existing-scientific-results)
for the consolidation command.
