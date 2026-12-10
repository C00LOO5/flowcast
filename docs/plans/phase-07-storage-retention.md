# Phase 07 storage, retention and resource plan

## Completion-review supplement - 2026-12-07

Preserve original phase07b-verification-v1 and its189-member completion seal unchanged.
New small evidence is isolated under data/processed/phase07b-completion-review-v1/.
The owner accepts the historical LP exception once, without increasing any later budget.
[Report040](../research/040-phase07-checkpoint-b-completion-review.md) records current
named-path inventory and projected admission:675515708 new retained bytes plus current
retained fit1GiB; twofold remaining plus current usage, even reserving full1GiB temporary,
fits90% of3GiB aggregate. Doubling retained output would exceed its separate1GiB cap;
this is a stop condition, not permission to increase it. Temporary97,566,835/current
retained30,246,315 bytes are point-in-time measurements, not continuous peaks. No cleanup,
deletion candidates or recovered space. Remeasure before future admission; freeze inactive.

## Checkpoint B retention - 2026-12-06

Owner-authorized M07.2-M07.6 evidence is under data/processed/phase07b-verification-v1/.
Preserve the prospective48 fixtures, all workload events, original2s timeouts, the one5s
retry per affected case, source snapshots, per-case references/cache recovery basis,
DST/development publications, regression logs and interrupted attempts. No cleanup or
accepted operational-state write is authorized. The final execution freeze remains a
proposal, with exact metrics/inventory/member identities in [report039](../research/039-phase07-checkpoint-b-verification.md).

Primary MILPs remain2s; owner amends secondary only to5s. Retained1GiB/spill1GiB/aggregate3GiB,
RAM/RSS/concurrency,300s segments,4h allowance and30/20GiB disk reserves stay unchanged.
A measured fresh inventory comparison returned identical byte totals in0.6403823s using
repeated Path metadata versus0.0790101s using cached DirEntry metadata. The decision guard
now uses the accepted Phase06-style fresh scandir approach, without a stale-size cache,
link following, cap increase or lower sampling protection. Diagnostic JSON retains exact
roots/sizes. This is measured verification-overhead correction, not a memory-pressure fix.

Actual LP calls reached96 against72 because the interrupted pilot's24 already-passed LPs
were repeated on resume. Retain all events and scope exception for owner review. Recovered
per-case cache binds exact forecast/scenario identities; the pre-call guard counts failed
and interrupted starts as consumed budget. No further LP calls are admitted.

**Date:** 2026-12-06. **Status:** M07.1 planning/evidence only. No deletion authorized.
No runtime, solver experiment, pilot or later checkpoint has begun.

## 1. Protected starting identities

Starting clean main/local origin/main:1fcde7b3f70ad9dff40db1b39d60e884efcc00e8.
The single remote retry failed DNS; local documentation work is authorized in that case.
Closure seal SHA-256:452b1a80558bed6150fadad44acbed208274da2dd0f7049b8dbeee09eb860a56,
261 exact members. Training ledger remains55/55 at
293c11778b80a6bfe3fb1865b8566bf713e286c8690299ad827193400a4aee9d.

Exact protected lock/catalog identities:

| Path | SHA-256 |
|---|---|
| uv.lock | 7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555 |
| apps/backend/uv.lock | 90f309f525e0648bbcc4ed21f315a83c677fb7c958c938103d694187e3a77056 |
| apps/frontend/package-lock.json | 6d25c7dd7b4b3aea794b6f7c838665c4426a7b590c2b734c95ffe95dbeb81f7c |
| apps/backend/runtime-catalog.json | b3e68de594df97e0f11117e4546de4ac79910bb4279b654abd9ee2f760228608 |

Pre-edit snapshot data/processed/phase07a-specification-v1/protected-before.json records
651 files/9,978,415,366 bytes: current332 protected identities, closure members/manifest,
accepted Phase06 operational files and taxi-zone-v1 regular files. It does not recursively
follow links. Hash pass26.674s is identity verification, not computational pilot timing.
Preserve canonical/raw/reference data, all frozen models/publications/evidence, exact locks,
runtime catalog, geography, all operational databases/sidecars, parked R02 and Git history.

Post-edit protected-after-02.json verifies646 current exact files and5 authorized tracked
documentation revisions. Of the261 closure members,256 remain current-byte exact; the five
updated API/application/log/roadmap/debt members retain their original sealed checkout bytes
through the verified main1fcde7b Git blobs and explicit LF-to-CRLF checkout reconstruction.
All five are versioned_source_at_commit, not immutable evidence files. Original sealed
digests match exactly; no lock/artifact normalization or manifest rewrite is accepted.
The first helper incorrectly required raw LF Git blobs to match sealed CRLF checkout bytes
and rejected those five only. Failed protected-after-01.json is retained; focused source
representation diagnosis and corrected27.197s pass are explicit. No data integrity failure
was found. Closure manifest/ledger/locks/catalog/geography/operational files remain unchanged.

