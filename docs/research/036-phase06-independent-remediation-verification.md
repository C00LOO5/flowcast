# Phase 06 focused independent remediation verification

**Recorded:** 2026-12-06. **Updated independent verdict: A — Accept.** The owner
accepts M06.1–M06.9 and M06.10's independent technical verification. Formal phase
closure is conditional on hosted CI, integration and administrative retention verification.
This is a record of the sealed independent review, not another review or fresh execution.

## Original rejection and correction history

The original review at `10a05e4d582167ad4b40ff53f9caea7f1ce164d9` returned **C — Reject
pending material correction**. [Report034](034-phase06-independent-review.md) and its
original sealed evidence preserve that verdict. Corrections at `5060609` (backend
transactions/idempotency and ADR031), `9d00a0c` (polling/chart) and `97ad28e` (records)
are described in [report035](035-phase06-targeted-remediation.md).

The focused verifier began and finished clean at
`97ad28e84aad7ab48a49f54a51ca808a1e10f7c9`, main/origin at
`c308c9ae96b6d624566b572e012d2fb8aaa4bc21`. It found no concrete material
remediation-induced regression within the authorized focused scope.

| Original finding | Independent closure evidence | Disposition |
|---|---|---|
| H1, High: monitoring recovery lost alert observations | Six genuine exit73 checks: before observation, after alert application and after shared commit, each for provisional/finalized first publication. Independent fixture readback matched recovered evidence, streaks, episode history and transitions to uninterrupted controls; two highs open severity2, repeated recovery does not count again. | Resolved |
| M1, Medium: stale start reserved ownership | Fresh stale-A/valid-B, competing live/paused reservations, rollback and HTTP contract tests. Independent readback found one committed B command, zero A commands. Resource admission does not hold the index lock. | Resolved |
| M2, Medium: suppression retry failed after expiry | Fresh identical/changed-body/new-expired checks and independent lifecycle readback. Retry returns the stored result without reactivating expiry; healthy resolution and linked recurrence preserve human-action semantics. | Resolved |
| M3, Medium: transient503 ended polling | Fresh independent current-source Node timer/transport probe:2s running,10s paused,503 recovery, manual429 recovery, coalescing, hidden abort, obsolete response rejection and disposal. Sealed component/real-browser evidence was independently compared, not rerun. | Resolved |
| M4, Medium: chart ran backward in time | Independent immutable SQLite latest-revision query exactly matched all14 timestamps/values per model in sealed R02 browser series. Zero backward segments versus six originally; eight finalized/six provisional rows per model, null gaps/colors retained. Independent source probe verified input order unchanged. | Resolved |
| L1, Low: stale current summaries | Current roadmap/specifications correctly distinguish revised completion, parked original355/672, E9 final/E10–E15 provisional, protocol030 deferrals and TD22/TD23; historical records remain. | Resolved |

## Historical impact and limitations

The independent immutable-reader assessment covers **14 retained runs**. All **1,008
positive primary observations** link to condition-specific alert history:756 feature,
252 prediction, all R02. Recomputed final persistence streaks match363 R02 and187-per-case
conditions; no late first-midnight publication was found. There are4,074 old neutral or
unknown observations without direct transition linkage. Neutral observations may have no
episode, so historical per-observation reconstruction remains incomplete. Positive links,
final streaks, recorded crash phases and unchanged database hashes support retaining the
accepted claims; no historical database was repaired or regenerated.

Monitoring evidence and alert application now share one run-database transaction. Start
admission composes **two separate WAL commits**, run first, with the worker gated until
index commit. Power/storage failure across those commits requires explicit inspection and
existing recovery; no cross-database atomicity guarantee is added. [ADR031](../decisions/031-monitoring-and-command-transaction-boundaries.md)
retains this limit. No exactly-once computation or production reliability claim follows.

## Fresh independent checks versus reused implementation evidence

| Check | Fresh focused independent result |
|---|---|
| Targeted suite |15 passed,22.14s pytest /25.31s managed; six genuine interruptions independently read back|
| Combined scientific/backend suite |562 passed,314.86s pytest /318.72s managed|
| Combined coverage |92.094581%; statements7075/7532=93.932554%; branches2000/2322=86.132644%; unchanged90% combined gate|
| Lightweight source probe |Current TypeScript polling/chart execution passed|
| Ruff, whitespace, locks, links |Passed;294 formatted Python files,165 documentation links, exact lock hashes and40 shared Python versions|

Available memory crossed the3GiB guard during the completed combined run: minimum
2,951,557,120 bytes, sampled process-tree RSS sum936,951,808. The driver refused its next
workload. Subsequent samples stayed below admission; final availability2,377,867,264.
The cause was not attributed solely to FlowCast and no safeguard/system setting changed.

**Fresh full frontend unit, strict TypeScript, build, frontend formatting, Playwright,
real-artifact Chromium and OpenAPI reruns were withheld after that resource stop.**
Additional standalone reproduction/HTTP drivers were also not launched. Separate science
and operational suites were omitted because their populations ran in the fresh combined
suite. These omissions are not passing fresh independent executions.

The passing, identity-verified **implementation evidence** separately records327 scientific,
562 combined,175 operational,33 frontend unit and12 browser tests; strict TypeScript,
production build, formatting and OpenAPI/runtime contracts. The independent frontend
conclusions combine fresh source probes with comparisons to those sealed browser outputs.
Hosted CI must cover the applicable withheld full gates before formal integration.

## Protected identities and experimental claims

The focused review rehashed332 protected identities,71 B members,133 original review
members,154 remediation members, and318 C members (312 current exact plus six authorized
historical documentation identities). All13 case DBs and original R02 prefixes131/308/332
remain exact. R02 database SHA256:
`efb261701d2e1579a096c9813bd596fa840d5e6133ac76054b59e618a04b4c10`.
R02 remains parked355/355 bounded,355/672 original,840285 predictions,1420 hashes at
C16/phase3; E9 final, E10–E15 provisional. Ledger remains55/55 at
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.

TD22 is mitigated within the revised workload/envelope. TD23 is residual shared-memory
pressure, not a permanent software fix. Original317 origins/full-prefix drain and original
seven-day requirements remain deferred. Historical replay is exposed operational evaluation,
not fresh independent forecasting evidence or calibrated detector effectiveness.

## Sealed source and next gate

Full report: `data/processed/phase06-independent-remediation-verification-v1/verification-report.md`.
Its44-member `verification-manifest.json` SHA256 is
`94e6acf1e075ed3a8891631eddec1a877d3dfa28f463264c5f628a0ea2ddc7d6`.
The original review/remediation manifests remain unchanged. No review-owned workload remained.

The owner authorizes hosted CI and regular-merge integration, followed by controlled
retention and administrative closure. Actual outcomes belong in
[formal acceptance037](037-phase06-formal-acceptance.md) and the new write-once closure
manifest. No experiment continuation, scientific change or Phase07 work is authorized.
