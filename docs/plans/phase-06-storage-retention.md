# Phase 06 storage and retention — formal acceptance and controlled closure

## Verified cleanup outcome — 2026-12-06

Primary PR7/run47645254213 and merge b2ba1c4/run47645934624 passed all required hosted
checks. Cleanup removed83 exact approved roots /326 pytest-cache files /1,171,132 logical
bytes. All106 retained roots remain unchanged, all7443 retained link texts match and all
post-cleanup scientific/operational/manifests/prefix/ledger checks pass. No Git, scientific,
operational, sealed-evidence, dependency-environment or required-asset deletion; no reparse
traversal. The exact pre-deletion inventory below remains an historical approval record.

Fresh cleanup-window workspace19,135,985,607→19,135,323,805 bytes, Phase06
10,945,947,202→10,945,285,400. Net decrease661,802 bytes differs from gross1,171,132 by
509,330 bytes of added retained bookkeeping. Free disk60,597,518,336→60,598,280,192 bytes
is observational; no physical-reclamation attribution. Later closing records/seal add
further bytes. Exact retained/skipped reasons and removal evidence are in phase06-closure-v1.
Final closure attestation follows the required record PR/main CI, then the write-once seal.


## Controlled closure cleanup inventory — 2026-12-06, before deletion

Primary PR7 merged regularly atb2ba1c484ab2eaa0f9111a5623efcb14cf14ba09. Exact PR run
47645254213 and merged-main run47645934624 passed Windows/Ubuntu and required frontend,
OpenAPI/runtime/lock/browser gates. Cleanup is admitted only after those actual results.
Read-only inventory measured workspace19,132,045,150 logical bytes /110159 files and
Phase06 aggregate10,942,034,986 bytes; free60,601,466,880. Inventory output itself and later
proofs are excluded from that snapshot. Full metadata inventory took193.734s; not a model
workload or memory profile. Native preflight remains below3GiB for heavy work; no local
scientific/frontend/Chromium workload is started.

The explicit owner disposal authority covers the following83 exact paths only:78 verified
pytest metadata caches and5 empty spill/check namespaces, total1,171,132 logical bytes.
Every cache contains only pytest README/tag/ignore/node-id/failure/step cache files.
All are reproducible; none is a sealed member, a retained link target, operational database,
scientific publication, environment, required application asset or Git internal. This is
not a naming-pattern deletion rule. Exact file hashes/sizes and role checks are in
`data/processed/phase06-closure-v1/cleanup-approved-paths.json`.

106 other inventoried roots are retained: Git internals, reparse points, sealed references
or uncertain browser/diagnostic evidence. The221 accepted manifest files were inspected
for member references. Latest independent/remediation fixtures with links stay. No Git
maintenance, accepted DB migration/vacuum or experiment continuation. Ownership/locks,
containment, complete per-file hashes and protected identities must be rechecked immediately
before deletion. Results below will distinguish actual removal from this approved projection.

| Exact approved workspace-relative path | Pre-cleanup logical bytes | Purpose |
|---|---:|---|
| `data/tmp/phase06` | 0 | Empty temporary namespace |
| `data/tmp/phase06-targeted-remediation-browser-spill` | 0 | Empty temporary namespace |
| `data/tmp/phase06-targeted-remediation-checks` | 0 | Empty temporary namespace |
| `data/tmp/phase06b-accepted-final-cache` | 43421 | Pytest metadata cache |
| `data/tmp/phase06b-cli-final-cache` | 1764 | Pytest metadata cache |
| `data/tmp/phase06b-final-combined-cache` | 43617 | Pytest metadata cache |
| `data/tmp/phase06b-final-controls-cache` | 8753 | Pytest metadata cache |
| `data/tmp/phase06b-final-exact-combined-cache` | 43617 | Pytest metadata cache |
| `data/tmp/phase06b-final-scientific-cache` | 29799 | Pytest metadata cache |
| `data/tmp/phase06b-final-state-targeted-cache` | 3011 | Pytest metadata cache |
| `data/tmp/phase06b-final-targeted-cache` | 532 | Pytest metadata cache |
| `data/tmp/phase06b-final-targeted-cache-02` | 8834 | Pytest metadata cache |
| `data/tmp/phase06b-foundation-targeted-cache` | 6100 | Pytest metadata cache |
| `data/tmp/phase06b-index-thread-after-cache` | 3126 | Pytest metadata cache |
| `data/tmp/phase06b-index-thread-before-cache` | 772 | Pytest metadata cache |
| `data/tmp/phase06b-instrumentation-cache` | 2821 | Pytest metadata cache |
| `data/tmp/phase06b-m062-cache` | 3365 | Pytest metadata cache |
| `data/tmp/phase06b-m062-combined-native-cache` | 40147 | Pytest metadata cache |
| `data/tmp/phase06b-m062-science-cache` | 29799 | Pytest metadata cache |
| `data/tmp/phase06b-m063-cache` | 1675 | Pytest metadata cache |
| `data/tmp/phase06b-m064-cache` | 1635 | Pytest metadata cache |
| `data/tmp/phase06b-m064-cache-02` | 1505 | Pytest metadata cache |
| `data/tmp/phase06b-m065-cache` | 1449 | Pytest metadata cache |
| `data/tmp/phase06b-m065-cache-02` | 1154 | Pytest metadata cache |
| `data/tmp/phase06b-recovery-targeted-cache` | 2770 | Pytest metadata cache |
| `data/tmp/phase06b-resource-restart-cache` | 629 | Pytest metadata cache |
| `data/tmp/phase06b-review-targeted-cache` | 2933 | Pytest metadata cache |
| `data/tmp/phase06b-runner-cache` | 2098 | Pytest metadata cache |
| `data/tmp/phase06b-targeted-coverage-cache` | 6523 | Pytest metadata cache |
| `data/tmp/phase06c-api-native-cache` | 1200 | Pytest metadata cache |
| `data/tmp/phase06c-api-native-cache-02` | 963 | Pytest metadata cache |
| `data/tmp/phase06c-api-shutdown-cache` | 1086 | Pytest metadata cache |
| `data/tmp/phase06c-codec-cache` | 8753 | Pytest metadata cache |
| `data/tmp/phase06c-combined-cache-01` | 47514 | Pytest metadata cache |
| `data/tmp/phase06c-combined-envelope-final-cache` | 49746 | Pytest metadata cache |
| `data/tmp/phase06c-combined-final-cache` | 47954 | Pytest metadata cache |
| `data/tmp/phase06c-combined-policy-final-cache` | 49738 | Pytest metadata cache |
| `data/tmp/phase06c-combined-readmission-final-cache` | 49738 | Pytest metadata cache |
| `data/tmp/phase06c-combined-remediation-cache` | 48197 | Pytest metadata cache |
| `data/tmp/phase06c-combined-resource-final-cache` | 48197 | Pytest metadata cache |
| `data/tmp/phase06c-completion-combined-after-inventory-cache` | 54058 | Pytest metadata cache |
| `data/tmp/phase06c-completion-combined-cache` | 52827 | Pytest metadata cache |
| `data/tmp/phase06c-completion-inventory-supervisor-cache` | 3406 | Pytest metadata cache |
| `data/tmp/phase06c-completion-inventory-targeted-cache` | 2051 | Pytest metadata cache |
| `data/tmp/phase06c-completion-operational-after-inventory-cache` | 19390 | Pytest metadata cache |
| `data/tmp/phase06c-completion-operational-cache` | 18159 | Pytest metadata cache |
| `data/tmp/phase06c-completion-scientific-after-inventory-cache` | 29799 | Pytest metadata cache |
| `data/tmp/phase06c-completion-scientific-cache` | 29799 | Pytest metadata cache |
| `data/tmp/phase06c-continuation-v2-combined-cache` | 49859 | Pytest metadata cache |
| `data/tmp/phase06c-continuation-v2-correction-cache` | 2066 | Pytest metadata cache |
| `data/tmp/phase06c-continuation-v2-correction-cache-02` | 1933 | Pytest metadata cache |
| `data/tmp/phase06c-continuation-v2-scientific-cache` | 29799 | Pytest metadata cache |
| `data/tmp/phase06c-deep-monitors-cache` | 4467 | Pytest metadata cache |
| `data/tmp/phase06c-deep-monitors-cache-02` | 4076 | Pytest metadata cache |
| `data/tmp/phase06c-focused-final-cache` | 5772 | Pytest metadata cache |
| `data/tmp/phase06c-integrated-cache` | 11429 | Pytest metadata cache |
| `data/tmp/phase06c-interventions-target-02-cache` | 1728 | Pytest metadata cache |
| `data/tmp/phase06c-interventions-target-03-cache` | 1837 | Pytest metadata cache |
| `data/tmp/phase06c-interventions-target-cache` | 1728 | Pytest metadata cache |
| `data/tmp/phase06c-monitors-cache` | 4296 | Pytest metadata cache |
| `data/tmp/phase06c-monitors-cache-02` | 4044 | Pytest metadata cache |
| `data/tmp/phase06c-operational-envelope-final-cache` | 15078 | Pytest metadata cache |
| `data/tmp/phase06c-operational-last-cache` | 13529 | Pytest metadata cache |
| `data/tmp/phase06c-rcp-combined-cache` | 52236 | Pytest metadata cache |
| `data/tmp/phase06c-rcp-scientific-cache` | 29799 | Pytest metadata cache |
| `data/tmp/phase06c-readmission-target-02-cache` | 3783 | Pytest metadata cache |
| `data/tmp/phase06c-readmission-target-cache` | 3783 | Pytest metadata cache |
| `data/tmp/phase06c-recovery-cache` | 5880 | Pytest metadata cache |
| `data/tmp/phase06c-reference-cache` | 4545 | Pytest metadata cache |
| `data/tmp/phase06c-resource-constrained-native-security-cache` | 644 | Pytest metadata cache |
| `data/tmp/phase06c-resource-constrained-operational-native-cache` | 17568 | Pytest metadata cache |
| `data/tmp/phase06c-resource-constrained-scope-cache` | 2191 | Pytest metadata cache |
| `data/tmp/phase06c-resource-constrained-scope-cache-02` | 3961 | Pytest metadata cache |
| `data/tmp/phase06c-resource-constrained-scope-final-cache` | 3961 | Pytest metadata cache |
| `data/tmp/phase06c-resource-constrained-scope-parking-cache` | 1010 | Pytest metadata cache |
| `data/tmp/phase06c-resource-constrained-spill` | 0 | Empty temporary namespace |
| `data/tmp/phase06c-resource-remediation-02-cache` | 1337 | Pytest metadata cache |
| `data/tmp/phase06c-resource-remediation-cache` | 1468 | Pytest metadata cache |
| `data/tmp/phase06c-retry-supervisor-cache` | 1124 | Pytest metadata cache |
| `data/tmp/phase06c-retry-supervisor-final-cache` | 1124 | Pytest metadata cache |
| `data/tmp/phase06c-scientific-cache` | 29799 | Pytest metadata cache |
| `data/tmp/phase06c-spill` | 0 | Empty temporary namespace |
| `data/tmp/phase06c-storage-cache` | 854 | Pytest metadata cache |


