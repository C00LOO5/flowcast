# ADR030: Bounded operational protocol, continuation scope and explicit right-censoring

**Date:**2026-12-04. **Status:** adopted under explicit owner overnight amendment authority;
execution/results remain conditional. Extends ADR024–029; no permanent authority change.

## Context

Repeated system available-memory crossings and v5 storage rejection block the original
28-day/all-seven-day matrix. Existing real/synthetic evidence strongly supports many
engineering contracts; preserving redundant duration is not necessary for those claims.
No evidence supports changing models, reference populations or thresholds.

## Decision

Adopt [protocol030](../research/030-phase06-resource-constrained-experiment-protocol.md)
prospectively. Preserve original R02 configuration and data. A versioned persisted scope
admits355 original origins,14 scored days+19 auxiliary, stops February16 00Z at phase3
before a new forecast, and finalizes existing due E9 evidence at its unchanged seven-day
deadline. R02 remains Paused/resumable; a separate windowed publication reports primary
scope and right-censoring, never original28-day completion. Scope is honored by every
runner path and cannot silently extend. Explicit quiescent parking releases reservation
only, with audit evidence, so sequential fault experiments can proceed without faking
terminal state or creating a full DB clone.

Retain original monthly fixed/source/monitor/WAL allowances and2x, reducing only the
bound355-origin forecast population for admission; original7.75GiB/20GiB limits fit.
Use one C12 matching12h control and separate12h faults with h1/h3+U01, as exactly defined
in protocol030. Versioned event-policy metadata/anchors bind amended parameters; legacy
config/event definitions and identities remain unchanged. No shared wire-schema change.
Where conservative fault projections exceed2/2.25GiB gates, select minimal2.5GiB under
owner conditional8GiB authority; aggregate stays20GiB. All memory/concurrency safeguards
unchanged. No additional storage-schema redesign/index removal.

## Alternatives and rationale

Completing the original month does not fit corrected admission. A new short primary run
would duplicate131 accepted origins. Copying a complete DB to advance a separate derived
clock adds storage and semantic complexity. Premature finalization, changing birth end,
changing outcome deadlines or skipping unissued original origins is invalid. The19
auxiliary original forecasts allow honest natural maturation with a narrow stop/finalize
extension. Short fault cases retain real estimators and exact controls while deferring
unobserved long-window sensitivity and original long outages explicitly.

## Consequences, verification and limitations

Test malformed/corrupt/mismatched scopes, hard-stop recovery, no job at cut boundary,
original config/prefix unchanged, inclusive finalization, caps/margins, parking conflicts,
versioned event policy and all original event behavior. Measure native/private/tree/system
memory before remediation; no leak assumption or new profiler dependency. Revised acceptance
requires actual eligible/final windows, meaningful real faults, parity, protected evidence
and applicable full gates. Counts of overlapping eligible windows do not estimate reliable
false-alert probabilities. No M06.10/closure, source acquisition, fitting, dependency,
frontend redesign, cleanup or external-action authority.
