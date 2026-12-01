# ADR 003: Raw Data Ingestion Strategy

**Status:** Accepted
**Date:** 2026-12-01

## Context

FlowCast requires reproducible acquisition of monthly NYC TLC datasets while protecting existing data from incomplete downloads and invalid files.

## Alternatives Considered

- Manual dataset downloads.
- Direct downloads without validation.
- Automated, validated and retryable downloads.

## Decision

Implement a reusable Python ingestion module with:

- Deterministic monthly dataset filenames and URLs.
- Streaming downloads using temporary files.
- Atomic replacement after successful validation.
- Bounded retries for transient network failures.
- Parquet metadata and required schema validation.
- Reuse of existing validated files unless explicitly overwritten.

Raw datasets will remain separate from processed datasets and will not be committed to Git.

## Rationale

This approach improves reproducibility, avoids unnecessary downloads and reduces the risk of incomplete or invalid files entering downstream processing.

## Consequences

- Additional implementation and testing are required.
- Metadata validation does not guarantee record-level correctness.
- The current implementation does not support concurrent downloads, cryptographic checksum verification or resumable downloads.
- Existing datasets require explicit overwrite when refreshed.

## Reconsideration

Extend the ingestion architecture when dataset volume, concurrency requirements or operational reliability justify additional complexity.
