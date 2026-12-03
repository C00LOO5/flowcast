# Phase 05 Checkpoint B: local backend verification

**Date:** 2026-12-03, Europe/Berlin. Local Windows evidence. The owner accepted
Checkpoint A and authorized sequential M05.2–M05.5. This is application verification,
not an independent review or another Phase04 scientific audit. Frontend, push/merge,
hosted CI and release were not performed. All55 experimental fits remain consumed.

## Baseline and implementation

Started clean on `development/phase-05` at
`6358cb6ab415d401603aa28cd7c1b7dc9c5c4d19`; main/origin-main remain the accepted
`69d0bc205f6e36c104905e305be6d16610986124`. Local milestone commits:
M05.2 `bb30093`, M05.3 `b5ffab6`, M05.4 `7d4a4c2`. M05.5 adds verification,
operator/CI documentation and bounded CLI/resource handling. Its final commit is
reported in the handoff; no self-referential commit hash is embedded here.

`apps/backend/` owns pyproject/uv.lock, tracked runtime-catalog.json, synthetic tests
and src/flowcast_app. Modules separate configuration, catalog/import, registry,
resources, observations/geometry, forecasts, retained evidence, lifecycle, contracts,
HTTP, errors and logging. The scientific package remains editable and unchanged.
`tools/geography/` isolates the approved one-off converter dependencies.

The300-file/43-capability catalog pins actual identities and dependencies; missing or
corrupt mandatory dependencies fail the affected capability. Original and full-year
registries preserve completion markers, bounded paths, bundle/config/transform hashes,
feature contracts, source identities and fitting scopes. All30 bundles were loaded
during the dependency gate. Cache bound is eight bundles, with lazy loading and immutable
identity. Verified local import never overwrites existing publications. Public provenance
contains curated identities rather than absolute workstation paths. A fresh clone needs
owner-provided local artifacts; neither model training nor artifact redistribution is
an automatic recovery path.

## Exact lock and dependency gate

Root `/uv.lock -text` is narrowly scoped. Working bytes were restored directly from the
accepted Git blob without regeneration. Git/working/freeze SHA-256 all equal
`7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555`.
Original CRLF bytes are retained as evidence, not used as a replacement fingerprint.
Local Windows Git fixture checkouts under autocrlf=true/false/input preserve this identity.
Selected-freeze loading and existing scientific source identity validation succeed.
TD-17 is locally resolved; actual Ubuntu/hosted checkout verification remains pending.

Python3.12.10; separately locked FastAPI0.165.0/Pydantic2.14.4/Uvicorn0.55.0.
Backend resolution has51 packages,40 shared installed scientific packages unchanged;
123 root scientific lock constraints preserve the cross-platform dependency envelope.
Scientific NumPy2.5.5/pandas3.1.1/PyArrow26.0.1/DuckDB2.0.1/SciPy1.18.1/
scikit-learn1.9.1/LightGBM4.7.0 remain accepted versions. Source-derived PROJECT_ROOT
still resolves this checkout; changing artifact workspace does not relocate source identity.
Root scientific dependency declarations and lock blob are unchanged.

## Historical and geographical access

Canonical2025 and Q1-2026 baseline partitions preserve exact UTC keys, availability masks,
local labels with offsets, genuine zeros and missing values. Hourly queries are bounded
before reads by744 elapsed hours and50000 output rows. At263 zones,190 hours yields
49970 rows;191 hours yields50233 and is rejected. Explicit local daily/monthly aggregation
has a366-day bound plus the same row limit; partial totals/counts never imply complete
observations. Parameterized DuckDB reads use controlled paths. Cross-year history and
23/25-hour local dates are covered by synthetic tests and retained-artifact samples.

Official source: [TLC trip record page](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page),
exact authorized [boundary archive](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip).
Retrieved2026-12-03T08:32:26.119848Z, actual ZIP/Shapefile,1022574 original bytes,
SHA-256 `f6d711917bb4340f8f644d5366c51665489eb2d426dd1a4a55677721ae5adf17`.
Official HTML requests returned403; browser inspection confirmed the exact official link
and the direct archive succeeded. Status/headers/source bytes are retained accurately.

