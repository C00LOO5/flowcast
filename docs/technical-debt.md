# FlowCast technical debt

Severity reflects potential impact on the implemented system or the planned forecasting dataset. A risk inferred from code inspection is tracked separately from a reproduced failure.

| ID | Severity | Finding and impact | Proposed resolution | Milestone |
|---|---|---|---|---|
| TD-01 | High | Adequate source coverage is undefined. Unobserved activity could be mislabeled as zero during a reporting gap. | Specify the granularity, evidence, and unknown state of coverage. Keep targets unavailable where coverage cannot be established. | M02.6–M02.7 |
| TD-02 | High if reused for modelling | Batch zone-hour output and sensitivity baseline omit the mapped pickup-zone join. Their counts may include special or unknown IDs. | Keep these reports exploratory. Build production aggregation from classified rows and test target population and conservation. | M02.3, M02.6 |
| TD-03 | Medium | The zone ingestion validator accepts a structurally valid but partial reference. Missing rows could misclassify legitimate pickups. | Add a preprocessing reference contract tied to the intended source and scope. Check missing and unexpected identifiers before classification. | M02.3 |
| TD-04 | Medium | Trip validation reads metadata and checks a limited schema. Stage-specific missing columns, type mismatches, and some unreadable row data may only surface downstream. | Validate schemas for selected stages and policies before classifying. Surface scan failures with source context. | M02.3–M02.5 |
| TD-05 | Medium | Concurrent downloads to the same destination can share and interfere with a `.part` file. No failure was reproduced during onboarding. | Use unique staging files and define same-destination publication behavior. Test competing calls and failure cleanup in a separately scoped ingestion change. | Ingestion follow-up. Reassess before M02.9 if the CLI orchestrates downloads. |
| TD-06 | Medium | Exploratory reversal SQL only checks fare and total cancellation. Using it as R3 could exclude ineligible candidates. | Implement the full ADR 005 rules and audit candidate outcomes after eligibility. | M02.5 |
| TD-07 | Low | README marked data acquisition and exploration open even though Phase 01 is complete. | Update README and link the maintained roadmap. Addressed by the documentation update. | Configuration |
| TD-08 | Medium | The EDA notebook hardcodes 2025 DST transition dates. Reusing these rules for other periods could mislabel observations. | Derive transitions from the configured timezone and period. Test a second year and partial periods. | M02.7 |
| TD-09 | Low | Saved HTML and local coverage data report different historical totals. The HTML artifact can be mistaken for the latest run. | Record the generating command, checkout, and run date with reported metrics. Associate HTML reports with their corresponding run. | M02.10 and ongoing |

Sources include the [preprocessing specification](preprocessing-specification.md), [EDA notebook](../notebooks/01_data_exploration.ipynb), [validation code](../src/flowcast/validation.py), [ingestion code](../src/flowcast/ingestion.py), and [research scripts](../scripts/).