## Current status — owner technical acceptance, integration pending

The owner accepts independent verdict **A — Accept**, all six resolved findings and
M06.1–M06.10 technical evidence. Hosted Windows/Ubuntu/frontend/browser/OpenAPI gates,
regular-merge integration, post-merge checks and retention verification remain mandatory
before administrative closure. Original R02 stays parked355/355 bounded,355/672 original,
840285 predictions/1420 hashes at C16 phase3; E9 final, E10–E15 provisional. All13 revised
cases passed engineering criteria. Original317 origins/full-prefix drain and original
seven-day requirements remain deferred under protocol030. No experiment resumes here.
TD22 is mitigated within this workload; TD23 underlying environmental memory pressure
remains unresolved. Separate-WAL power-loss and historical neutral-audit limitations stay.
Ledger55/55; scientific identities, thresholds/references and resource guards unchanged.
The original rejection and remediation history remain. No Phase07 work is authorized.

[Focused independent acceptance036](../research/036-phase06-independent-remediation-verification.md); [formal acceptance037](../research/037-phase06-formal-acceptance.md).

Cleanup has not begun. Inventory/deletion admission occurs only after successful technical
integration. The exact disposable list, protected references, link/lock/ownership checks
and actual removal/net-change results will be retained in phase06-closure-v1.

Earlier dated checkpoints below retain their historical scope.

## Latest targeted-remediation inventory — 2026-12-06

Revised M06.9 is complete under protocol030; original R02 remains parked355/672,
E9 final/E10–E15 provisional. M06.10 mandatory targeted corrections are implemented and
locally verified; Phase06 is not formally accepted. Earlier dated inventories below are
historical, including their former resume instructions; this assignment must not resume R02.

`data/processed/phase06-targeted-remediation-v1/retention-inventory.json` inventories
all immediate `data/processed/phase06*`, `data/tmp/phase06*` and operational Phase06 roots,
including independent-review and remediation names. Logical aggregate at snapshot:
10,863,659,308 bytes; new assignment roots275,584,388 bytes; free disk60,686,450,688.
No reparse traversal, allocation/recovered-space claim or removal. The snapshot output
itself, later closing proofs and seal are excluded and accounted separately by the new
manifest. Aggregate remains below the unchanged20GiB cap; no new experiment admission.

### New retained roots at the snapshot

| Path | Logical bytes | Files |
|---|---:|---:|
| `data/processed/phase06-targeted-remediation-v1` | 8544954 | 125 |
| `data/tmp/phase06-targeted-remediation-browser-spill` | 0 | 0 |
| `data/tmp/phase06-targeted-remediation-checks` | 0 | 0 |
| `data/tmp/phase06-targeted-remediation-final-02-targeted` | 3211271 | 42 |
| `data/tmp/phase06-targeted-remediation-final-20261206-02-combined` | 70240923 | 1424 |
| `data/tmp/phase06-targeted-remediation-final-20261206-02-operational` | 55456743 | 229 |
| `data/tmp/phase06-targeted-remediation-final-20261206-combined` | 70052003 | 1420 |
| `data/tmp/phase06-targeted-remediation-final-20261206-operational` | 55268326 | 225 |
| `data/tmp/phase06-targeted-remediation-final-20261206-scientific` | 12810168 | 1066 |

