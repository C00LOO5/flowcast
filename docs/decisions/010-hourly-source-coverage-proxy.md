# ADR 010 — Initial hourly source coverage proxy

**Status** Accepted by the project owner on 2026-12-01.

## Context

Monthly files and eligible pickups do not establish complete reporting for every vendor or zone. Aggregation requires an explicit operational rule for absent zone-hours.

## Decision

Requested monthly sources must pass input preflight. Determine coverage from the unreconciled population after temporal and mapped-pickup eligibility. An existing local hour with at least one eligible citywide pickup is observed under this proxy. Within that hour, absent mapped zone counts may become zero recorded pickups. An existing local hour with no eligible citywide pickups has uncertain coverage and unavailable targets. Both baseline and R3 use this same mask. Ambiguous UTC targets remain unavailable under ADR 007.

Report zero citywide hours, citywide hourly volumes, and suspicious low or high volumes for investigation. This proxy measures observed reporting activity. Independently verified source completeness remains unknown.

## Alternatives considered

Unconditional zero filling, retaining every absent target as unavailable, or waiting for externally verified coverage information.

## Rationale

The approved proxy allows initial reproducible preprocessing while retaining missing targets for complete observed reporting gaps.

## Consequences

Persist coverage indicators and the proxy version in output provenance. Flag potentially partial coverage for review and use identical masks for policy comparisons.

## Limitations

One eligible pickup cannot establish complete citywide, vendor, or zone reporting. Abnormal volumes can reflect real activity, so diagnostics alone do not justify exclusions.
