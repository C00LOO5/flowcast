# Phase 06 formal acceptance and administrative closure

## Current record — product integration and retention verified

Primary PR7 and merged-main CI passed; controlled cache cleanup and post-cleanup integrity
are verified. The exact results below supersede the historical preparation checkpoint.
Final administrative closure is attested only after the closure-record PR/final-main gates
pass and the write-once completion manifest is created. All final identities are bound there.
No Phase07 work is authorized.


**Preparation date:** 2026-12-06. **Technical decision: accepted by owner.** M06.1–M06.9
and M06.10 independent technical verification are accepted following verdict **A — Accept**.
At this preparation checkpoint, hosted CI, regular-merge integration, post-merge checks
and controlled retention verification are **pending**. Phase06 is not yet administratively
closed. Actual outcomes will be added after execution; no future success is assumed.

## Objectives, architecture and accepted capabilities

Phase06 turns historical accepted observations into reproducible local operational
forecasting through controlled simulated event arrival. It reuses frozen scientific
estimators, transformations, statistical controls and the application. Historical source
timestamps, simulated arrival, forecast origin, logical issuance, target, actual computation
and outcome availability remain distinct. The target is recorded fulfilled Yellow Taxi
pickups, not total latent demand or real-time TLC reporting.

Native Python/FastAPI/React with DuckDB/Parquet remains the stack. Standard-library SQLite
WAL/FULL provides a bounded workspace index and one database per run, held host exclusion,
transactional ingestion/publication, immutable snapshot reconstruction, append-only evaluation
and alert history. A headless and HTTP runner share one active simulation/heavy operation.
Lossless v2 payload compression mitigates TD22 without scientific precision loss or destructive
migration of accepted v1 evidence. ADRs024–031 record decisions and limitations.

Deterministic event identities/order and a configurable simulated clock drive duplicate,
delayed, reordered, rejected/quarantined and missing observations. Causal arrival-bound
snapshots retain original ledger cutoffs; inference is outside write transactions, publication
is idempotent on logical keys. Outcomes arrive separately, revise provisional windows until
the unchanged seven-day deadline, and finalize with explicit support and exclusions.

Frozen feature/prediction histogram monitoring, calendar/cohort weighting, base2 JS distance,
paired ML03/B05 error and U01 coverage/width/pinball/crossing diagnostics distinguish data
quality, distribution change, performance, uncertainty and wall-time resource failures.
Durable Pending/Open/Acknowledged/Resolved, recurrence and bounded suppression require
human-reviewed action; there is no automatic training/recalibration/model replacement.

Operations — Simulation is the additive fourth application view. It preserves Explore,
Forecast and Replay, and Evidence and Provenance; bounded loopback/same-origin API controls,
state revisions, command identities, stable pagination and responsive status reads retain
the local resource boundary. Persistent SIMULATED HISTORICAL OPERATION identification,
separate virtual/wall times, explicit support/finality and fault labeling prevent live-feed
claims. No WebSocket/SSE, external infrastructure or frontend redesign was required.

## Ten milestone evidence dispositions

The owner accepts the following technical evidence. Final milestone administrative status
remains conditional on this report's hosted/integration/retention gates.

| Milestone | Delivered scope | Technical acceptance evidence |
|---|---|---|
| M06.1 |Architecture, exact operational/methodological contracts and approvals|Phase06 plan, specifications, ADRs024–028; owner CheckpointA acceptance|
| M06.2 |Deterministic historical replay, event identity/order and simulation clock|Report026, event/clock synthetic tests; accepted source/calendar contracts|
| M06.3 |Stateful ingestion, missingness/quality, checkpoints/recovery|Report026, transactional state tests, independent process fault evidence|
| M06.4 |Scheduled frozen forecasts and immutable prediction ledger|Report026:100992 point forecasts and12624 U01 triples match accepted inference with maximum difference0|
| M06.5 |Delayed outcomes, support-aware rolling evaluation|Report026:21200 metric values match applicable batch calculations; append-only/finality tests|
| M06.6 |Frozen references and feature/prediction/performance/uncertainty monitoring|Report027; frozen activation/bins/cohorts/support/threshold synthetic verification; independent retained calculations|
| M06.7 |Operational health, logs and durable alert lifecycle|Report027; restart/expiry/recurrence/resource evidence; H1/M2 correction and independent closure in036|
| M06.8 |Operations API and fourth dashboard view|Report027, generated/runtime contracts and browser evidence; M1/M3/M4 independent closure in036|
| M06.9 |Prospectively revised bounded primary and thirteen real control/fault cases, reused R01/R04 and synthetic controls|Protocol030, ADR030, report033 and sealed completion evidence; original long-duration work explicitly deferred|
| M06.10 |Independent review, mandatory targeted remediation and focused verification|Original verdictC/report034, corrections035/ADR031, updated independent verdictA/report036; hosted/platform/administrative gates pending here|

