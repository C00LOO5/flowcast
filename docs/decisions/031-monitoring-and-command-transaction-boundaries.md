# ADR 031: Evidence-linked alert commits and rejected-command ownership

**Date:** 2026-12-06. **Status:** implemented within owner-authorized M06.10 targeted
remediation; focused independent verification and owner acceptance remain pending.
Extends ADRs 024, 026 and 027 without changing methodology, schema or infrastructure.

## Context

The independent review reproduced two material transaction-boundary defects. A process
exit between monitoring evidence and alert observation commits could lose a breach.
A rejected stale start could leave its target in the workspace active index. Existing
SQLite/WAL/FULL, one held workspace OS lock and separate index/run databases remain the
architecture; inference must stay outside write transactions.

## Decision

Persist each monitoring evidence revision and its corresponding non-zone alert
observation in one run-database transaction. `alerts.observe` joins an existing caller
transaction or owns its own transaction when called independently. A process exit or
exception before that commit leaves neither side visible. A committed pair is skipped
by the existing checksum/finality guards on retry; repeated recovery does not advance
persistence. There is no outbox, broker, new observation namespace or schema migration.
Per-zone evidence remains diagnostic and does not create alert episodes.

For new start/resume/step commands, validate the unchanged command/state rules before
resource admission, then revalidate under the write transaction. Under the workspace
index lock, keep both local index/run transactions rollbackable while applying the
command, reserving ownership and starting a gated worker. The worker waits until both
commits succeed. Stale/invalid commands, competing ownership and ordinary failures
before commit (including thread-start failure) roll back command state and reservation.
The existing helpers join caller transactions only when one is already active. Slow
resource checks precede this short index-lock/write section, preserving status-read
responsiveness. A worker launched for an aborted transaction exits without executing.

This composes two local transactions; it does **not** make two WAL databases globally
atomic against power loss or storage failure. Run commit precedes index commit. No
worker starts inference before both succeed. An interruption across those commits uses
the existing exact-ID, paused recovery/inspection contract in ADR 026; it is not permission
to steal live reservations, delete uncertain entries or automatically start a run.

Resolve an already committed alert-command ID and equivalent request hash before
clock-dependent suppression validation. Return the stored result without applying it
again. Changed payloads conflict; new expired/out-of-range requests remain invalid.
An old retry never reinstates an expired live suppression.

## Alternatives and rationale

A durable monitoring outbox would add schema, pending-work ordering and recovery paths
to solve a gap that fits one existing transaction. Replaying all old rows could invent
primary observations or rewrite accepted history. Reservation-first autocommit caused
the demonstrated M1 defect; command-first autocommit alone could leave changed run state
on a competing-start rejection. The selected short transaction composition and gated
worker address normal rejection/failure without a new state store or inference transaction.

## Consequences and verification

Genuine child-process exits before alert observation, after in-transaction observation
and after the complete commit verify rollback/recovery and idempotence, for provisional
and finalized first publications. Existing acknowledgement, resolution, suppression and
recurrence rules stay unchanged. Isolated command regressions cover stale A then valid B,
legitimate paused reservations, committed retries and failures after index mutation,
at worker launch and during admission. New suppression tests cross expiry and recurrence.

Retained experiments are read-only: check positive evidence links, independent final
streak arithmetic and known interruption phases. No historical alert repair, R02 resume,
matrix rerun, reference rebuild, threshold change or model fitting is authorized.
See [remediation report](../research/035-phase06-targeted-remediation.md).

## Limitations

The change prevents future split commits; it does not retroactively reconstruct missing
observations in an arbitrarily interrupted old database. Old neutral observations without
episodes lack a complete per-observation audit ledger. Report concrete discrepancies for
owner review rather than rewriting retained evidence. No distributed exactly-once,
production, hard-cancellation or new cross-database power-loss guarantee is claimed.
