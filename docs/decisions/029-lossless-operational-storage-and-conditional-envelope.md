# ADR029: Lossless operational JSON storage and conditional overnight envelope

**Date:**2026-12-04. **Status:** implemented within explicit owner overnight authority;
owner review pending. Extends ADR024/026 without changing scientific methodology.

## Context and measured diagnosis

TD22 blocks larger runs under2GiB. Read-only inspection of accepted R01 reconciles
all165,371 pages/677,359,616 bytes, freelist0. Installed SQLite3.49.1 has no dbstat;
a bounded btree/overflow reader follows the official
[SQLite file format](https://www.sqlite.org/fileformat2.html), checks page ownership
and refuses a nonempty WAL. Payload plus structural unused space is measured separately.
Unused bytes55,553,754 are not free pages or an authorized deletion opportunity.
Predictions155,512,832; deliveries129,597,440; schedule111,083,520; windows92,987,392
allocated bytes dominate. Snapshots102,400 bytes already reference original ledger
cutoffs, so snapshot duplication is not the cause. B source/event/provenance descriptors
repeat in immutable JSON; large evaluation revisions retain complete per-zone results.

## Decision

New operational schema phase06-state-v2 uses lossless standard-library zlib storage for
observation, prediction and complete window JSON. FCJSON columns decode transparently
through the registered sqlite3 converter. FCZ1 is an explicit byte prefix; small objects
remain UTF-8 TEXT when compression would grow them. Hashes, keys and scientific comparisons
continue to use canonical logical JSON, never compressed bytes. No float quantization,
record removal, durability reduction, source/model change or dependency installation.
All original revision contents remain reconstructible. Source tables and immutable
snapshots retain their existing logical contracts. Operational mutable state is SQLite
WAL/synchronous FULL/foreign_keys ON; compressed payloads are ordinary transactional cells.

Accepted v1 evidence is opened read-only, with explicit schema compatibility. No automatic
migration or destructive restore of v1 evidence; legacy restore is rejected. B R01 and
its manifest members are preserved. New v2 backups/restores retain hash/integrity checks.

Incremental outcome matching retains a durable high-water row ID, retries pending/rejected
and newly late missing-final associations, and checks outside-period changes. Advance the
cursor only after the final association batch commits. Crash before cursor advancement
repeats idempotent matching. This addresses measured repeated drain work without changing
outcome eligibility, support or finalization. A regression interrupts the final batch.

## Conditional storage envelope

The owner permits at most8GiB/run,24GiB aggregate,30GiB free before large admission and
20GiB during. Select the smallest quarter-GiB DB+WAL ceiling strictly fitting the full
twofold projection below90%, with a2GiB floor and8GiB maximum. Current frozen controls
select2.25GiB for a new48h R04 workload,3.25GiB R03 and7.75GiB R02; an over-8GiB
requirement is inadmissible. Completed R04 retains its historical2GiB birth policy.
Select20GiB aggregate additional Phase06 storage, counting accepted B, diagnostic copies,
references, temporary verification and evidence. Large admission requires30GiB free;
ongoing checks require20GiB. Existing90% cooperative storage headroom remains. No memory,
cache, concurrency, spill, duration, log or export ceiling changes. Policy/projection is
persisted with each new run; it is not a client override or permission for future experiments.
This assignment does not permanently expand AGENTS.md authority.

The measured674-hour/4734-prediction v2 sample allocates324,132,864 source/index bytes,
4,874,240 prediction/outcome/index bytes and65,536 snapshot/job/attempt bytes. Complete
seven-revision R01 window samples shrink from92,995,584 to6,901,760 bytes. New two-origin
real replay329,572,352 bytes reproduces4734 scientific rows exactly. Monitoring integration
adds about8MB including its initial failed partial batch; full-window/fault costs are
not inferred to equal a two-hour window. Reserve768MiB monitoring for the28-day control,
scaled by duration with64MiB floor; use4x revision/monitor allowance for faults. Reserve
448MiB WAL for all workloads, plus33MiB exported evidence/log growth. The672h bootstrap
is shared; the R04 point sample cannot establish a smaller peak. Projection v4 therefore
does not retain the earlier piecewise128MiB small-run estimate. Short runs retain the
original2GiB floor wherever the full projection fits; a new48h full-scope case needs2.25GiB.
The historical v2 projection increased WAL from the initial64MiB estimate after a live R04 heartbeat
sample at07:09:07.245999Z reported125,907,232 WAL bytes. This is an observed point, not
an independently retained peak trace. Apply2x to128MiB as well; do not spend the safety
margin to hide an underestimated WAL. R02 then measured a403,121,432-byte sampled WAL
peak, disproving128MiB as a larger-run estimate. Projection v4 rounds that up to448MiB
before applying2x. Terminal checkpoint WAL0 does not erase the sampled high-water requirement.
New runs retain sampled DB/WAL/combined peaks. This is measured storage refinement, not
permission to weaken WAL/FULL, increase RAM/concurrency or truncate accepted B evidence.

R02 projected source646,342,090 + forecasts1,637,744,640 + jobs22,020,096 + evaluation
57,186,011 + monitoring805,306,368 + WAL469,762,048 bytes. Twofold database projection
7,276,722,508 fails90% of7.5GiB (7,247,757,312) and fits90% of7.75GiB (7,489,349,222).
Seven-day control twofold3,011,538,164 selects3.25GiB. These are conservative projections, not
measurements of a completed month. Recheck actual monitoring and growth after R04 and
at every admission/boundary; do not execute an inadmissible workload or tune thresholds.
Aggregate admission includes existing bytes plus the next run's twofold projection and
twofold export/log estimate. This is not advance admission of the complete fault matrix.

Existing new-v2 runs require explicit operator --revise-storage readmission in paused
state. Recheck current resource/aggregate/free-disk admission, retain original birth policy,
and append a parent-linked storage_policy_revisions record; no prediction, outcome,
scientific identity or finalized evidence change. Resume/API preflight/backup read the
latest persisted policy; an interrupted empty revision table falls back to birth policy.
Backups include revision history. No arbitrary client-selected limit is exposed over HTTP.

## Alternatives and consequences

Normalization/content-addressed payload joins would require a wider query/schema change.
Lossless compression is a smaller change with demonstrated benefit. A duplicate accepted
time index is small relative to JSON costs; speculative index removal/vacuum was not selected.
Compression alone does not satisfy2GiB with the mandated safety margin, justifying the
bounded conditional envelope. No other database, precision loss, deleted evidence or weaker
safety factor. Raw SQLite tools see compressed BLOBs; use the backend converter/codec for
logical payload inspection. Larger-run projections remain uncertain and may stop a run.
Record failed diagnostics and observed resource/coverage limitations in the verification
reports. No exactly-once, hard cancellation, production or independent forecasting claim.

## Continuation admission estimate correction — 2026-12-04

Accepted caps remain allocated from the historical v4 capacity policy; revised estimates
cannot automatically enlarge them. Read-only R02 measurement at131 origins reconciles
942772224 bytes/230169 pages/freelist0. The earlier short-workload estimate predates the
retained outcomes_status index and understates mature association storage. Admission v5
uses rounded-up1156 bytes/prediction including outcome/table/index allocations and1070000
bytes/evaluation revision, retaining full monitoring/WAL allowances and the2x margin.
R02 projects7688503892>90%-of-approved7.75GiB7489349222; resume/readmission reject without
mutating policy history or predictions. No storage layout/index/precision/durability,
model/reference/statistical threshold or memory/concurrency change. Original v4 manifests
remain historical evidence. See report028/component/projection evidence. Owner approval
is required for any future ceiling change; none is made. M06.9 remains incomplete.