## Revised experimental scope and numerical evidence

The accepted prospective [protocol030](030-phase06-resource-constrained-experiment-protocol.md)
retains original R02 `4462215a1cc94d7f810a00546142bb5c` at **355/355 bounded origins,
355/672 original**,840285 predictions,1420 verified publication hashes, C16/phase3.
E9 finalized at its proper deadline; E10–E15 remain provisional/right-censored. All13
revised control/fault cases passed engineering criteria. Original remaining317 origins,
full-prefix drain and original seven-day requirements remain deferred, not completed.
No accepted experiment is resumed for closure. [Report033](033-phase06-revised-operational-protocol-results.md)
retains exact identities, scientific comparisons, support losses, resources and negative results.

| All-zone h1 diagnostic | E9 finalized | E15 provisional |
|---|---:|---:|
| ML03 MAE |3.219617|3.369235|
| B05 MAE |4.256802|4.275966|
| U01 empirical coverage |0.863955|0.857550|
| Mean U01 width |12.398095|12.276723|

The108 feature and36 prediction episodes are **distribution diagnostics**, not observed
predictive failure. No error-degradation or coverage episode opened in the primary.
Overlapping windows are correlated; short faults do not establish two full statistical
windows or general detector sensitivity. All results remain exposed historical operational
evaluations. There is no fresh independent forecasting holdout, calibrated false-positive
rate, production deployment, live TLC availability, exactly-once computation, unqualified
long-term reliability or original672-origin completion claim.

## Independent rejection, remediation and acceptance

The original C rejection remains in034 and its immutable manifest. H1 monitoring recovery,
M1 ownership, M2 suppression retries, M3 polling, M4 chronology and L1 documentation are
**resolved**, independently accepted in036. Six genuine process interruptions and readback
verify the shared monitoring transaction. Committed-command lookup precedes moving-clock
validation; stale starts cannot reserve ownership. Polling recovers boundedly and charts
sort latest revisions by window end without changing API order.

Across14 retained runs, all1008 positive primary observations link to alert history and
independent final streaks match. Historical neutral observations retain incomplete direct
audit linkage; two separate index/run WAL commits do not guarantee cross-database atomicity
under power/storage failure. No material remediation-induced regression was established.

Fresh independent15 targeted/562 combined tests pass; combined coverage92.094581%
(93.932554% statements,86.132644% branches), unchanged90% gate. Ruff/whitespace/locks/165
links pass. Available memory fell below3GiB, so fresh independent full frontend/Chromium/
OpenAPI reruns were withheld. Sealed passing implementation evidence separately supplies
327 scientific/562 combined/175 operational/33 frontend/12 browser tests, strictTypeScript,
build and OpenAPI/runtime contracts. Reused evidence is not fresh independent execution.

## Hosted integration requirements and preparation

Started clean on development/phase-06 at97ad28e84aad7ab48a49f54a51ca808a1e10f7c9;
local and remote main were verified atc308c9ae96b6d624566b572e012d2fb8aaa4bc21. Remote
development/phase-06 did not yet exist. The complete101-file integration diff was retained
and inspected by path/type/size/credential-pattern inventory and integration wiring; no
scientific source/lock or retained binary-data change. Ignore probes confirm local data,
operations, evidence and environments cannot be staged through normal additions.

Existing CI runs Python3.12 science/backend lint/format/coverage on Windows and Ubuntu,
locked environment synchronization, actual OpenAPI export, frontend format/unit/type/build,
and Chromium browser regressions on Linux. Preserve the90% combined statement/branch gate.
No broad CI redesign is planned. Missing required checks must be covered explicitly before
merge. Current local available memory2,733,867,008 bytes is below admission, so no heavy
local suite/browser is launched; appropriate hosted execution will cover withheld gates.

Required next events: normal push, PR to main, mandatory CI for the exact final PR head,
remote-base recheck, regular two-parent merge, safe main synchronization, post-merge CI,
then retention inventory/controlled cleanup and protected verification. Development history
and local/remote branches must remain. Actual PR, run, head and merge identities are pending.

