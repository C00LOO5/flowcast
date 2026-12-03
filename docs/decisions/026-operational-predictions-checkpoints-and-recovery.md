# ADR 026: Operational predictions, checkpoints and recovery

**Date:** 2026-12-04. **Status:** Owner-approved principles; M06.1 detailed contract
pending Checkpoint A acceptance. No runtime implementation.

## Context

An inference job may be interrupted between issuance and publication. A digest alone
cannot reconstruct its original inputs; using current history after restart could
admit observations delivered after its issuance.

## Decision

Seal each job's original boundary, delivery-ledger cutoff, effective-mask policy,
source/model/configuration identities and canonical ordered snapshot digest. Retain
immutable valid payloads, delivery dispositions and bounded warm-history seed, not
only source-file pointers. Reconstruct the snapshot from that ledger at its original
cutoff and boundary; reverify all identities and the digest before recomputation.

Reserve jobs transactionally, compute outside the write transaction, then atomically
publish all point/quantile/status rows and complete the job. Unique logical prediction
keys prevent duplicate visible publications. Retry computation may occur, with separate
attempt identities; conflicting publication fails visibly. Do not claim exactly-once
execution or end-to-end exactly-once processing.

Persist a versioned state machine, clock/boundary phase, cursor, ingestion decisions,
jobs, outcomes, monitor/alert state and idempotent controls. The workspace lock in
ADR 024 covers both HTTP and headless execution. Restart never advances the clock
automatically; it validates and exposes a paused recoverable state first.

Pause/stop finish current admitted native work and its transaction before stopping.
Cooperative resource checks cannot kill native calls. Backup uses sqlite3 backup at
a quiescent boundary; never copy only a live .db while ignoring its WAL. Restore is
explicit into a fresh destination with integrity/identity checks and index reconciliation.

## Alternatives

Digest-only snapshots cannot recover values. Reusing the latest history violates the
original information boundary. Holding a write transaction across inference blocks
service reads/writes. Separate file writes plus a database cursor introduce an avoidable
publication split. Automatic stale-lock deletion risks concurrent writers.

## Rationale

A durable immutable input boundary and a single transactional publication authority
give testable local idempotency without distributed systems claims.

## Consequences

Test crashes before/after ingestion, snapshot reservation and prediction commits.
Within-run identities remain stable. Separate runs compare normalized logical keys
and scientific fields, excluding run/attempt IDs and actual execution times. Statistical
values/statuses are exact; finite ML/quantile values use atol=rtol=1e-6. Nulls, masks,
identities and support membership must match exactly. Distribution summaries use
atol=rtol=1e-12 where reduction order differs; threshold decisions must still agree,
with equality cases tested from exact fixtures.

## Limitations

No multi-host recovery, high availability or hardware-loss guarantee. Corrupt/missing
ledgers require explicit restoration; accepted source files are not permission to
silently replace lost operational evidence. See the
[simulation specification](../operational-simulation-specification.md) for exact transitions,
snapshot reconstruction, schema migration and recovery procedures.
