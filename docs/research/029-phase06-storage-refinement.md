# TD22 storage refinement verification

**2026-12-04.** Owner authorized diagnosis, bounded refinement and conditional envelope.
Starting development/phase-06 at72423163e0f2ee16cdff73add9cfb79b22030c26, clean tree/index;
main/local origin-main c308c9ae96b6d624566b572e012d2fb8aaa4bc21.332 protected files,55/55
ledger and all71 B manifest members verify unchanged before work. See ADR029 for decision.

## Measured diagnosis

Read-only page ownership reconciles165,371 pages at4096 bytes,677,359,616 total, freelist0.
Structural unused bytes55,553,754 are not a free-page pool. Snapshot table102,400 bytes;
predictions155,512,832; deliveries129,597,440; schedule111,083,520; windows92,987,392.
Window revisions use22,699 overflow pages. Explicit/automatic index allocation is retained
in r01-pages-unused.json. Snapshot duplication was not demonstrated. Per-table payload,
allocated and unused bytes are distinct. No dbstat installation or WAL omission.

Original projections are retained in B storage-projections.json: seven-day conservative
1,686,749,954/twofold3,373,499,908; February5,981,923,122/twofold11,963,846,245 bytes.
They decomposed TEXT/source/forecast/window growth plus estimated page overhead; they
were not observed runs and excluded C costs. The new projections use measured v2 page
allocations with explicit WAL/monitoring/evidence allowances and twofold safety.

## Representative old/new comparison

Read-only accepted DB; isolated bounded table samples retain indexes and exact readback.
Source tables2630 rows each, predictions/outcomes4734 rows, snapshots48/jobs192 and
all seven window revisions. They are separate table-size fixtures, not a copied full DB.

| Table sample | TEXT bytes | Lossless bytes |
|---|---:|---:|
| expected |700416|700416|
| schedule |2015232|1675264|
| deliveries |2109440|1847296|
| accepted |598016|598016|
| snapshots |114688|114688|
| jobs |835584|835584|
| predictions |7151616|3985408|
| outcomes |937984|937984|
| windows |92995584|6901760|

Every sampled decoded tuple is exact, including floating JSON. Windows store all original
revision contents, not unreconstructible deltas. First isolated-table sample failed because
its referenced delivery table was deliberately absent. Corrected diagnostic fixtures
explicitly disable foreign keys only for isolated table allocation measurements; real
operational databases retain ON/FULL/WAL and transactional tests. Failed copies/log retained.
An initial overflow test compressed too well to create overflow; a deterministic varied
numeric fixture now tests actual overflow pages. No scientific failure is inferred.

## Small real-artifact verification

New v2 run4bd843c8672142c9a3f9befc4b71b5ed covers two issuance hours from R01's start,
same672h warm history/full scope.4734 points/triples reproduce corresponding accepted
R01 scientific fields exactly; original snapshots reconstruct after later arrivals,
and publication hashes verify. No R01 change or full repeat. Database329,572,352 bytes,
native peak389,656,576, sampled peak384,757,760, min available6,142,369,792, spill0,
cache7/8. Total1147.4418198s including preparation; runner/drain847.4697135s,
722.1497 virtual seconds/wall second. This used the initial compressed implementation
before incremental matching and C monitoring; do not attach later code timing to it.

Monitoring integration on that new run reconstructs two original feature snapshots and
keeps jobs unchanged. Initial attempt exposed B05 clipping metadata=None: it must remain
unknown, not healthy zero. Correction records known/unknown clipping denominators.
Scoped retry completes7398 final warm-up evidence rows,10600 point-metric rows and267
uncertainty rows exactly equal to the existing accepted-formula operational window at
identical cutoff/scales.45.6164297s, native peak531,628,032, min available6,283,718,656,
spill0. DB grew from331,345,920 (including failed partial monitor batch) to337,481,728.
These are pre-final integration measurements; empty-horizon monitor states and further
runtime/API checks are covered by subsequent targeted tests/R04, not retroactively claimed.

## Reproducibility and limits

Evidence: data/processed/phase06c-verification-v1/{r01-pages.json,r01-pages-unused.json,
v2-pages.json,storage-real-parity.json,monitor-small-integration.json,compact-projections.json}.
Raw logs data/tmp/phase06c-checks. Sample files under data/tmp/phase06c-storage-comparison*
are retained; no cleanup. Scripts inspect_operational_storage.py,
compare_operational_storage.py and verify_operational_monitoring.py reproduce their
declared diagnostics using fresh destinations; repeating a real replay needs authority.
Never overwrite B evidence. No physical-space recovery claim. Schema2 codec/legacy,
snapshot/recovery/publication/evaluation tests and final C regression results are recorded
in report027. Resource envelopes are ADR029/limits.py; no memory/concurrency increase.
TD22 is remediated conditionally for admitted workloads; actual large-run growth can
still block experiments. No claim that all frozen scenarios fit20GiB concurrently.
