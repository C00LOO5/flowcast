# ADR 007: Temporal Representation Strategy

**Status:** Accepted
**Date:** 2026-12-01

## Context

The NYC TLC trip records contain timezone-naive pickup and drop-off timestamps.

Temporal analysis of the 2025 dataset identified:

- 214 records outside their respective reporting months.
- Eight records containing historical pickup timestamps from 2007–2009.
- 8,759 observed local hourly labels out of 8,760 nominal labels.
- A nonexistent local hour on March 9, 2025, at 02:00.
- An ambiguous local hour on November 2, 2025, at 01:00, containing 11,687 recorded pickups.

These observations are consistent with daylight saving transitions in the America/New_York timezone.

## Alternatives Considered

- Use timezone-naive timestamps throughout the pipeline.
- Convert all timestamps to UTC using automatic ambiguity resolution.
- Preserve local timestamps and construct a separate UTC modelling representation with explicit ambiguity handling.

## Decision

Preserve original timestamps in the raw data layer.

Exclude records outside their respective reporting months from the primary forecasting dataset and retain them in data quality reports.

Interpret ordinary local timestamps using the America/New_York timezone and construct a regular UTC modelling time axis.

Do not generate artificial observations for nonexistent local hours.

Preserve combined autumn-hour observations for local-time analysis, but mark the corresponding ambiguous UTC targets as unavailable unless reliable disambiguation becomes possible.

Derive calendar-based forecasting features from local time.

## Rationale

A regular UTC representation supports elapsed-time forecasting horizons, lag features and rolling-window calculations.

Preserving original local timestamps maintains traceability and supports interpretation of human activity patterns.

Explicit ambiguity handling avoids unsupported timestamp assignments and artificial demand observations.

## Consequences

- Separate analytical and modelling temporal representations are required.
- Missing-target masks must be respected during training and evaluation.
- Lag and rolling-window features require explicit missing-value handling.
- A small number of observations will be excluded from the primary modelling dataset.
- Temporal quality reports must distinguish reporting-period inconsistencies, nonexistent hours and ambiguous hours.

## Limitations

The source timestamps do not contain explicit timezone offsets. The autumn transition cannot be reliably disambiguated using the available timestamps alone.

The interpretation of source timestamps as New York local time is supported by observed DST patterns but should also be checked against source documentation.

## Reconsideration

Revisit this strategy if timezone-aware source timestamps, reliable transaction sequencing or other disambiguating information becomes available.
