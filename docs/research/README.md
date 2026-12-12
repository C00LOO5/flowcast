# FlowCast research and evidence

Start with the [consolidated final report](053-flowcast-consolidated-final-report.md)
and the [Phase 07 reporting erratum](phase07-reporting-erratum.md). The erratum
links the corrected borough totals and their evidence identities.

| Research | Principal reports |
|---|---|
| Exploratory analysis and target definition | [001](001-exploratory-data-analysis-2025.md) |
| Statistical baselines and historical evaluation | [010](010-phase03-final-benchmark.md) |
| ML evaluation and uncertainty | [016](016-phase04-final-benchmark.md), [019](019-phase04-validation-uncertainty-supplement.md) |
| Operational replay and acceptance | [028](028-phase06-operational-experiments.md), [037](037-phase06-formal-acceptance.md) |
| Decision protocol, results and acceptance | [038](038-phase07-prospective-decision-protocol.md), [050](050-phase07-checkpoint-c-completion.md), [052](052-phase07-formal-acceptance.md) |

## Verification and limitations

- [Final preprocessing verification](007-phase02-final-verification.md) records
  the target-integrity checks after the earlier re-audit and false-pass finding.
- [Operational integration](027-phase06-monitoring-and-operational-integration-verification.md),
  [storage refinement](029-phase06-storage-refinement.md),
  the [revised protocol](030-phase06-resource-constrained-experiment-protocol.md)
  and [bounded results](033-phase06-revised-operational-protocol-results.md)
  document process recovery, resource stops, and the parked R02 replay.
- The [initial operational review](034-phase06-independent-review.md) rejected
  the initial submission pending correction. The
  [focused independent verification](036-phase06-independent-remediation-verification.md)
  records the later disposition and its evidence.
- Phase 07 preserves the
  [withheld P08 retry](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/045-phase07-p08-objective-lock-inspection.md),
  [stopped validation](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/047-phase07-corrected-protocol-validation-disposition.md),
  and [revised dispositions and memory stop](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/048-phase07-revised-dispositions-execution.md).
  The [final decision report](050-phase07-checkpoint-c-completion.md) records the
  reference limits. [Checkpoint D remediation](051-phase07-checkpoint-d-remediation.md)
  records the later timestamp and application publication corrections.

The [architecture decisions](../architecture-decisions.md) link the original ADRs
and current technical contracts. The [reproduction guide](../reproduction-guide.md)
lists supported development, artifact-verification, and reproduction commands.
