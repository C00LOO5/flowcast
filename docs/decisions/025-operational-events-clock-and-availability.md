# ADR 025: Operational events, clock and availability

**Date:** 2026-12-04. **Status:** Owner-approved principles; detailed M06.1 contract
pending Checkpoint A acceptance. No runtime implementation.

## Context

Existing historical inference bounds source hours but does not model arrival. Reading
an origin-bounded historical file unchanged would leak delayed observations during a
fault scenario. Canonical coverage/DST masks must retain their scientific meaning.

## Decision

Replay hourly zone-observation envelopes with stable source and delivery identities,
payload digests, versioned scenario/seed and deterministic arrival ordering. Distinguish
historical interval, simulated arrival, forecast origin, logical issuance, target,
actual computation and outcome availability. Issuance remains origin+1 elapsed UTC
hour. All arrivals at a boundary precede snapshot sealing and forecasting there.

Maintain a complete expected UTC grid, preserving recorded zeros and New York DST
semantics. No raw trips or fresh source reconstruction. A private temporary Panel
projects only delivered-valid, active-history-eligible values, with effective coverage
and availability masks. Canonical source coverage/availability remain separate in the
ledger; the Panel is labelled operational-effective-panel-v1, not a canonical publication.
F04 still requires all-zone context and complete geographical aggregates.

The two-hour deadline classifies delivery completeness without delaying issuance or
establishing TLC completeness. A valid delivery at or before interval_end+24h can
update future inference history. Later deliveries remain durable and can be evaluated
under the separate seven-day outcome policy in ADR 027. No published forecast changes.
Source corrections/versioned revisions remain excluded.

## Alternatives

Using historical files directly leaks arrival information. Dropping grid positions
changes lag semantics. Zero filling missing deliveries invents observations. Moving
issuance to the latest arrival changes the accepted forecasting problem. A broker
watermark framework is unnecessary when expected source-hour inventory is known.

## Rationale

Separate source truth, delivery state and effective visibility preserve the accepted
target while allowing controlled operational failures. Explicit tie-breaking makes
speed, restart and platform comparisons meaningful.

## Consequences

The adapter needs mask/causality, all-zone aggregate and late-arrival tests. Statistical
state must be rebuilt in event-time order after eligible corrections, never updated
out of order. Scenario truth is separate from delivered contents. The exact event
schema, ordering and seed algorithm are in the
[simulation specification](../operational-simulation-specification.md).

## Limitations

Hourly source envelopes do not reproduce actual TLC transport or publication latency.
The source coverage proxy remains uncertain. Effective missingness is an operational
intervention, not a correction of the accepted dataset or evidence of latent demand.