The processed root retains original-mechanism before/after reproductions, tiny isolated
SQLite fixtures, genuine crash regressions, historical monitoring assessment,14-point/model
chart parity, four desktop/narrow screenshots, isolated production bundle, frontend and
Python gate logs/coverage/native samples, negative attempts, protection/prefix proofs and
source/evidence seal. No duplicate accepted database or full feature matrix was created.
All new test roots are disposable regeneration candidates **retained**, not a deletion
approval. Regenerate targeted fixtures with the recorded pytest commands and a new unique
basetemp; run `run_checks.py`/browser helpers only with fresh exclusive output names.
Do not overwrite old proofs or re-run historical simulations to reproduce this verification.
All pre-existing candidates and Git objects remain; zero bytes were deleted/recovered.

The original accepted DBs/logs/references and scientific publications remain exact. Existing
20GiB aggregate,7.75GiB R02 DB+WAL,30/20GiB disk, log/evidence/RAM/concurrency limits remain.
TD22 is accepted refinement/envelope; TD23 remains residual shared-memory sensitivity.
See [remediation035](../research/035-phase06-targeted-remediation.md) and
[ADR031](../decisions/031-monitoring-and-command-transaction-boundaries.md).

## Latest quiescent retention at308 origins — 2026-12-05

`data/processed/phase06c-resource-constrained-v1/storage-inventory-at-308.json` measures
all immediate Phase06 roots, including legacy names, at09:56:52Z. Exact logical total
5212417435 bytes; free66604744704. Its own output and later sealing additions are excluded
and explicitly recorded separately; no links traversed or files removed. Operational
root3253412912 bytes includes unchanged accepted runs/references and current R02 database
1642622976/WAL0 bytes. New processed evidence7229506 bytes/43 files and raw checks869765/
21 files at measurement. These are timestamped measurements, not future growth claims.

Retain all three primary attempt manifests/resource series, resource recurrence evidence,
scope/policy/config identities, original131/full308 prefix seals,1232 publication hashes,
snapshot reconstruction, protected/accepted-manifest checks, six provisional monitoring
windows, coverage and supervisor stop logs. No C12/new fault database exists. Accepted
R01/R04/synthetic evidence remains reused and unchanged. No new browser screenshots.
Full-prefix seal generation source is retained under the checks root; verification
helpers operate read-only to fresh destinations. Resume only the same R02 after owner
review/fresh resource admission; do not regenerate or replace it.

All prior/new fixture candidates below remain retained. No cleanup campaign, accepted
evidence deletion or Git maintenance occurred. The20GiB aggregate/7.75GiB R02 ceilings
and twofold margin remain; memory, not storage, stopped the run. [Report031](../research/031-phase06-resource-constrained-continuation-results.md)
and the final completion manifest retain current-versus-historical measurements and
exact sealed member identities. Earlier inventories retain their original scope/times.

## Resource-constrained execution inventory at236 origins

Read-only logical inventory is retained under
`data/processed/phase06c-resource-constrained-v1/storage-inventory-at-236.json` and the
more inclusive `readmission-after-regression-at-236.json`. The latter explicitly includes
legacy `data/processed/phase06-m069-continuation-v1` (26936 bytes),
`data/tmp/phase06-m069-checks` (1200 bytes), and `data/tmp/phase06` beyond the earlier
B/C prefix scan. Exact aggregate4920609439 bytes, excluding that output itself; free
66894176256 bytes. These are timestamped checkpoint measurements, not static final sizes.
Whole workspace12964807236 logical bytes/94750 files,5317 reparse entries skipped;
not filesystem allocation, physical recovery or an additional accepted-phase audit.

Retain same R02 database1353973760/WAL0 bytes and all accepted B/C/prior continuation
evidence. The new evidence root4090140 bytes/27 files at this checkpoint contains
attempt/config/source identities, original131-prefix proofs, publication/snapshot checks,
resource time series, activation/monitoring summaries, coverage and preservation reports.
It grows as explicitly managed new attempts are recorded. No duplicate whole database,
full feature matrix or per-origin output archive is retained. No new browser screenshots;
accepted unchanged Operations-view evidence remains in the previous C root.

New disposable regeneration candidates remain retained: scientific fixtures12806030 bytes,
combined fixtures67024929, operational native fixtures52237219, scope final20282638,
scope tests19131661 and corrected scope tests20282638. Exact paths/counts/other caches
are enumerated in the JSON root records; no deletion approval or cleanup is implied.
Raw verification logs/coverage files under the resource-constrained checks root855175
bytes at checkpoint are evidence, not proposed cleanup. Regenerate tests with the
existing isolated scientific/backend Python and the recorded pytest commands, fresh
ignored basetemp/cache names; historical runtime/resource samples cannot be regenerated
as identical measurements. Re-run read-only preservation/publication helpers to a fresh
output path without rerunning inference. Protocol030 defines authorized experiment
regeneration, with fresh physical identities only for genuinely new fault runs; never
replace/restart the existing R02. Original caps and scientific precision remain intact.
No accepted evidence, old cleanup candidates or Git objects were removed.

## Current continuation retention — 2026-12-04 evening

Keep data/processed/phase06c-continuation-v2 and data/tmp/phase06c-continuation-v2-checks:
preflight/prefix/overlap/monitor/alert/resource/page/projection evidence, raw logs,
coverage, bounded phase observer and its reproducible helper scripts. Old manifests,
failed test fixture/log and all previous candidates remain; no cleanup or duplicate DB.
Same R02 settled DB942772224 bytes/230169 pages/freelist0, terminal WAL0; no new run.
One resource recurrence is open; old resolution/history retained. New measured v5
projection rejects unchanged7.75GiB/90% gate; no layout, cap or precision change.

Scoped walk2026-12-04T21:56:31.899068Z–21:56:41.020283Z: logical Phase06 aggregate
4,309,565,085 bytes, free67,516,715,008. No reparse traversal, output/subsequent small
manifest/doc/Git additions excluded. Exact each root/run/fixture byte count is in
phase06c-continuation-v2/storage-inventory-final.json. Intentional cleanup/deleted bytes0.
All prior retained candidates/Git temporary objects remain protected. completion-evidence.json
seals new evidence and the current paused run; accepted-evidence-preservation.json
separates authorized R02 state/log append and versioned doc updates from immutable evidence.
B71 unchanged; original log prefix and logical forecast prefix remain exact. No active
assignment process at final check. R02 remains paused131/672, not a running process.

## M06.9 continuation retention — 2026-12-04

New preflight evidence is isolated under data/processed/phase06-m069-continuation-v1;
raw checks under data/tmp/phase06-m069-checks. Keep both; no accepted manifest overwritten,
no cleanup/deletion or duplicate database. resource-preflight.json records free disk
68,205,072,384; R02-preflight-state.json proves exact accepted C DB551,997,440 bytes/WAL0.
Earlier attempt551,944,192 predates the sealed file; no new operational growth.
No replay admitted below3GiB available memory. Storage caps/projections unchanged.
continuation-storage-inventory.json enumerates current Phase06 roots and new additions;
continuation-evidence.json seals new evidence. Manifest additions are separately measured.
Scoped walk12:42:17Z–12:42:31Z: Phase06 logical aggregate3,802,408,928 bytes,
free68,198,039,552 bytes; output and subsequent small sealing additions excluded.
Deleted bytes0. Original final/progress inventories below remain historical. B71/C233 initially verified;
subsequent three C-listed documentation updates are authorized, immutable members retained.
No new full feature matrix, complete DB copy, test fixture, browser screenshot or backup.

