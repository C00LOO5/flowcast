# ADR 011 — Geographical reference snapshot validation

**Status** Accepted by the project owner on 2026-12-01.

## Context

The ingestion validator establishes CSV structure and identifier uniqueness. A partial lookup can pass those checks and incorrectly change pickup eligibility.

## Decision

Validate the currently supported TLC snapshot against the complete ID set 1 through 265 before classifying trips. Preserve literal N/A metadata strings. Treat IDs 264 and 265 as special, retain Newark Airport, and use the other 263 IDs as mapped zones. Record the snapshot contract name, source path, SHA-256 digest, expected IDs, and special IDs in each run manifest.

Support future validated snapshots through an explicit immutable ZoneReference contract. A new snapshot requires provenance and an approved scope before use. The current ID set is scoped to the supported reference.

## Alternatives considered

Structural CSV validation alone, a fixed row-count check, or silently deriving the analytical zone universe from each supplied file.

## Rationale

An explicit ID-set comparison detects both missing and unexpected identifiers without treating legitimate literal N/A values as nulls.

## Consequences

Incomplete or incompatible lookups fail preflight. Alternate contracts can be supplied through the Python pipeline API after validation.

## Limitations

The contract establishes identifier compatibility. It does not verify polygon geometry, historical reference revisions, vendor completeness, or accuracy of trip locations.