Isolated pyshp3.1.11/pyproj3.8.0/Shapely2.2.0 convert observed EPSG2263 NAD83/New York
Long Island US survey feet to WGS84 longitude/latitude, always_xy, network grids disabled,
nonballpark operation with reported4m accuracy. No simplification or repair. Polygon and
multipart geometries validate; all263 unique IDs1–263 reconcile with reference names and
boroughs, including Newark1; no missing/duplicate/unexpected IDs or264/265.
Derived3871682-byte GeoJSON SHA-256
`e04a9fcee14b03e2dd88ee77ab8a7196ef48bfcfd47bce973a01bea2ceec887a`;
completion manifest `236acbf7ee3b23d666ec08c7d779e360e35252486a62bcea406439c539e7d7a2`.
Acquisition/conversion/attribute reports and original/derived bytes are retained under
ignored data/reference/taxi-zones-v1. Applicable NYC terms and attribution are recorded;
no standalone redistribution license has been established. Local use only; no external
redistribution. The project MIT license does not license this dataset. Rendering needs
no paid API or external basemap requests.

## HTTP behavior and scientific contracts

All ten approved endpoints are implemented: `/health/live`, `/health/ready`,
`/api/v1/catalog`, `/zones`, `/zones/geometry`, `/observations`, `/replay`,
`POST /forecasts`, `/evaluations`, `/provenance/{id}` (last eight under /api/v1).
Typed contracts reject naive/non-hour origins, unknown/repeated parameters, unsupported
horizons, unbounded selections and path inputs.422/404/409/429/503 remain distinct;
finite serialization uses null plus reasons. Missing observations are ordinary data,
not a generic server failure. UUID request IDs and operation/status/duration/row logs
exclude result arrays. Native deployment is one loopback worker; no authentication,
remote execution, distributed queue or extra product endpoint.

All B00–B06/ML01–ML03 support1/3/6/24 elapsed UTC hours for original and full-year
versions; U01 is h1 only with three separate estimator identities. Original earliest
origin2025-11-01T03:00:00Z; full-year2026-01-01T04:00:00Z. Issuance is derived as o+1h,
target starts o+h; user timestamps cannot bypass eligibility. Original fit cutoff is
2025-09-01T04:00:00Z, selection boundary2025-11-01T04:00:00Z. Full-year fit/issuance
boundary2026-01-01T05:00:00Z. Computation time remains separate.

ML uses672 required all-zone UTC positions through origin, even for one-zone output;
unavailable values differ from absent positions. Future actuals never enter features.
Existing fitted transforms/features/predictors are reused. Statistical summaries are
saved, not fitted at startup/requests; B02/B06 reconstruct isolated origin-bounded state.
Raw/native/final/clipping/fallback/failure identities remain explicit. No ML fallback.
Independent U01 intervals need not contain ML03 and are never summed citywide.
Retained validation is research diagnostics; A is exposed historical comparison and B
is separately reserved temporal generalization, now inspected accepted evidence. Replay
does not claim forecasts were operationally issued. Actuals require separate observation
requests. A/B MASE scales and support/count definitions remain labelled. Six validation
macro-pinball values read the accepted supplement with its own identity, leaving TD-16
and original null fields untouched.

## Bounded retained-artifact parity

Six origins, all263 zones, all10 point models and four horizons:240 model/horizon batches,
63120 point rows;1578 U01 triples/4734 raw quantile values.789 fallback rows exercised.
Original/A origins:2025-11-02T05:00:00Z,11-03T05:00:00Z,11-09T05:00:00Z.
Full-year/B origins:2026-01-01T04:00:00Z,03-08T06:00:00Z,03-09T06:00:00Z.
These cover cross-year context, autumn ambiguity, spring transition and daily/weekly
missing seasonal references. Keys, eligibility, identities, availability, clipping,
fallback reasons, provenance and prediction values match. Statistical comparisons exact;
ML tolerance atol/rtol1e-6, observed maximum absolute difference **0.0**.