## 2. M07.1 outputs and measured inventory

Tracked outputs are documentation only: four new plan/specification/retention files,
research038, ADR032-034, and additive API/application/roadmap/log/debt updates. No runtime
module or dependency file is changed. Ignored verification evidence is confined to
data/processed/phase07a-specification-v1/ and records protected before/after hashes,
documentation checks and metadata storage inventory. Exact measured totals are appended
after checks, not invented from Phase06's historical inventory.

Measured metadata snapshot storage-inventory-01.json:19,138,129,630 logical workspace bytes,
109,950 regular files,7,443 skipped links,0 traversal errors,20.918s. Free disk sample
60,595,281,920 bytes. Principal groups (bytes, included within workspace total):

| Root | Logical bytes |
|---|---:|
| data/raw | 1,020,725,312 |
| data/reference | 4,901,331 |
| data/processed | 2,721,738,839 |
| data/operations | 8,273,146,650 |
| data/tmp | 3,952,475,001 |
| .venv | 683,082,759 |
| apps (including ignored dependencies/builds) | 737,086,788 |
| .git | 1,664,887,852 |

These are logical regular-file sizes without following links, not physical allocation or
available-RAM measurements. The inventory excludes its own subsequent output and later
documentation/commit evidence; retain the timestamped snapshot rather than implying an
unchanging final workspace byte total. Git metadata is inventoried only, never cleaned.

No cleanup candidate is proposed at this checkpoint. Exact deletion list: **empty**;
estimated net savings0 bytes, actual removed0 bytes. Existing ambiguous/synthetic/linked
outputs and all Git internals remain untouched. New verification evidence is retained.

## 3. Future storage admission and outputs

Proposed future destinations: data/processed/phase07-<run>/ for immutable configuration,
allocation/status/support/metrics/reference verification and manifest-last publication;
data/tmp/phase07/<operation-id>/ for bounded temporary work. Server chooses paths; users
cannot upload/select arbitrary filesystem destinations through the API. No new mutable
decision database, repeated dense matrices or copied forecast publications.

Retained results1GiB, active spill1GiB, aggregate additional Phase07 storage3GiB including
tests, pilots, failures, logs and intermediate evidence. Existing90% admission and twofold
remaining-work projection apply; require30GiB free before large admission/20GiB during.
Current disk must be remeasured at actual admission; M07.1's sample is not later admission.
Shared RAM/concurrency guards remain unchanged, including3GiB available minimum and
existing RSS thresholds. TD23 remains unresolved environmental pressure.

The [prospective protocol](../research/038-phase07-prospective-decision-protocol.md) estimates
9,304,940 physical allocation rows and18,340 exact research calls, plus fixed pilots and
reference verification. Compressed100-500MiB is an unmeasured estimate; pilot measurements
must project full result/support/failure evidence before scale. Aliases P04/P06 reference
one stored physical allocation. Initial300s worker segments bound work between checks.

## 4. Retention and regeneration contract

Keep accepted next-phase publication, input/reference/model identities, scenario/protocol
freeze, exact source/version/lock records, allocations, support/exclusions, primary/per-zone
summaries, all reference comparisons, failure/resource evidence and pilot acceptance.
Future CLI command syntax is not implemented; freeze actual reproduction commands in
M07.6/M07.9 before claiming regeneration. Reproduction requires owner-local accepted
artifacts, the exact locked environment and fresh destinations. No training/recalibration
or raw-data reconstruction is a regeneration step.

M07.1 checks can be repeated from the retained check-documentation.py with the existing
.venv/Scripts/python.exe -B, choosing a fresh --output path; hashes/inventory use the
retained inventory script and fresh destination. The protected baseline snapshot is
historical, not regenerated by overwriting its original bytes. Commands are verification,
not future experiment authority. The development log records actual executed commands.

At later phase boundaries measure repository/ignored directories without following links,
list exact proposed deletions/bytes and retained provenance/regeneration commands, estimate
net savings, and obtain owner approval for that exact list. Recheck idle jobs, absolute
workspace containment and links. Preserve accepted evidence and Git history; any Git
temporary garbage is a separate approval item. Record actual removal/net bytes and final
protected verification. No cleanup follows automatically from a passing gate or this plan.

## Checkpoint B measured inventory - 2026-12-06

Read-only inventory:19266014493 logical bytes,114297 regular files,7935 skipped
links/junctions, no errors; free disk60452143104 bytes. Exact group/path accounting
is retained in data/processed/phase07b-verification-v1/storage-inventory-final.json
and [report039](../research/039-phase07-checkpoint-b-verification.md). This snapshot
precedes final small reports/commits. No deletion candidates; estimated net savings
and actual removal0 bytes. All historical evidence and dependency environments retained.


## Checkpoint C measured publication admission

