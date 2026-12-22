# Research and evidence

If you're reading the project for the first time, start with the [consolidated final report](053-flowcast-consolidated-final-report.md) and the [Phase 07 reporting erratum](phase07-reporting-erratum.md). The erratum links the corrected borough totals and their source digests.

| Topic | Main reports |
|---|---|
| Exploratory analysis and target definition | [2025 exploratory analysis](001-exploratory-data-analysis-2025.md) |
| Statistical baselines and late-2025 evaluation | [Statistical benchmark](010-phase03-final-benchmark.md) |
| ML evaluation and uncertainty | [ML benchmark](016-phase04-final-benchmark.md), [uncertainty supplement](019-phase04-validation-uncertainty-supplement.md) |
| Operational replay | [Experiments and controls](028-phase06-operational-experiments.md), [verification and closure](037-phase06-formal-acceptance.md) |
| Simulated capacity allocation | [Prospective protocol](038-phase07-prospective-decision-protocol.md), [completed evaluation](050-phase07-checkpoint-c-completion.md), [verification record](052-phase07-formal-acceptance.md) |

## Verification trail and caveats

- [Final preprocessing verification](007-phase02-final-verification.md) records the target-integrity checks done after an earlier re-audit caught a false pass.
- [Operational integration](027-phase06-monitoring-and-operational-integration-verification.md), [storage refinement](029-phase06-storage-refinement.md), the [revised protocol](030-phase06-resource-constrained-experiment-protocol.md), and the [bounded results](033-phase06-revised-operational-protocol-results.md) cover process recovery, resource-guard stops, and the paused R02 replay.
- The [initial operational review](034-phase06-independent-review.md) rejected the first submission pending fixes; the [focused verification](036-phase06-independent-remediation-verification.md) records how those issues were closed.
- Earlier Phase 07 stops are preserved in Git history: the [withheld P08 retry](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/045-phase07-p08-objective-lock-inspection.md), the [stopped validation](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/047-phase07-corrected-protocol-validation-disposition.md), and the [revised dispositions and memory stop](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/048-phase07-revised-dispositions-execution.md). The [completed decision report](050-phase07-checkpoint-c-completion.md) lists the numerical reference limits, and [timestamp and publication verification](051-phase07-checkpoint-d-remediation.md) covers the later timestamp and dashboard publication fixes.

For the underlying design choices and current contracts, see [architecture decisions](../architecture-decisions.md). For setup, verification, and reproduction commands, see the [reproduction guide](../reproduction-guide.md).