The first verifier redundantly verified provenance paths per row and was stopped after
faulthandler located repeated path/stat work; unique-provenance checking fixed the harness.
This changed no model or serving calculation. No full scientific evaluation population,
new fitting or reconstructed benchmark metrics were run. Sampling is bounded evidence,
not exhaustive mathematical equivalence across all origins.

## Verification evidence and limitations

Machine-local raw JSON/logs are retained under ignored
`data/processed/phase05-backend-verification-v1/`; tracked summaries preserve results
without publishing scientific artifacts. Earlier milestone regressions:

| Milestone | Passed | Seconds | Combined statement/branch coverage |
|---|---:|---:|---:|
| M05.2 |335|125.21|91.71%|
| M05.3 |343|118.98|91.62%|
| M05.4 final |371|164.37|92.34%|

The first M05.4 full run passed368 tests but89.77% failed the unchanged90% gate.
Meaningful saved-statistics shape/immutability and lifecycle success/failure tests remedied
the uncovered behavior; the failed run remains retained. An intermediate misplaced test
block was fixed after lint/NameError. Early sandboxed Windows HTTP attempts stalled in
asyncio socketpair initialization before app startup; permissioned execution succeeded.
Two native performance-harness startup attempts timed out: tracing found the strict
source-identity Git subprocess stalled with inherited stdin while a harness thread read
the same pipe. Controlled stop-file signaling/DEVNULL stdin fixed the harness; scientific
checks were neither bypassed nor modified. The first empty-log timeout and second traced
timeout remain retained. A foreground diagnostic server was stopped before measurements.

TD13/15 behavior is preserved; TD14 and TD16 corrections remain deferred. TD18 records
the locked Starlette/httpx TestClient deprecation and TD19 the one-off Shapely converter
warning. Neither warning was hidden by scientific package upgrades. Hosted Windows/Ubuntu
execution, independent Phase05 review and frontend acceptance remain later owner gates.

## Native performance and resources

Windows11 build26200, AMD Ryzen7 250 (8 cores/16 logical CPUs), owner16GB laptop;
CPU-only, no GPU use. One worker, two DuckDB threads,1GB/operation, eight-bundle cache,
one inference or two reads. Measured real loopback TCP with structured logging enabled,
50ms actual worker RSS/cache/spill sampling plus GetProcessMemoryInfo native lifetime
peak. The venv launcher is not the measured worker. Five new processes reached default
readiness in7.864/8.437/8.459/8.467/10.560s (chronological samples are retained in JSON),
median8.459s, nearest-rank p95/max10.560s. OS file cache was uncontrolled/warm; these are
fresh-process starts, not disk-cold results or stable tail evidence.

Every warm population used three excluded warmups then30 timed requests; all264 requests
succeeded. Times below include HTTP transfer and response serialization. Warm means
required model/data paths have been touched; cold model loading is excluded from these
latencies. First-use server durations remain in server-4.log. There was no simultaneous
regression/parity workload during the successful measurement run.

First-use server operation samples (one each, not tail estimates): default ML03 h1
already loaded by readiness1.273s; U01 first bundle loads3.562s; three additional
point horizons first loads3.029s; original ML03 first load0.743s; statistical state
first use1.126s. These are server operation timings, unlike the TCP warm table.

| Population | Rows/request | Median s | p95 s | Maximum s |
|---|---:|---:|---:|---:|
|24h all-zone observations,2026-01-01T05Z to01-02T05Z|6312|0.5188|0.6413|0.7645|
|31d zone1 observations,2025-12-01T05Z to2026-01-01T05Z|744|0.1188|0.1511|0.1534|
|24h all-zone ML03 h1 B replay,origins01-01T04Z to01-02T04Z|6312|0.7587|1.0181|1.2340|
|Full-year ML03 h1,origin2026-01-02T03Z|263|1.0436|1.1302|1.1576|
|Same point plus independent U01 h1|526|2.0789|2.5169|2.5191|
|Full-year ML03+B05,all four horizons,same origin|2104|1.9623|2.3311|2.3363|
|Original ML03 h1,origin2025-11-03T05Z|263|0.5443|0.5606|0.5656|
|Full-year B02+B06 h1,origin2026-01-02T03Z|526|1.0439|1.1884|1.6881|