Lossless development re-encoding measured20,222,907 to1,389,435 bytes for the same
1176 decisions/309288 physical rows and all evaluation/ledger metadata. Opt-in gzipJSON
and zstdParquet retain exact rational reconstruction and v1 compatibility. Projection
108,910,064 bytes includes64MiB evidence; reserve another128MiB for append-only compressed
recovery journals. Admission must fit current retained plus TWO TIMES this whole remaining
projection below the separate1GiB retained cap, as well as aggregate90% of3GiB with
full1GiB temporary reserve. Fresh freeze records actual current bytes/disk/memory.
No cap increase, evidence removal or cleanup is authorized. The measured198.5186111s
compression segment and applicable browser/startup/publication/recovery overhead are
carried into cumulative research accounting. No output-size estimate guarantees Q1 fit.


Checkpoint C handoff inventory:19,434,728,646 repository logical bytes,118,269 files,
8458 skipped links, no errors. Small-record Phase07 snapshot51,115,992 retained and
244,630,125 temporary bytes; free disk60,268,359,680. Exact generated/candidate paths and
sizes in data/processed/phase07c-verification-v1/storage-inventory-final.json. Twenty-three
cache/temporary candidates total147,094,522 bytes; no removal approved/performed.
Snapshot bootstrap source copied to retained C evidence. Three Git garbage objects total
730,890,240 bytes are a separate future approval item. Preserve all partial experiments,
raw reference responses, invocation starts/finishes, blockers, frozen identities and
independent metric evidence while C is incomplete. See [report043](../research/043-phase07-checkpoint-c-results.md).


## Targeted continuation retention — 2026-12-08

Keep original C232 members byte-identical. Fresh phase07-final-v2 coalesces nine inherited
byte-identical parts plus29 new parts, with read-only parent caches and child journals;
no completed allocation/native work repeated. Preserve the successful P06 retry and new
P08 status2 failure, exact native float caches and all partial/remaining schedules.
Inventory snapshot19,466,746,573 logical bytes/118646 files,8466 skipped links, no errors;
Phase07 retained81,389,712 and temp244,672,525 bytes before final small records/seal.
Exact generated/candidate paths in continuation storage-inventory-final.json:24 candidates,
147,137,888 estimated bytes; zero removal authorized/performed. Existing3 Git garbage files
730,890,240 bytes remain a separate future approval item. Guard/static/admission/report
scripts are retained for regeneration in fresh destinations; no cleanup follows this handoff.


## P08 pre-retry inspection evidence — 2026-12-08

Fresh data/processed/phase07c-p08-recovery-v1 retains actual submitted matrix NPZ, exact
supporting-price certificate,160-case retained-boundary assessment,10 synthetic arithmetic
controls and approved-but-not-activated recovery disposition. Original305-member continuation,
232-member C, A/B and Phase06 evidence remain untouched. No new solver/allocation/outcome
publication; all prior partial results preserved. Conditional current+twofold retained
projection467,420,935 bytes/1GiB, plus full temporary reserve1,541,162,759 bytes under90%
of3GiB. Actual Phase07 snapshot83,427,941 retained/244,672,525 temporary; no cleanup.
Exact final file inventory/seal records later small additions. Prior candidate inventory
and separate Git garbage items remain unapproved, with zero removal. See
[report045](../research/045-phase07-p08-objective-lock-inspection.md).


## Formal Phase 07 closure cleanup — 2026-12-10

Following owner authorization for conservative cleanup after PR #9 merge and
post-merge `main` CI (`48641070315`), link-safe cleanup removed `99` clearly
disposable Phase 07 temporary, pytest basetemp, cache, and root `.pytest_cache`
/ `.ruff_cache` directories (`11,327` files, `101,508,391` logical bytes) and
unlinked `1,740` pytest internal junction links without touching external
targets, `.git`, scripts, environments, databases, or `data/processed/`.

- **Skipped roots (retained explicitly):** `6` test basetemp roots containing
  synthetic `.git` fixtures (`phase07-overnight/pytest-combined`,
  `phase07b-combined-backend-native-final`,
  `phase07c-combined-backend-native-final`, `phase07c-combined-final`,
  `phase07d-backend-tests`, `phase07d-combined-tests`), all helper `.py` scripts
  (`phase07b-completion-review-bootstrap.py`, `phase07c-protected-before.py`),
  and all non-Phase-07 environments (`phase05-node24`, `uv-phase05`). No Git GC.
- **Logical measurements:** `data/tmp/` changed from `4,438,866,443` bytes
  (`83,729` files) to `4,337,358,052` bytes (`72,402` files); `data/processed/`
  remained byte-identical (`3,024,310,697` bytes, `7,492` files); workspace
  free disk sampled `59,342,680,064` -> `59,463,053,312` bytes.
- **Protected post-cleanup verification:** All `280/280` Checkpoint C members
  (`completion-manifest.json` SHA-256 `490b9b7a...`), all `264/264` resumption
  members (`resumption-completion-manifest.json` SHA-256 `90f79034...`), all `9`
  Phase 07 manifests, and `55/55` fit ledgers (`293c1177...`) verified exact.
  Record retained in `data/processed/phase07d-closure-v1/cleanup-record.json`.
