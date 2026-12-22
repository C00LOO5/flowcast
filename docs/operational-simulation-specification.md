# FlowCast operational simulation specification

Version `phase06-simulation-v1`, 2026-12-04.

## Phase 06 verification record (2026-12-06)

The [initial review](research/034-phase06-independent-review.md) flagged issues resolved in the [targeted remediation](research/035-phase06-targeted-remediation.md). The [follow-up verification](research/036-phase06-independent-remediation-verification.md) and [closure report](research/037-phase06-formal-acceptance.md) cover the final evidence and [PR 7](https://github.com/C00LOO5/flowcast/pull/7) checks (closing Git and CI IDs live in `data/processed/phase06-closure-v1/completion-manifest.json`).

`R02` completed its bounded 355-origin schedule; the original run stays paused at 355 of 672 origins with 840,285 predictions and 1,420 hashes at `C16` phase 3 (`E9` finalized, `E10`–`E15` provisional). All 13 revised control and fault cases passed. The remaining 317 original origins, full-prefix drain, and original seven-day requirements stay deferred, alongside the shared-host memory constraint (`TD23`), separate-WAL power-loss limits, and the historical neutral-observation audit limit.

## Partial R02 evidence (2026-12-05)

On February 14 at 01Z (phase 0, 308 origins), `R02` hit the 3 GiB available-memory guard — 47 origins short of the 355-origin bound. All 1,232 publications and original information sets verified cleanly; see the [partial run report](research/031-phase06-resource-constrained-continuation-results.md). Cooperative pauses do not guarantee hard wall-time cancellation.

## Lossless storage and conditional ceilings (2026-12-04)

[ADR 029](decisions/029-lossless-operational-storage-and-conditional-envelope.md) introduces lossless schema 2 (schema 1 stays read-only). Each run picks the smallest quarter-GiB database-plus-WAL ceiling from 2 to 8 GiB that keeps a twofold projection within 90% of the cap: 2.25 GiB for the 48-hour workload, 3.25 GiB for `R03`, and 7.75 GiB for `R02`. Aggregate Phase 06 additions cap at 20 GiB; large runs need 30 GiB free before admission and 20 GiB during execution.

Projection revision `phase06-compact-projection-v4` budgets 448 MiB WAL before doubling for runs sharing the 672-hour bootstrap (after `R02` sampled 403,121,432 WAL bytes, superseding `v2`'s 128 MiB estimate from an `R04` point sample). That puts monthly doubled projection at 7,276,722,508 bytes, so `7.75 GiB` passes 90% admission while `7.5 GiB` fails. Existing paused runs need explicit operator readmission with append-only parent-linked policy history; birth policies stay preserved. Completed `R04` keeps its 2 GiB birth policy and unmeasured-WAL note. All runs log 100 ms sampled DB, WAL, and combined peaks.

Memory, concurrency, 1 GiB spill, 100 MiB logs, 1 GiB exports, and the 31-day run limit remain in force. Failed initializations keep their sampler evidence and fail explicitly rather than leaving resumable partial runs.

## 1. Scope and information boundaries

The simulation forecasts recorded, unreconciled Yellow Taxi pickups across zones `1–263` (including Newark Airport; excluding `264` and `265`). It reuses the frozen sources, masks, models, transforms, `F04` features, and `U01` quantiles (fit ledger unchanged at 55/55). Nothing ingests live data or trains models, and all issuance times are simulated.

Each job covers one origin and horizon across `ML03`, `B05`, and optional `h1` `U01` triples. Snapshots lock the original cutoff so retries verify against the same information set. The web host and headless runner share workspace ownership and heavy-work admission. See [foundation verification](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/research/026-phase06-operational-foundation-verification.md), ADRs [024](architecture-decisions.md#adr-024)–[028](architecture-decisions.md#adr-028), the [monitoring specification](operational-monitoring-specification.md), and the [Phase 06 plan](https://github.com/C00LOO5/flowcast/blob/34311d80455e1e8f7b07fa35b0a4523bf7e44ec7/docs/plans/phase-06.md).

## 2. Host ownership and reuse

One native loopback host, one controlled worker, one active run, and one heavy operation run at a time. The HTTP host and headless CLI contend for the same OS workspace lock; PID metadata is diagnostic only. The host reuses `Observations`, UTC/New York helpers, frozen model loading, `ml_inference`, saved `B05` summaries, metrics, resource guards, and API/UI components — never calling Stage C fitting/publication or `Forecasts.compute` directly against faulted history (the operational history adapter replaces it).

## 3. Identity, seeding, and configuration

Timestamps are UTC integer microseconds in SQLite and RFC 3339 `Z` in JSON (local labels use `America/New_York` with offsets). Intervals are half-open unless marked inclusive. Canonical hashing uses UTF-8 sorted-key compact JSON with domain prefixes, explicit nulls, no `NaN`/`Infinity`, and normalized timestamps.

| Identity | Definition |
|---|---|
| `source_event_id` | SHA-256 of `event-v1`, canonical publication digest, partition digest, baseline policy, `zone_id`, and source interval start |
| `payload_digest` | Hash of delivered immutable payload (counts, masks, local label, policy, source ID); corrupted variants keep claimed source ID with a different digest |
| `delivery_id` | Hash of scenario ID, `source_event_id`, delivery ordinal, and payload variant (duplicates get distinct ordinals) |
| `scenario_id` | Hash of frozen scenario parameters, seed version, and intervention definition |
| `simulation_spec_id` | Hash of logical period, model, reference, config, and scenario inputs (excluding pacing and run IDs) |
| `run_id` | Opaque unique execution ID (kept on resume; fresh on new run) |
| `attempt_id` | Distinct inference attempt ID (never part of scientific comparison keys) |

`seed-v1` hashes `[integer_seed, scenario_family, source_event_id, purpose, ordinal]` and reads the first eight bytes as big-endian `u64` (selection fraction `u64 / 2^64`; delay in `[a, b]` is `a + u64 % (b - a + 1)`), keeping every decision independent of iteration order or platform RNGs. Run config is immutable once created; changing scientific settings starts a fresh run.

## 4. Observation envelope and time

Each envelope carries source/partition IDs, zone, `[source_start_utc, source_end_utc)`, local label, nullable count, canonical masks (`target_available = source_coverage_available AND NOT dst_ambiguous`), policy, payload digest, `delivery_id`, `simulated_arrival_utc`, class/ordinal, and scenario ID. Receipt/commit wall times stay separate.

| Timestamp | Contract |
|---|---|
| `simulated_arrival` | `source_end` plus configured nonnegative delay (never before completion) |
| origin `o` | Scheduled completed-hour label (even if unavailable) |
| logical issuance `I` | Exactly `o + 1h`, derived server-side |
| target | `[o + h, o + h + 1h)` for `h` in `{1, 3, 6, 24}` UTC hours |
| computation start/end | Actual wall time, never historical issuance |
| outcome availability | Earliest valid delivery after target completion (plus optional delay, 0 in initial experiments) |

Default timely arrival is `source_end`. Serving gates are `I >= 2026-01-01T05Z` (full-2025) and `I >= 2025-11-01T04Z` (original).

## 5. Clock and total ordering

`clock-v1` supports `step` (one boundary), paced runs (`1`, `60`, or `3600` virtual s per wall s), accelerated runs, pause/resume, and stop using monotonic timing. Speed affects waiting only and never skips or reorders work.

At each simulated instant `C`, phases run in fixed order and checkpoint on commit:

1. Deliveries ordered lexicographically by `delivery_id` (including duplicates, invalid variants, and warm-seed rows at that boundary).
2. Outcome release and matching for previously and newly delivered valid envelopes.
3. Completeness and outcome-deadline transitions (inclusive deadlines let same-instant arrivals win).
4. Forecast snapshot reservations (ordered by version, origin, horizon/model key), sealing the boundary and ledger cutoff before later arrivals apply.
5. Sequential forecast compute and publication (points, then `U01` `q10`/`q50`/`q90` at `h1`).
6. Monitoring evaluations, revisions, and finalization (by window end, key, revision), followed by alerts.
7. Boundary checkpoint and pending control application (resource pauses record their boundary/phase instead of fabricating events).

## 6. Delivery dispositions and inference history

Every generated delivery stores once by `delivery_id` (transport retries bump a receipt counter; distinct duplicate IDs persist separately). Primary dispositions are `applied`, `identical_duplicate`, `rejected_invalid`, `quarantined_conflict`, `valid_outcome_only`, and `valid_beyond_outcome_deadline`. Dropped deliveries appear in expected-inventory evidence with no fabricated receipt.

The first valid payload matching the canonical source digest wins; later conflicting payloads are quarantined. An invalid first delivery doesn't block a later valid original payload. Relative to `source_end = s`, deliveries are on time (`arrival <= s`), late (`arrival > s`), or overdue (no valid envelope by `s + 2h` inclusive).

At issuance `I` (`o = I - 1h`), inference sees only valid payloads with `source_start <= o`, `arrival <= I`, `ledger_seq <= sealed_cutoff`, and `arrival <= source_end + 24h` (plus the explicit warm-history seed). Over `[max(fit_start, o - 671h), o]`, missing payloads yield null counts and `effective_coverage = false`, while `ambiguous` follows the deterministic New York DST rule even without a payload. `F04` computes across the full 263-zone grid before slicing output.

`B02` and `B06` are not scheduled in core experiments; adding them would need chronological reconstruction from the seed and ledger rather than out-of-order `BaselineState.update` calls. `B05` reads its frozen summaries.

## 7. Warm history and immutable snapshots

Before initial issuance `I0`, the exact 672-hour context ending at `I0 - 1h` bootstraps from verified baseline partitions with durable bootstrap IDs and no faults, excluded from scored delivery and forecast populations. `snapshot-v1` stores run/config/source/model/reference IDs, `I`/`o`/`h`, grid and seed digests, max committed delivery sequence, and mask version.

Recovery reconstructs each snapshot strictly from the durable seed and delivery ledger at the original cutoff and arrival predicate, verifying the snapshot digest before inference. Source files validate lineage; they never substitute for missing ledger rows.

## 8. State machine, transactions, and commands

States (`state-machine-v1`): `initializing`, `paused`, `running`, `pausing`, `stopping`, `stopped`, `completed`, and `failed`.

| From | Allowed transitions |
|---|---|
| `initializing` | `paused` after setup; `failed` on unrecoverable setup error |
| `paused` | `running` (`start`/`resume`/`step` after admission); `stopping` (`stop`) |
| `running` | `pausing` (`pause`/resource trigger); `stopping` (`stop`); `completed` after drain/finalization; `failed` on integrity error |
| `pausing` | `paused` after safe commit; `failed` on unrecoverable error |
| `stopping` | `stopped` after commit and index release; `failed` on unrecoverable error |
| `stopped` / `completed` / `failed` | Terminal (restore uses an explicit recovery command, never normal resume) |

Interrupted nonterminal runs reopen `paused` with a recovered reason; interrupted stops finish stopping before accepting new commands. Commands persist `(command_id, expected_state_revision, action, payload_hash, result)`: identical retries return the stored result; mismatched payloads, stale revisions, invalid transitions, or competing active runs return `409`. Index reservation and per-run creation cannot share one cross-database atomic commit, so the host lock coordinates reservation, creation, validation, and release (max 64 descriptors; no silent deletion).

## 9. Prediction publication and equivalence

Reserve the job and snapshot first, run compute outside the write transaction, and commit the full job population (including failed/unavailable rows) atomically. Point key: `(run_id, model_id, zone, origin, horizon, point)`. `U01` commits the interval row plus all three quantile rows in one transaction (no partial triples). No ML fallback, rounding, or model substitution is permitted.

Within-run recovery requires exact agreement on keys, masks, statuses, nulls, counts, alerts, and statistical values, and `atol = rtol = 1e-6` for finite ML/quantile floats (`1e-12` for aggregated summaries). Deterministic seeds and ordering must match across Windows and Ubuntu.

## 10. Outcome eligibility, drain, and revisions

Outcomes are eligible when their target lies in the scored period and valid delivery/release arrives by `target_end + 7d` inclusive. Arrivals between 24 h and 7 d are outcome-only and never alter active forecast history. Statuses: `pending`, `matched_on_time`, `matched_late`, `source_unavailable`, `rejected_only_pending`, `missing_final`, `beyond_deadline_unscored`, and `outside_period`.

After `issuance_end`, forecasting stops and the run drains only deliveries for in-period targets through `scored_end + 7d` (early stops expose right-censoring). Provisional windows append revisions when support or values change; at `window_end + 7d`, windows finalize permanently and later arrivals remain unscored.

## 11. Restart, backup, and WAL recovery

Open SQLite WAL with `foreign_keys = ON`, `synchronous = FULL`, and 1 s busy timeout, running `quick_check` and `foreign_key_check` on startup (`integrity_check` before restore/acceptance). Never drop WAL/SHM files to force a database open.

Backups run only when paused and quiescent, using `sqlite3.Connection.backup` to a fresh file followed by integrity checks, hash, and manifest-last write. Restore creates a fresh recovery generation without overwriting existing evidence.

## 12. Resource bounds and retention

| Resource | Initial bound |
|---|---|
| Runtime | One active run, one heavy op (up to two analytical reads only when idle) |
| DuckDB | `1 GB` limit, 2 SQL threads, isolated `data/tmp/phase06/<run>/<op>/` spill (`1 GiB` ceiling) |
| Cache / execution | 8-bundle cache; sequential horizons and quantiles; no nested jobs |
| Memory | Target RSS `< 4 GiB`; cooperative pause if RSS `> 6 GiB` or free RAM `< 3 GiB` |
| Duration | Default 7 days, max 31 days (plus warm context and 7-day drain) |
| Per-run DB | Combined DB + WAL `<= 2 GiB` initially (revised conditionally up to `8 GiB` under ADR 029) |
| Logs / exports | `<= 100 MiB`/run logs (10 × 10 MiB segments); `<= 1 GiB`/run exports |
| Workspace / disk | `<= 10 GiB` initial aggregate cap (`20 GiB` conditional under ADR 029); `>= 10 GiB` free disk (`30 GiB` start / `20 GiB` active for large runs); max 64 index entries |
| Buffers | At most 24 h of deliveries plus one `<= 2,630`-row batch |

Sample RSS, available RAM, and spill every 100 ms alongside DB, WAL, log, and disk checks at each boundary (sampling may miss transient peaks). Pause cooperatively before hitting 90% of DB, log, or aggregate caps, or `< 10 GiB` free disk. Resume requires RSS `< 4 GiB`, free RAM `>= 3 GiB`, and feasible projected headroom. A real 48-hour smoke run precedes monthly execution under a 2× growth projection.

## 13. Guarantees and later amendments

This design provides deterministic scheduling, transactional state, idempotent publication, arrival-causal snapshots, and reproducible recovery within tolerances — not distributed exactly-once delivery, hard real-time latency, hard memory caps, or source-completeness proofs.

- **Continuation admission correction (2026-12-04):** Reading `R02` at 131 origins (942,772,224 bytes, 230,169 pages, 0 freelist) showed the `outcomes_status` index wasn't covered by the short-workload estimate. `v5` raised the estimate to 1,156 bytes/prediction and 1,070,000 bytes/evaluation revision, yielding 7,688,503,892 bytes — above the 90% threshold (7,489,349,222 bytes) for `7.75 GiB`, so resume was rejected until scope changed.
- **Resource-constrained M06.9 amendment (2026-12-04):** [Protocol 030](research/030-phase06-resource-constrained-experiment-protocol.md) and [ADR 030](architecture-decisions.md#adr-030) capped `R02` at February 16 00Z phase 3 (336 scored origins across 14 days + 19 auxiliary origins, finalizing `E9` while leaving `E10`–`E15` provisional) and used 12-hour `h1`/`h3`/`U01` fault cases (requiring `>= 2.5 GiB`, max `8 GiB`).
- **R02 memory-retry evidence (2026-12-05):** `R02` reached 332 of 355 origins before pausing again on February 15 at 01Z ([report 032](research/032-phase06-memory-retry-results.md)).
- **Bounded inventory speed-up (2026-12-05):** Cached `os.scandir` metadata cut live directory walks from 9.055377 s to 1.117979 s with exact byte agreement (5,938,089,745 bytes), leaving all caps and checks unchanged.
- **Protocol 030 execution (2026-12-05):** `R02` finished all 355 bounded origins (finalizing `E9` at `C16`) and all 13 revised controls passed (`1,420` primary hashes, 24 per case; `F08` recovered without rerunning forecasts). See [report 033](research/033-phase06-revised-operational-protocol-results.md).
- **Command-admission fix (2026-12-06):** New command revision/state checks now run before admission and repeat inside the write transaction, rolling back rejected commands and conflicts before launching any worker ([ADR 031](decisions/031-monitoring-and-command-transaction-boundaries.md)). Cross-database WAL power-loss atomicity remains outside SQLite's guarantee.
