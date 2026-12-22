# Phase 07 reporting erratum

## Borough service totals

The borough table in the [Checkpoint C completion report](050-phase07-checkpoint-c-completion.md) and the `borough_service` field in the sealed Phase 07 metrics assigned contiguous blocks of `LocationID`s to boroughs. TLC's official lookup doesn't work that way: IDs are scattered across boroughs (for instance, `LocationID` 1 is Newark Airport, 2 is in Queens, and both 4 and 263 are in Manhattan).

The [corrected JSON and source digests](phase07-borough-service-correction.json) sum the retained zone-level served and actual vectors using the official TLC `taxi_zone_lookup.csv`. That lookup maps all 263 modeled IDs exactly once, including Newark (`EWR`) and excluding special IDs 264 and 265. Totals cover the 2,159 primary Q1 2026 epochs plus the matching full-support `H01` hindsight run. Served counts are simulated pickup proxies.

| Borough | Zones | Recorded pickups | P05 served | P06 served | H01 served |
|---|---:|---:|---:|---:|---:|
| Bronx | 43 | 111,654 | 48,327 | 55,165 | 73,160 |
| Brooklyn | 61 | 465,247 | 264,514 | 282,564 | 336,007 |
| EWR | 1 | 1,420 | 580 | 546 | 1,420 |
| Manhattan | 69 | 9,481,852 | 5,799,656 | 5,825,940 | 5,962,443 |
| Queens | 69 | 998,376 | 644,286 | 654,980 | 713,750 |
| Staten Island | 20 | 1,415 | 53 | 63 | 688 |
| **Total** | **263** | **11,059,964** | **6,757,416** | **6,819,258** | **7,087,468** |

The JSON file covers all seven physical primary policies and `H01` (`P04` aliases `P06`). Each borough sum matches the sealed overall served and actual totals exactly.

Forecast metrics, zone-level allocations, overall coverage and realized utility, common-support sets, and hindsight regret are all unaffected. The dashboard reads the zone-level publications and official geometry directly, and the published figures plot overall utility, forecast error, and activity-tier interval coverage.

## Realized utility transcription

For `D00` with the `B05` forecast, exact minus proportional realized utility (`P05 - P02`) is **−72,714.6 J** (exact value `-363573/5`). That corrects the `−36,357.3 J` figure printed in the [formal acceptance report](052-phase07-formal-acceptance.md) and matches both the sealed metric and the [consolidated final report](053-flowcast-consolidated-final-report.md).

The two earlier reports and the sealed metrics stay unchanged as historical records. Building this erratum reused existing evidence with zero solver, forecast, or training calls. See the [reproduction guide](../reproduction-guide.md#workflow-c--inspect-and-verify-existing-scientific-results) for the consolidation command.