## Protected evidence and resource/debt boundary

Pre-integration verification rehashes332 protected identities; B71, C318 (312 current exact
plus six original Git documentation identities), original review133, remediation154 and
focused verification44 members; all13 case databases and R02 prefixes131/308/332. Original
manifests remain write-once. Later authorized documentation versions are traced to the
matching original Git bytes, never concealed by rewriting historical manifests.

The training ledger remains **55/55**, accepted digest
`293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d`.
Phase05 closure remains
`b8c8b578ca8bac18f174f200a0bec5e2265811b20a460eb23f25f4416979d2bd`.

TD22 storage scalability is mitigated for the revised accepted workload, not unlimited
scale. TD23 environmental memory pressure is mitigated through prepared windows/bounded
fresh workers; its underlying cause remains unresolved, not a permanent software fix.
Separate-WAL, neutral-audit and long-duration deferrals remain explicit. Unrelated debt
stays deferred. All original memory/concurrency/storage/availability guards remain.

## Retention and final administrative gate

Cleanup is authorized only after successful technical integration. The previous
10,863,780,170-byte Phase06 inventory is historical, not a current assumption. Measure
new logical sizes, exact candidates, manifest references, link targets and ownership first.
Preserve accepted scientific/operational/synthetic/review evidence, parked R02, all13 cases,
required sidecars/references/assets, environments, locks and all Git internals. No vacuum,
migration, experiment continuation, destructive Git maintenance or broad pattern deletion.

Only explicitly inventoried, demonstrably disposable workspace artifacts may be removed.
Uncertain/linked/sealed items stay. Record gross removal, net logical change, retained/skipped
paths and post-cleanup integrity, without claiming physical reclamation. Tracked actual
closure results will use a small follow-up documentation PR and the same hosted gates.

The new ignored `data/processed/phase06-closure-v1/` retains preparation/protected evidence,
hosted summaries/logs, PR/merge identities, exact inventory, cleanup results and final state.
Its completion manifest is created **only after** final integration and administrative
verification, with exact member hashes and no overwrite. No Phase07 work is authorized.

## Actual integration and retention verification — 2026-12-06