The U01 row count counts one interval triple as a row, not three quantile rows.
The replay p95 exceeds the provisional1s target by18ms; its max is1.234s. This is a
disclosed engineering miss, not a scientific failure. It does not justify another index,
model change or optimization loop. ML03 h1, readiness and representative RSS targets pass
locally. These measurements do not guarantee other origins, hardware or stable tail latency.
One targeted cProfile replay+serialization diagnostic took2.193s with profiler overhead:
6312 row adapters consumed1.210s cumulative, timestamp parsing0.328s, recursive finite-value
cleaning0.778s (overlapping cumulative times); the artifact read consumed0.102s. This
identifies row/response normalization as the measured bottleneck rather than disk access.
Profiled timings are not substituted for the native latency population. No optimization
loop was opened for the18ms target miss. Exact installed physical memory is16435761152 bytes.

Peak native worker RSS901111808 bytes (0.839GiB), sampled peak899796992 bytes; cache
maximum8,323 hits/8 misses. Sampled spill peak0 bytes. A controlled heavy request returned200,
concurrent health200 in0.00336s and read429. Two concurrent49970-row reads both returned200;
third read429; oversized query422. No unexpected failures in the successful run. Health
timing is a single overlap sample, not a p95 claim. Tests additionally verify admission,
resource cleanup, cache eviction and spill failure behavior. Sampling can miss transient
spill/RSS events; the native lifetime peak captures memory maxima. DuckDB memory_limit
is not a process cap. No hard native deadline or process memory cap is claimed.

Initial startup failures are reported above rather than silently excluded as successful
cold samples. The configurable default60s soft operation budget yields503 after native
work completes; it cannot cancel LightGBM/DuckDB threads and holds admission until then.
No expensive unbounded requests or extra workers were introduced to meet these targets.

## Final comprehensive local verification

Scientific environment command:
`.venv/Scripts/python.exe -B -m pytest tests --basetemp=data/tmp/phase05-final-scientific
-o cache_dir=data/tmp/phase05-final-scientific-cache --cov=flowcast --cov-branch
--cov-fail-under=90 --cov-report=term -q`.
Result: **327 passed/171.23s/93.08% combined statement+branch coverage**.

Backend environment command:
`apps/backend/.venv/Scripts/python.exe -B -m pytest tests apps/backend/tests
--basetemp=data/tmp/phase05-final-combined-02 -o cache_dir=data/tmp/phase05-final-combined-cache-02
--cov=flowcast --cov=flowcast_app --cov-branch --cov-fail-under=90 --cov-report=term -q`.
Result: **375 passed/234.47s/92.95% combined coverage**, one known TD18 warning.
Coverage files use separate ignored COVERAGE_FILE paths. Breakdown from the same combined
coverage data: scientific3369/3550 statements and950/1090 branches (93.08% combined);
application1045/1105 statements and266/312 branches (**92.52% combined**). Application
coverage is reported meaningfully, not substituted for the unchanged combined90% gate.

The first final combined attempt stopped during collection because the new app test_cli
basename collided with tests/test_cli.py. Renaming only the new module to
test_application_cli.py resolved it; no scientific tests or production behavior changed.
The failed8.31s collection run remains retained. Final tests cover48 app cases, including
CLI/config/exit status, soft budget/release, model/state/context isolation, bundle integrity,
relocation, safe paths, UTC/DST/zero/missing, row/span limits, actual exclusion, uncertainty,
TD16, readiness, HTTP contracts, serialization and concurrency.

Ruff lint and full206-file formatting checks pass. Both `uv lock --check --project
apps/backend --offline` and the tools/geography equivalent pass (51/6 packages).
An initial sandbox cache-permission error was retried through the permissioned cache;
no lock was regenerated. The existing Windows/Ubuntu CI design now installs the isolated
backend and runs explicit combined scientific/app coverage in addition to the scientific
step. Normal CI uses only synthetic local fixtures, never large retained publications,
network downloads, parity or performance populations. Hosted execution was not triggered.