## Final overnight inventory — authoritative current measurement

The read-only walk began2026-12-04T12:17:27.739762Z with experiment/test/server jobs
idle. Logical regular-file sizes, no reparse traversal, not physical allocation or
recovered space. Output and subsequent small sealing/doc/Git additions are excluded.
Workspace11,845,652,205 bytes/89,195 files/4,591 skipped reparse entries;
Phase06 roots3,802,320,061 bytes, free68,226,301,952 bytes. No files deleted.
Exact paths, each root/run/fixture size and exclusions are in
`data/processed/phase06c-verification-v1/storage-inventory-final.json`.

| Retained operational root | Logical bytes |
|---|---:|
| `data/operations/phase06/1e96c164d79f44088bf1dbdf63a23f38` | 544,090,315 |
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76` | 677,408,107 |
| `data/operations/phase06/4462215a1cc94d7f810a00546142bb5c` | 552,031,548 |
| `data/operations/phase06/4bd843c8672142c9a3f9befc4b71b5ed` | 337,525,953 |
| `data/operations/phase06/b743ed1806a44ce685e99f29a03dcad8` | 45,031,424 |
| `data/operations/phase06/references` | 6,688,924 |

Accepted R01 and all71 B manifest members are unchanged. Retain the completed R04,
new bounded comparison/integration run, failed R02 initialization and paused R02,
all reference payloads, crash contracts, screenshots, logs and negative results.
New disposable fixture candidates total921,922,841 logical bytes, enumerated exactly
in the inventory; they remain retained and are not an approved deletion list.
Previously retained B candidates702,614,922 bytes and Git temporary objects remain.
No duplicate full accepted DB, feature archive, cleanup or destructive migration.

Current policy is ADR029/v4, superseding historical capacity paragraphs below:
smallest quarter-GiB cap meeting2x projection below90% headroom, bounded2–8GiB;
R02 selects7.75GiB, R03 projection selects3.25GiB, future full48h selects2.25GiB.
Completed R04's historical2GiB birth policy is preserved. Aggregate20GiB, large-run
admission free30GiB/during20GiB; uniform448MiB WAL allowance before2x. These are
estimates/ceilings, not measured completed month consumption. Memory/concurrency
limits unchanged. TD23, not current disk pressure, blocks further heavy replay.

Final `completion-evidence.json` seals selected durable evidence with sizes/hashes;
the inventory covers all retained test/cache/candidate paths. Raw logs remain under
`data/tmp/phase06c-checks`. Regeneration commands below and report028 apply with fresh
outputs; historical timings are not reproducible guarantees. Final-source screenshots
are operations-final-R04-* and operations-final-R02-paused-*; earlier genuine captures
remain retained. No assignment worker/server/browser remains; R02 is durably paused,
not a live process. No new experiments until owner reviews the repeated guard stop.

## Checkpoint C overnight inventory — historical progress measurement

New progress inventory at data/processed/phase06c-verification-v1/storage-inventory-progress.json
starts2026-12-04T10:38:03.916782Z; metadata walks occurred while tests ran, so these are
logical walk totals, not a simultaneous physical allocation or exact growth delta.
Workspace10829975283 bytes/82767 files/3607 skipped reparse entries; Phase06 roots
2784262911 bytes; free69279973376 bytes. No files deleted or disk savings claimed.
Root/index and each exact B/C temporary root/run are enumerated in the JSON. Old B
inventory and all pre-existing cleanup candidates below remain retained unchanged.

Retain B accepted run26fc18cfa8ec4acbbde567736cdb4b76 and all71 manifest members;
new two-origin4bd843c8672142c9a3f9befc4b71b5ed; completed R04
1e96c164d79f44088bf1dbdf63a23f38; failed initialization
b743ed1806a44ce685e99f29a03dcad8, original attempt log/manifest and supplemental inspection.
Retain immutable full/original operational references, reports027–029, page/comparison/
parity/coverage/experiment manifests, synthetic intervention/control databases and actual
screenshots operations-{1920x1080,1440x900,1366x768,390x844}.png. WAL/SHM are ordinary
SQLite-managed lifecycle files, never manually deleted. No duplicate full accepted database
was created; isolated table comparison fixtures remain as successful/failed diagnostics.

New disposable fixture candidates total463826591 logical bytes in this progress walk;
exact paths/sizes are new_disposable_fixture_candidates in the JSON, not an authorized
cleanup list. Keep raw check logs/coverage and failure evidence. Regenerate tests with
existing isolated Python/pytest plus unique basetemp/cache, storage samples with
scripts/compare_operational_storage.py into fresh destinations, page diagnostics with
scripts/inspect_operational_storage.py, controls with scripts/verify_operational_controls.py
and monitor interventions with scripts/verify_operational_interventions.py. Never overwrite
original timings/evidence. Replaying a real experiment follows report028 admission and
the frozen driver; no new model fit or publication regeneration. New inventory is
scripts/inventory_operational_evidence.py --output FRESH_PATH. Final sealing/inventory
will follow after managed jobs stop; no cleanup campaign or Git maintenance authorized.

Measured2026-12-04 after the final test process completed, before writing the inventory
JSON and final coverage/source manifests. Logical regular-file sizes, no reparse traversal;
not allocated disk space, recovered space or an exact Checkpoint-B growth delta. Current
measurements supersede historical onboarding totals only for this explicitly scoped walk.
No cleanup, Git maintenance or deletion occurred or is authorized.

Workspace: 9,412,311,676 bytes; free disk: 82,835,742,720 bytes; skipped reparse entries: 2,876.
Phase06 operational/verification/tmp roots: 1,382,603,337 bytes before final manifest additions.

| Retained root | Logical bytes |
|---|---:|
| `data/raw` | 1,020,725,312 |
| `data/reference` | 4,901,331 |
| `data/processed` | 2,644,974,702 |
| `data/tmp` | 1,914,776,677 |
| `data/operations` | 677,424,492 |
| `.venv` | 683,082,759 |
| `apps/backend/.venv` | 500,658,142 |
| `apps/frontend/node_modules` | 220,980,273 |
| `apps/frontend/dist` | 2,583,438 |
| `.git` | 1,662,570,856 |

All source/tests, environments, dependency locks, raw/reference data, accepted publications,
ADRs, logs, ledgers and prior retention candidates remain. No traversal of linked external
environments. The full exact root inventory is retained at
`data/processed/phase06b-verification-v1/storage-inventory.json`.

## Required Checkpoint B evidence

Retain the completed run and workspace index/lock files. Exact completed run files:

| Path | Bytes |
|---|---:|
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76/execution-663177d8e9ce4028b7b57e1e0476f76d.json` | 401 |
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76/execution-ed05163495d440479873bfcce6bed89a.json` | 783 |
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76/operation-00.jsonl` | 14,539 |
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76/run.sqlite` | 677,359,616 |
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76/run.sqlite-shm` | 32,768 |
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76/run.sqlite-wal` | 0 |

Retain `data/processed/phase06b-verification-v1/`: per-segment source copies/hashes,
interruption memory/state, parity/reconstruction/batch verification JSON, projections,
post-review check/script, coverage JSON, inventory and final evidence manifest. The
pre-final inventory measured209,693 bytes in this evidence directory; subsequent
coverage/manifests add bytes. `completion-evidence.json` records exact member sizes and
hashes after they are written. No duplicate operational DB or per-origin feature files.

Retain `data/tmp/phase06b-checks/` (2,354,230 bytes at inventory): raw execution/test logs,
coverage data and negative-result evidence. These are not cleanup candidates. Retained
run journal logs14,539 bytes; SQLite WAL0 bytes at this observation, SHM32,768 bytes.
Do not infer peak WAL from this terminal observation. Intermediate observed DB421,163,008
and WAL31,274,952 bytes are point observations, not peak measurements. Sampled spill0.

## Candidates for a separately authorized future cleanup

These exact synthetic pytest/cache roots are reproducible, currently retained, and proposed
only as future candidates. No approval or deletion is requested during B. Before any
future deletion, verify idle jobs, exact resolved paths, links, and preserve evidence.
The Git directory and Git-reported garbage are separate, excluded approval items.

| Exact candidate path | Bytes |
|---|---:|
| `data/tmp/phase06b-accepted-final` | 80,787,094 |
| `data/tmp/phase06b-accepted-final-cache` | 43,421 |
| `data/tmp/phase06b-cli-final` | 762 |
| `data/tmp/phase06b-cli-final-cache` | 1,764 |
| `data/tmp/phase06b-final-combined` | 80,696,980 |
| `data/tmp/phase06b-final-combined-cache` | 43,617 |
| `data/tmp/phase06b-final-controls` | 66,008,233 |
| `data/tmp/phase06b-final-controls-cache` | 8,753 |
| `data/tmp/phase06b-final-exact-combined` | 80,697,973 |
| `data/tmp/phase06b-final-exact-combined-cache` | 43,617 |
| `data/tmp/phase06b-final-scientific` | 12,805,384 |
| `data/tmp/phase06b-final-scientific-cache` | 29,799 |
| `data/tmp/phase06b-final-state-targeted` | 1,102,919 |
| `data/tmp/phase06b-final-state-targeted-cache` | 3,011 |
| `data/tmp/phase06b-final-targeted-02` | 65,753,703 |
| `data/tmp/phase06b-final-targeted-cache` | 532 |
| `data/tmp/phase06b-final-targeted-cache-02` | 8,834 |
| `data/tmp/phase06b-foundation-targeted` | 23,250,443 |
| `data/tmp/phase06b-foundation-targeted-cache` | 6,100 |
| `data/tmp/phase06b-index-thread-after` | 1,267,336 |
| `data/tmp/phase06b-index-thread-after-cache` | 3,126 |
| `data/tmp/phase06b-index-thread-before` | 16,385 |
| `data/tmp/phase06b-index-thread-before-cache` | 772 |
| `data/tmp/phase06b-instrumentation-cache` | 2,821 |
| `data/tmp/phase06b-instrumentation-targeted` | 46,148,241 |
| `data/tmp/phase06b-m062-cache` | 3,365 |
| `data/tmp/phase06b-m062-combined` | 12,975,799 |
| `data/tmp/phase06b-m062-combined-native` | 24,923,093 |
| `data/tmp/phase06b-m062-combined-native-cache` | 40,147 |
| `data/tmp/phase06b-m062-science` | 12,804,699 |
| `data/tmp/phase06b-m062-science-cache` | 29,799 |
| `data/tmp/phase06b-m062-targeted` | 123,976 |
| `data/tmp/phase06b-m063-cache` | 1,675 |
| `data/tmp/phase06b-m063-targeted` | 852,419 |
| `data/tmp/phase06b-m064-cache` | 1,635 |
| `data/tmp/phase06b-m064-cache-02` | 1,505 |
| `data/tmp/phase06b-m064-targeted` | 9,199,616 |
| `data/tmp/phase06b-m064-targeted-02` | 9,199,616 |
| `data/tmp/phase06b-m065-cache` | 1,449 |
| `data/tmp/phase06b-m065-cache-02` | 1,154 |
| `data/tmp/phase06b-m065-targeted` | 13,288,521 |
| `data/tmp/phase06b-m065-targeted-02` | 13,148,160 |
| `data/tmp/phase06b-recovery-targeted` | 9,978,307 |
| `data/tmp/phase06b-recovery-targeted-cache` | 2,770 |
| `data/tmp/phase06b-resource-restart` | 10,485,775 |
| `data/tmp/phase06b-resource-restart-cache` | 629 |
| `data/tmp/phase06b-review-targeted` | 62,441,943 |
| `data/tmp/phase06b-review-targeted-cache` | 2,933 |
| `data/tmp/phase06b-runner-cache` | 2,098 |
| `data/tmp/phase06b-runner-targeted` | 20,983,836 |
| `data/tmp/phase06b-targeted-coverage` | 43,381,860 |
| `data/tmp/phase06b-targeted-coverage-cache` | 6,523 |

Estimated logical savings for this entire candidate set: 702,614,922 bytes. Actual recovered space is zero.

Regenerate fixtures with the existing isolated backend Python and pytest against `tests`
and `apps/backend/tests`, using a fresh `--basetemp=data/tmp/<unique>` and cache directory.
Operational-only fixtures use `-k operational`. Coverage command and completed R01
configuration are in report026/backend README. Repeating R01 or larger experiments needs
authorization; fixture regeneration is not recreation of historical execution timings.
`r01-verification.json` can be regenerated from the retained run with
`apps/backend/.venv/Scripts/python.exe -B scripts/verify_operational_foundation.py`
using that script's `--help` arguments and a fresh output destination; it does not fit
models or regenerate accepted publications. Retain the original verification evidence.

## Larger-run capacity gate

Measured database677,359,616 bytes. `storage-projections.json` decomposes logical source,
prediction and metric payloads; installed SQLite lacks dbstat, so per-object physical
page allocation is unmeasured. Apply source warm-history, prediction/horizon/U01, and
window/revision ratios separately. Seven-day conservative projection1,686,749,954 bytes;
2x3,373,499,908 bytes fails2GiB. February projection5,981,923,122 bytes;2x11,963,846,245
fails both per-run and aggregate gates. Additional C monitoring/fault revisions are
unmeasured/excluded. No monthly/fault matrix was attempted. TD22 requires an owner-approved
bounded storage/layout refinement or revised envelope before those experiments. No
silent threshold changes, dropped horizons/zones/U01, evidence deletion or new dependency.


## Owner-freed-memory retry retention — 2026-12-05

Read-only metadata inventory at12:53:02Z covers all immediate data/tmp/phase06*,
data/processed/phase06* and data/operations/phase06 roots, including legacy roots and
without following links/junctions. Logical total5,312,387,968 bytes, free66,468,880,384.
This snapshot excludes its own output/final seal and later tiny checks; exact closing
metadata delta and root inventory are retained in the new completion manifest. Not
physical allocation or recovered space. No cleanup/deletion; recovered0. Aggregate
20GiB and30GiB admission/20GiB running free-space safeguards remain unchanged.

| Retained path/group | Measured bytes at snapshot | Purpose |
|---|---:|---|
| data/operations/phase06 (all runs/index/logs) | 3349670520 | Durable accepted and progressing run state |
| Existing R02 run.sqlite | 1738878976 | Same paused332-origin evidence; terminal WAL0 |
| data/processed/phase06c-resource-constrained-retry-v1 | 2601478 | Nine retry proof/report JSONs before inventory/seal |
| data/tmp/phase06c-resource-constrained-retry-checks | 4264 | Read-only prefix helper and five-test log at snapshot |
| data/tmp/phase06c-retry-supervisor-cache | 1124 | New five-test cache |
| data/tmp/phase06c-retry-supervisor-final-cache | 1124 | Final five-test cache |

Exact per-root records: retry-v1/storage-inventory-at-332.json. Empty unique test
basetemp roots are included where present. Existing v1 root received fresh UUID attempts
0c23e8b10d5445bfa859800b15719144 and ec451c19b3bf4544992aa344693ffb06 plus resource series
and matrix2abd5b06e9a840ea9f48d9b25a71edf8 progress. Fresh raw primary/supervisor logs
are in the earlier checks root. Old96-member completion manifest and all immutable
members remain untouched; final role-aware preservation classifies source updates,
accepted-prefix DB progression, exact old log byte prefix and volatile sidecars. No
duplicate full database/features or unnecessary per-origin files were retained.

New retained retry evidence must remain for owner review: preflight, protected artifacts,
accepted308/full332 field seals,1328 publication hashes/FK result, provisional monitoring,
resource recurrence and final exact manifest. Reproduce read-only integrity checks with
the retained ignored helper preserve_retry.py using fresh output names; its original
exclusive outputs must not be overwritten. Targeted5-test command/log is retained.
Do not rerun historical experiments merely to regenerate wall-clock evidence. Existing
disposable candidates and Git temporary objects remain untouched; no new removal request.
See [report032](../research/032-phase06-memory-retry-results.md).


## Revised M06.9 closing retention - 2026-12-05

Measured quiescent logical Phase06 snapshot at2026-12-05T21:01:26.669703+00:00:
10568326096 bytes including its inventory
JSON; free disk61157924864. Logical bytes, not allocation/recovered
space. No reparse traversal. Later final gate-evidence delta and completion seal own
size are measured exactly in completion-v1/completion-evidence.json; final aggregate
remains below20GiB. No cleanup/deletion; recovered0. Original accepted evidence and all
existing cleanup candidates/Git temporary objects remain untouched.

All13 completed case DBs, same R02, stopped F07 initialized loser, WAL checkpoints,
operation logs, monitoring references, primary publication, per-case proofs, resource
series, initial/owner-memory/update preflights, old failed launch, crash boundaries,
desktop-interrupted attempt, closing helpers, regression logs/coverage and fixtures
are retained. Terminal required run WALs0; earlier sampled peaks are preserved, not
replaced by zero. No copied complete database or full feature matrix. New browser
screenshots0; accepted C screenshots retained in original evidence. No deletion list
executed or requested. Ignored test fixtures remain disposable regeneration candidates
only under future owner-approved cleanup. Regeneration is not recreation of old timings.

### Every Phase06 root at this snapshot

| Root | Logical bytes | Files |
|---|---:|---:|
| `data/operations/phase06` | 8273146650 | 62 |
| `data/processed/phase06-m069-continuation-v1` | 26936 | 7 |
| `data/processed/phase06b-verification-v1` | 1043878 | 43 |
| `data/processed/phase06c-completion-v1` | 4540903 | 46 |
| `data/processed/phase06c-continuation-v2` | 781461 | 28 |
| `data/processed/phase06c-resource-constrained-retry-v1` | 3140346 | 18 |
| `data/processed/phase06c-resource-constrained-v1` | 33138347 | 115 |
| `data/processed/phase06c-verification-v1` | 7429042 | 62 |
| `data/tmp/phase06` | 0 | 0 |
| `data/tmp/phase06-m069-checks` | 1200 | 3 |
| `data/tmp/phase06b-accepted-final` | 80787094 | 1271 |
| `data/tmp/phase06b-accepted-final-cache` | 43421 | 4 |
| `data/tmp/phase06b-checks` | 2354230 | 23 |
| `data/tmp/phase06b-cli-final` | 762 | 3 |
| `data/tmp/phase06b-cli-final-cache` | 1764 | 4 |
| `data/tmp/phase06b-final-combined` | 80696980 | 1268 |
| `data/tmp/phase06b-final-combined-cache` | 43617 | 4 |
| `data/tmp/phase06b-final-controls` | 66008233 | 76 |
| `data/tmp/phase06b-final-controls-cache` | 8753 | 4 |
| `data/tmp/phase06b-final-exact-combined` | 80697973 | 1268 |
| `data/tmp/phase06b-final-exact-combined-cache` | 43617 | 4 |
| `data/tmp/phase06b-final-scientific` | 12805384 | 1066 |
| `data/tmp/phase06b-final-scientific-cache` | 29799 | 4 |
| `data/tmp/phase06b-final-state-targeted` | 1102919 | 26 |
| `data/tmp/phase06b-final-state-targeted-cache` | 3011 | 4 |
| `data/tmp/phase06b-final-targeted-02` | 65753703 | 69 |
| `data/tmp/phase06b-final-targeted-cache` | 532 | 4 |
| `data/tmp/phase06b-final-targeted-cache-02` | 8834 | 4 |
| `data/tmp/phase06b-foundation-targeted` | 23250443 | 35 |
| `data/tmp/phase06b-foundation-targeted-cache` | 6100 | 4 |
| `data/tmp/phase06b-index-thread-after` | 1267336 | 30 |
| `data/tmp/phase06b-index-thread-after-cache` | 3126 | 4 |
| `data/tmp/phase06b-index-thread-before` | 16385 | 2 |
| `data/tmp/phase06b-index-thread-before-cache` | 772 | 5 |
| `data/tmp/phase06b-instrumentation-cache` | 2821 | 4 |
| `data/tmp/phase06b-instrumentation-targeted` | 46148241 | 22 |
| `data/tmp/phase06b-m062-cache` | 3365 | 4 |
| `data/tmp/phase06b-m062-combined` | 12975799 | 1086 |
| `data/tmp/phase06b-m062-combined-native` | 24923093 | 1221 |
| `data/tmp/phase06b-m062-combined-native-cache` | 40147 | 4 |
| `data/tmp/phase06b-m062-science` | 12804699 | 1066 |
| `data/tmp/phase06b-m062-science-cache` | 29799 | 4 |
| `data/tmp/phase06b-m062-targeted` | 123976 | 7 |
| `data/tmp/phase06b-m063-cache` | 1675 | 4 |
| `data/tmp/phase06b-m063-targeted` | 852419 | 15 |
| `data/tmp/phase06b-m064-cache` | 1635 | 5 |
| `data/tmp/phase06b-m064-cache-02` | 1505 | 4 |
| `data/tmp/phase06b-m064-targeted` | 9199616 | 8 |
| `data/tmp/phase06b-m064-targeted-02` | 9199616 | 8 |
| `data/tmp/phase06b-m065-cache` | 1449 | 5 |
| `data/tmp/phase06b-m065-cache-02` | 1154 | 4 |
| `data/tmp/phase06b-m065-targeted` | 13288521 | 14 |
| `data/tmp/phase06b-m065-targeted-02` | 13148160 | 5 |
| `data/tmp/phase06b-recovery-targeted` | 9978307 | 23 |
| `data/tmp/phase06b-recovery-targeted-cache` | 2770 | 5 |
| `data/tmp/phase06b-resource-restart` | 10485775 | 3 |
| `data/tmp/phase06b-resource-restart-cache` | 629 | 4 |
| `data/tmp/phase06b-review-targeted` | 62441943 | 31 |
| `data/tmp/phase06b-review-targeted-cache` | 2933 | 4 |
| `data/tmp/phase06b-runner-cache` | 2098 | 4 |
| `data/tmp/phase06b-runner-targeted` | 20983836 | 33 |
| `data/tmp/phase06b-targeted-coverage` | 43381860 | 53 |
| `data/tmp/phase06b-targeted-coverage-cache` | 6523 | 4 |
| `data/tmp/phase06c-api-01` | 520441 | 5 |
| `data/tmp/phase06c-api-02` | 520441 | 5 |
| `data/tmp/phase06c-api-native` | 1478659 | 13 |
| `data/tmp/phase06c-api-native-02` | 1478659 | 13 |
| `data/tmp/phase06c-api-native-cache` | 1200 | 5 |
| `data/tmp/phase06c-api-native-cache-02` | 963 | 4 |
| `data/tmp/phase06c-api-shutdown` | 2289668 | 17 |
| `data/tmp/phase06c-api-shutdown-cache` | 1086 | 4 |
| `data/tmp/phase06c-browser-all-last` | 45 | 1 |
| `data/tmp/phase06c-browser-empty-final` | 45 | 1 |
| `data/tmp/phase06c-browser-final` | 19914 | 2 |
| `data/tmp/phase06c-browser-labels` | 45 | 1 |
| `data/tmp/phase06c-browser-policy-final` | 45 | 1 |
| `data/tmp/phase06c-browser-remediation` | 2818 | 3 |
| `data/tmp/phase06c-browser-remediation-02` | 45 | 1 |
| `data/tmp/phase06c-capture.cjs` | 1490 | 1 |
| `data/tmp/phase06c-checks` | 4241135 | 102 |
| `data/tmp/phase06c-codec` | 33965225 | 76 |
| `data/tmp/phase06c-codec-cache` | 8753 | 4 |
| `data/tmp/phase06c-combined-01` | 60836143 | 1321 |
| `data/tmp/phase06c-combined-cache-01` | 47514 | 5 |
| `data/tmp/phase06c-combined-envelope-final` | 64605024 | 1354 |
| `data/tmp/phase06c-combined-envelope-final-cache` | 49746 | 4 |
| `data/tmp/phase06c-combined-final` | 61229867 | 1323 |
| `data/tmp/phase06c-combined-final-cache` | 47954 | 4 |
| `data/tmp/phase06c-combined-policy-final` | 64604689 | 1354 |
| `data/tmp/phase06c-combined-policy-final-cache` | 49738 | 4 |
| `data/tmp/phase06c-combined-readmission-final` | 64605508 | 1354 |
| `data/tmp/phase06c-combined-readmission-final-cache` | 49738 | 4 |
| `data/tmp/phase06c-combined-remediation` | 62877696 | 1330 |
| `data/tmp/phase06c-combined-remediation-cache` | 48197 | 4 |
| `data/tmp/phase06c-combined-resource-final` | 62878223 | 1331 |
| `data/tmp/phase06c-combined-resource-final-cache` | 48197 | 4 |
| `data/tmp/phase06c-completion-checks` | 1898374 | 52 |
| `data/tmp/phase06c-completion-combined` | 67025149 | 1374 |
| `data/tmp/phase06c-completion-combined-after-inventory` | 67027813 | 1382 |
| `data/tmp/phase06c-completion-combined-after-inventory-cache` | 54058 | 4 |
| `data/tmp/phase06c-completion-combined-cache` | 52827 | 4 |
| `data/tmp/phase06c-completion-inventory-supervisor` | 18103622 | 40 |
| `data/tmp/phase06c-completion-inventory-supervisor-cache` | 3406 | 4 |
| `data/tmp/phase06c-completion-inventory-targeted` | 18103622 | 40 |
| `data/tmp/phase06c-completion-inventory-targeted-cache` | 2051 | 4 |
| `data/tmp/phase06c-completion-operational` | 52245411 | 179 |
| `data/tmp/phase06c-completion-operational-after-inventory` | 52245472 | 187 |
| `data/tmp/phase06c-completion-operational-after-inventory-cache` | 19390 | 4 |
| `data/tmp/phase06c-completion-operational-cache` | 18159 | 4 |
| `data/tmp/phase06c-completion-scientific` | 12806204 | 1066 |
| `data/tmp/phase06c-completion-scientific-after-inventory` | 12808852 | 1066 |
| `data/tmp/phase06c-completion-scientific-after-inventory-cache` | 29799 | 4 |
| `data/tmp/phase06c-completion-scientific-cache` | 29799 | 4 |
| `data/tmp/phase06c-continuation-v2-checks` | 1044387 | 20 |
| `data/tmp/phase06c-continuation-v2-combined` | 64838668 | 1357 |
| `data/tmp/phase06c-continuation-v2-combined-cache` | 49859 | 4 |
| `data/tmp/phase06c-continuation-v2-correction-cache` | 2066 | 5 |
| `data/tmp/phase06c-continuation-v2-correction-cache-02` | 1933 | 4 |
| `data/tmp/phase06c-continuation-v2-correction-targeted` | 18390281 | 34 |
| `data/tmp/phase06c-continuation-v2-correction-targeted-02` | 18439433 | 34 |
| `data/tmp/phase06c-continuation-v2-scientific` | 12807023 | 1066 |
| `data/tmp/phase06c-continuation-v2-scientific-cache` | 29799 | 4 |
| `data/tmp/phase06c-deep-monitors` | 5878037 | 19 |
| `data/tmp/phase06c-deep-monitors-02` | 11639106 | 13 |
| `data/tmp/phase06c-deep-monitors-cache` | 4467 | 5 |
| `data/tmp/phase06c-deep-monitors-cache-02` | 4076 | 4 |
| `data/tmp/phase06c-final-integrity.py` | 3162 | 1 |
| `data/tmp/phase06c-focused-final` | 28714646 | 52 |
| `data/tmp/phase06c-focused-final-cache` | 5772 | 5 |
| `data/tmp/phase06c-integrated-01` | 35284137 | 85 |
| `data/tmp/phase06c-integrated-cache` | 11429 | 4 |
| `data/tmp/phase06c-interventions-target` | 410866 | 9 |
| `data/tmp/phase06c-interventions-target-02` | 804654 | 13 |
| `data/tmp/phase06c-interventions-target-02-cache` | 1728 | 4 |
| `data/tmp/phase06c-interventions-target-03` | 804654 | 13 |
| `data/tmp/phase06c-interventions-target-03-cache` | 1837 | 4 |
| `data/tmp/phase06c-interventions-target-cache` | 1728 | 4 |
| `data/tmp/phase06c-monitors-01` | 4423680 | 16 |
| `data/tmp/phase06c-monitors-02` | 4423680 | 16 |
| `data/tmp/phase06c-monitors-cache` | 4296 | 5 |
| `data/tmp/phase06c-monitors-cache-02` | 4044 | 4 |
| `data/tmp/phase06c-operational-envelope-final` | 49824669 | 159 |
| `data/tmp/phase06c-operational-envelope-final-cache` | 15078 | 4 |
| `data/tmp/phase06c-operational-last` | 48097864 | 136 |
| `data/tmp/phase06c-operational-last-cache` | 13529 | 4 |
| `data/tmp/phase06c-physical-crashes-4e0a799464cf47f08329fd841ab14009` | 4315416 | 19 |
| `data/tmp/phase06c-rcp-combined-cache` | 52236 | 4 |
| `data/tmp/phase06c-rcp-combined-tests` | 67024929 | 1374 |
| `data/tmp/phase06c-rcp-scientific-cache` | 29799 | 4 |
| `data/tmp/phase06c-rcp-scientific-tests` | 12806030 | 1066 |
| `data/tmp/phase06c-readmission-target` | 21894203 | 66 |
| `data/tmp/phase06c-readmission-target-02` | 21894203 | 66 |
| `data/tmp/phase06c-readmission-target-02-cache` | 3783 | 4 |
| `data/tmp/phase06c-readmission-target-cache` | 3783 | 4 |
| `data/tmp/phase06c-recovery-cache` | 5880 | 4 |
| `data/tmp/phase06c-recovery-tests` | 13914188 | 61 |
| `data/tmp/phase06c-reference-cache` | 4545 | 5 |
| `data/tmp/phase06c-reference-tests` | 5101523 | 23 |
| `data/tmp/phase06c-resource-constrained-checks` | 930166 | 50 |
| `data/tmp/phase06c-resource-constrained-native-security` | 544769 | 5 |
| `data/tmp/phase06c-resource-constrained-native-security-cache` | 644 | 4 |
| `data/tmp/phase06c-resource-constrained-operational-01` | 1106170 | 10 |
| `data/tmp/phase06c-resource-constrained-operational-native` | 52237219 | 179 |
| `data/tmp/phase06c-resource-constrained-operational-native-cache` | 17568 | 4 |
| `data/tmp/phase06c-resource-constrained-retry-checks` | 20047 | 7 |
| `data/tmp/phase06c-resource-constrained-scope-cache` | 2191 | 5 |
| `data/tmp/phase06c-resource-constrained-scope-cache-02` | 3961 | 4 |
| `data/tmp/phase06c-resource-constrained-scope-final` | 20282638 | 49 |
| `data/tmp/phase06c-resource-constrained-scope-final-cache` | 3961 | 4 |
| `data/tmp/phase06c-resource-constrained-scope-parking` | 1355780 | 14 |
| `data/tmp/phase06c-resource-constrained-scope-parking-cache` | 1010 | 4 |
| `data/tmp/phase06c-resource-constrained-scope-tests` | 19131661 | 44 |
| `data/tmp/phase06c-resource-constrained-scope-tests-02` | 20282638 | 49 |
| `data/tmp/phase06c-resource-constrained-spill` | 0 | 0 |
| `data/tmp/phase06c-resource-remediation` | 17509079 | 23 |
| `data/tmp/phase06c-resource-remediation-02` | 17509079 | 23 |
| `data/tmp/phase06c-resource-remediation-02-cache` | 1337 | 4 |
| `data/tmp/phase06c-resource-remediation-cache` | 1468 | 5 |
| `data/tmp/phase06c-retry-supervisor-cache` | 1124 | 4 |
| `data/tmp/phase06c-retry-supervisor-final-cache` | 1124 | 4 |
| `data/tmp/phase06c-scientific` | 12804389 | 1066 |
| `data/tmp/phase06c-scientific-cache` | 29799 | 4 |
| `data/tmp/phase06c-seal-evidence.py` | 2954 | 1 |
| `data/tmp/phase06c-spill` | 0 | 0 |
| `data/tmp/phase06c-storage-cache` | 854 | 5 |
| `data/tmp/phase06c-storage-comparison` | 9072640 | 7 |
| `data/tmp/phase06c-storage-comparison-02` | 125059183 | 19 |
| `data/tmp/phase06c-storage-tests` | 147456 | 6 |
| `data/tmp/phase06c-uv-cache` | 5118 | 7 |

### Run-root detail (included in the operations total above)

| Root | Logical bytes | Files |
|---|---:|---:|
| `data/operations/phase06/0692b770f9de49b99cd642264e6c6276` | 359497567 | 2 |
| `data/operations/phase06/080b1fc61c65489b8d3fa733ae4c003b` | 359440357 | 2 |
| `data/operations/phase06/0e1f2171454141f6960f17a0e94fa9b8` | 359403359 | 2 |
| `data/operations/phase06/17ba5b2309744737860f5427f0fe7e20` | 358641503 | 2 |
| `data/operations/phase06/1e96c164d79f44088bf1dbdf63a23f38` | 544090315 | 4 |
| `data/operations/phase06/26fc18cfa8ec4acbbde567736cdb4b76` | 677408107 | 6 |
| `data/operations/phase06/2fe672ac7193489e89b2e0ac4c8ebd3b` | 359400064 | 3 |
| `data/operations/phase06/4462215a1cc94d7f810a00546142bb5c` | 1819253993 | 4 |
| `data/operations/phase06/4480e1eaa8924dde8c98d2f719ee3bd5` | 359481183 | 2 |
| `data/operations/phase06/4538cb79e269428d8d3aa549aec50e0c` | 359477888 | 3 |
| `data/operations/phase06/4bd843c8672142c9a3f9befc4b71b5ed` | 337525953 | 4 |
| `data/operations/phase06/5045b032d8f64efeb8b19e69e3072376` | 359309955 | 3 |
| `data/operations/phase06/6e0fe7bba1bc4231b7edccf06e808294` | 362301875 | 2 |
| `data/operations/phase06/94752d86dcc349c0999ea2c8d6d03913` | 362246787 | 2 |
| `data/operations/phase06/ae46ca34fc0c4c09831cc97c46667d51` | 360247135 | 2 |
| `data/operations/phase06/aff57f4fe5fa4be7814c31c3fb2db0f3` | 161898496 | 1 |
| `data/operations/phase06/b743ed1806a44ce685e99f29a03dcad8` | 45031424 | 3 |
| `data/operations/phase06/c32479ac554b458b9b2f2dfebdcc00c2` | 359547522 | 3 |
| `data/operations/phase06/da2508e16dcc4d15a5cb9f01a74bc1a7` | 362192802 | 4 |
| `data/operations/phase06/references` | 6688924 | 4 |

Exact file SHA/size/role inventory and final source commit: completion-v1 closing seal.
Read-only checks can be reproduced from retained completion-checks helpers with fresh
output destinations; do not overwrite original exclusive proofs. Current-source pytest
commands and fresh basetemps remain in retained logs. Do not rerun accepted controls
merely to regenerate timing evidence. [Report033](../research/033-phase06-revised-operational-protocol-results.md).