Acceptance-preparation commit `ab9b6d9d7833d37ee32c92f23e70b2b9a39d1ce3` was normally
pushed on development/phase-06. [PR7](https://github.com/C00LOO5/flowcast/pull/7) passed
[run47645254213](https://github.com/C00LOO5/flowcast/actions/runs/47645254213) at that
exact head, was marked ready, and merged with a regular commit
`b2ba1c484ab2eaa0f9111a5623efcb14cf14ba09`. Its exact parents are accepted main
`c308c9ae96b6d624566b572e012d2fb8aaa4bc21` and that tested PR head. No squash, rebase,
force push or branch deletion occurred. Local main fast-forwarded to origin/main.
[Post-merge run47645934624](https://github.com/C00LOO5/flowcast/actions/runs/47645934624)
passed for that exact merge. Both local and remote development branches remain at ab9b6d9.

| Hosted gate | PR Windows | PR Ubuntu | Merged-main Windows | Merged-main Ubuntu |
|---|---:|---:|---:|---:|
| Scientific tests |327 passed|327 passed|327 passed|327 passed|
| Combined science/backend |562 passed|562 passed|562 passed|562 passed|
| Combined coverage |92.05%|91.65%|92.05%|91.68%|
| Frontend unit/runtime |33 passed|33 passed|33 passed|33 passed|
| Chromium browser |Linux-only policy|12 passed|Linux-only policy|12 passed|

Ruff, Python/frontend formatting, locked uv/npm synchronization, strict TypeScript,
production build and actual OpenAPI export passed on both platforms. Logs and step-level
conclusions are retained, not inferred from a green badge. The unchanged combined90% gate
passed. Cross-lock40-version/12-direct-requirement/frontend consistency was also verified
locally with exact lock hashes. No mandatory check was silently skipped; supported Linux
browser execution is the existing CI policy. Ignored real scientific/operational artifacts
were not uploaded to hosted CI: retained-bundle inference evidence is reused separately.
No concrete CI failure or runtime correction was needed. Local heavy suites were not
repeated merely for documentation changes. Known TestClient/bundle warnings remain debt.

### Exact controlled cleanup

The current inventory was measured after successful product/main integration. Its193.734s
metadata walk inspected221 accepted manifest files and189 historical candidate roots.
Only78 pytest metadata caches and5 empty spill/check namespaces were selected, with no
sealed member, Git internal, reparse point or retained-link target. Exact paths/sizes/file
hashes were durably recorded **before deletion** in commit
`39df9c1cf77910a3f83633f0ff3e8750ff4a4f4e` and the
[retention plan](../plans/phase-06-storage-retention.md). No broad name-pattern deletion.

All83 approved roots are absent;326 cache files and1,171,132 logical bytes were removed.
All106 skipped roots retain their logical bytes/file counts, with individual reasons.
A held workspace host lock covered validation/removal; all ancestors/children rejected
reparses/Git internals, per-file hashes and exclusive-open ownership were verified, and
only files plus non-recursive empty-directory removals were used. No process was killed.
7,443 retained link path/target-text records match before/after, with no traversal into
external targets. Accepted scientific/operational data, sidecars, environments, builds,
source, Git history/temporary garbage and resumable R02 remain protected.

| Logical measurement | Before cleanup | After cleanup |
|---|---:|---:|
| Entire workspace bytes |19,135,985,607|19,135,323,805|
| Workspace files |110161|109844|
| Phase06 bytes |10,945,947,202|10,945,285,400|
| Free disk sample |60,597,518,336|60,598,280,192|

Gross removal1,171,132 minus509,330 bytes of new verification/bookkeeping evidence gives
**net workspace decrease661,802 bytes** during that measurement window. Later closure
records/CI/Git/manifest bytes are additions, counted separately by the final seal. These
are logical sizes and free-space observations, **not an attributed physical-reclamation
claim**. Large ambiguous/linked/Git-bearing fixtures were retained; this was no cleanup
campaign and no scalability or memory fix.

The first pre-cleanup helper stopped on the inventory document while it was uncommitted;
no deletion occurred. The inventory was committed and verification repeated at a stable
head. Normal Windows checkout representation differences are accepted only when the
original raw/filtered Git bytes match the sealed identity and the working content matches
the unchanged current blob; no blanket newline normalization or manifest rewrite.
An initial PowerShell JSON parse rejected empty extension-map keys before any deletion;
using its supported hashtable parsing corrected that helper. Original failed logs/source
are retained. The successful run removed exactly the approved population. An initial UTF-8 source
conversion in the documentation helper also stopped before any tracked edit; explicit
UTF-8 correction restored exact heading matching, with the original helper retained.

### Post-cleanup integrity and milestone disposition

Fresh post-cleanup332 protected identities, all accepted operational members, historical
manifests and original131/308/332 R02 prefixes verify; all13 revised case DBs are unchanged.
Ledger remains55/55 at its accepted digest. Historical-source results at this checkpoint:

- `phase06c-completion-v1/completion-evidence.json`: 318 members; 306 current exact, 7 authorized documentation versions and 5 unchanged-source checkout representations verified against original Git bytes.
- `phase06-independent-review-v1/review-manifest.json`: 133 members; 133 current exact, 0 authorized documentation versions and 0 unchanged-source checkout representations verified against original Git bytes.
- `phase06b-verification-v1/completion-evidence.json`: 71 members; 71 current exact, 0 authorized documentation versions and 0 unchanged-source checkout representations verified against original Git bytes.
- `phase06-targeted-remediation-v1/remediation-manifest.json`: 154 members; 139 current exact, 9 authorized documentation versions and 6 unchanged-source checkout representations verified against original Git bytes.
- `phase06-independent-remediation-verification-v1/verification-manifest.json`: 44 members; 44 current exact, 0 authorized documentation versions and 0 unchanged-source checkout representations verified against original Git bytes.

Further authorized current documentation edits in this follow-up are reconciled against
original Git identities in the closing source proof. No immutable evidence identity is
weakened. Whole R02 remains efb261701d2e1579a096c9813bd596fa840d5e6133ac76054b59e618a04b4c10,
parked355/672 at C16/phase3 with840285 predictions/1420 hashes. E9 final/E10–E15 provisional;
original317 origins/full-prefix drain and original seven-day requirements stay deferred.

All ten milestones have owner-accepted technical evidence and successful primary hosted,
integration and retention verification. Their final administrative acceptance is recorded
in the completion manifest **only after this follow-up documentation PR and final-main CI
also pass**. The report's initial preparation checkpoint remains historical. This avoids
claiming the not-yet-executed final documentation gates, and avoids a circular source-commit/
manifest hash. The seal records the final PR/head/merge/run, clean synchronized main, all
member hashes, actual final storage and no assignment-owned workers. No Phase07 work starts.