Final local artifact verification:182 protected files unchanged;300 catalog entries
verified;30 model bundles loaded; no src/tests/pyproject/root-lock Git diff against the
accepted main baseline. Root-lock committed/working/freeze identity still matches.
Curated anchor SHA-256 values:

| Accepted anchor | SHA-256 |
|---|---|
|Freeze configuration|`2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217`|
|Generalization completion|`6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674`|
|Independent review completion|`644682666f74f4fac119910e1f80b69aa8ac07f70876ecde07c9dfcd4b43a02f`|
|Application catalog|`b3e68de594df97e0f11117e4546de4ac79910bb4279b654abd9ee2f760228608`|

Final65-file Markdown link check passes with zero broken local links. Nine JSON blocks
parse (six API, two operator and one compact measured excerpt); three complete request/
response examples validate against Pydantic, and illustrated temporal/row-limit arithmetic
passes. Final whitespace and206-file Ruff formatting checks pass. Production schema tests
verify temporal arithmetic, eligibility and request-limit contracts. Source matching and
original fingerprints remain intact. No accepted scientific artifact was overwritten.

Final real-artifact HTTP smoke: live/ready/catalog/zones/observations/replay/evaluations/
provenance/geometry/forecasts all200; invalid full-year origin409; conditional geometry304.
Readiness default profile full-2025 is ready with all43 catalog capabilities available.
Actual response excerpts below omit envelope IDs/timestamps and other fields for brevity;
they are measured values, unlike illustrative specification examples:

```json
{
  "mode": "computed_inference",
  "zone_id": 1,
  "origin_utc": "2026-01-02T03:00:00Z",
  "logical_issued_at_utc": "2026-01-02T04:00:00Z",
  "target_start_utc": "2026-01-02T04:00:00Z",
  "model_version": "full-2025",
  "ML03_prediction": 0.3516440950297601,
  "B05_prediction": 0.11538461538461539,
  "U01_h1_lower": 0.0,
  "U01_h1_upper": 0.7896663574670254,
  "target_available": null,
  "target_availability_reason": "not_queried"
}
```

This excerpt is a compact cross-row presentation, not an additional response schema.
The actual ML03 bundle digest is
`49443aac5868c865c212151a58ce8186993b41b875a7bde2af08aea79f6b7a88`.
Actual missing-observation row: zone1,2025-11-02T05:00:00Z, local01:00:00-04:00,
pickup_count=null, target_available=false, source_coverage_available=true,
dst_ambiguous=true, availability_reason=dst_ambiguous (HTTP200).
Actual invalid-origin error: code=model_unavailable_at_origin, full-2025 origin
2025-12-31T23:00:00Z, earliest_origin_utc=2026-01-01T04:00:00Z (HTTP409).

## Retention and checkpoint disposition

The [exact storage inventory](../plans/phase-05-storage-retention.md) records7,153,320,489
logical workspace bytes before final documentation/commit, including protected dependency
environments and Git history. Identified new retained backend/GIS environments, geography
and evidence occupy560,356,270 bytes; exact total workspace growth has no matching initial
snapshot and is not asserted.27 exact synthetic fixture/tool-cache candidates total
91,661,879 bytes, requiring separate owner approval. Actual recovered0; no deletion.
Accepted raw/reference/model/scientific/review evidence remains retained. Geometry and
application evidence remain local/ignored; source/tests/docs/locks/catalog are tracked.

M05.2–M05.5 are locally complete. No material scientific parity/resource blocker remains.
TD17 has local Windows evidence; Ubuntu/hosted verification is pending. TD18/19 maintenance
warnings and TD20's minor replay target miss are nonblocking disclosed debt. Future real
dashboard interaction may justify targeted response-adapter optimization, not speculative
refactoring. Local operator commands are in the [backend guide](../../apps/backend/README.md).
The backend is ready as the basis for M05.6–M05.9, subject to owner Checkpoint B review
and explicit Checkpoint C authorization. Stop here: no frontend, hosted CI, independent
review, public deployment, push/merge or further experimental fits are authorized/performed.
