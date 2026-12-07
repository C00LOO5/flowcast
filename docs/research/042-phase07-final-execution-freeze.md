# Phase 07 final execution freeze and admission

Date: 2026-12-07. Owner authorizes activation after the implemented API/dashboard gates
and unchanged methodological/resource admission. No M07.10 or external Git action.

Verified implementation source commit:
`248a63c9b81eb3527a342134f4804858da1002f8`.
Immutable freeze: `data/processed/phase07c-verification-v1/final-execution-freeze.json`.
SHA-256: `cb02ef3157336f5e63aefbdcf3d03af345814ef899fbec95c25c5eacafa6fa82`.
This document records its identity before any final outcome evaluation. It does not
claim execution completed. The runner requires this identity in a clean local commit
before activation, rechecks frozen code/artifacts/locks, and takes the existing OS lock.

The freeze fixes the source/protocol/authorization/catalog/model/artifact/lock identities,
full-2025 model version, exact scenario references, D00–D07 one-factor definitions,
eight logical/seven physical primary policies, P04=P06 alias, Q1 2159-hour schedule,
three sensitivity weeks (503h), separate S01 q10 and H01 hindsight. It enumerates all
620 fixed reference slots:460 D00,42 sensitivity,3 S01,115 H01. The physical matrix
remains35,380 decisions/9,304,940 rows and18,340 specialized calls; baseline17,040.
No selection, forecast, capacity, penalty or support is tuned on realized outcomes.

Historical178 primary/178 secondary/96 LP remain consumed. Owner authorizes620 additional
primary and at most620 secondary, zero LP, yielding cumulative798/798/1596 MILP caps.
Historical LP72+accepted24 exception is retained. Limits remain primary2s/secondary5s;
no retries or cap increases. Exact F, minimum adjustment, feasibility and numerical
verification remain distinct. Any nonoptimal reference stops the workload; retained
incumbents and timeouts never establish optimality or regret.

Measured development compression supports108,910,064 projected remaining bytes including
64MiB evidence; add128MiB dedicated recovery-journal reserve:243,127,792 bytes remaining.
Fresh retained41,322,625 plus twice243,127,792 =527,578,209 bytes, below1,073,741,824.
Adding a full1GiB temporary reserve gives1,601,320,033 bytes, below90% of3GiB
(2,899,102,924.8). No cleanup, precision reduction or omitted required rows.
These are conservative projections, not measured Q1 output guarantees.

Historical conservative guard carry568.8992156001768s, measured compression198.5186111s,
two actual browser segments30.8291612s, measured serialization diagnostic loops plus5s
startup reserve and actual preparation are carried. The frozen projected cumulative guard
charge is13,971.256820266424s against14,400s, preserving the accepted future25% runtime
margin. Actual worker startup, validation, publication/restart overhead and nested invocation
timings remain charged. Unknown interrupted worker duration reserves300s, never zero.
Regression/tests/docs/integrity hashing are separately recorded, as in accepted B accounting.

Fresh preparation resource evidence is `resources-freeze-preparation.json`; actual activation
must repeat admission. Guard requirements remain available>=3GiB, RSS admission<4/running<=6GiB,
one sequential CPU worker under300s,1GiB retained/1GiB temporary,3GiB aggregate,
30GiB admission/20GiB running disk reserves. The existing OS host lock is shared without
opening/modifying operational databases. Daily immutable gzipJSON/zstdParquet partitions
have exact payload/readback/member verification; completion manifests are last. Durable
allocation/reference/evaluation caches bind freeze and materially relevant inputs/settings.
Started invocation records are fsynced before work; failed/interrupted attempts stay consumed.

Reproduction commands (fresh owner-authorized destinations and accepted local artifacts):
`apps/backend/.venv/Scripts/python.exe -B scripts/run_decision_research.py --prepare`,
then record the freeze SHA in a local commit, then bounded fresh workers
`apps/backend/.venv/Scripts/python.exe -B scripts/run_decision_research.py --segment N`.
Set OMP/OPENBLAS/MKL threads to1. Existing evidence destinations are exclusive; do not
overwrite the freeze, ledgers or publications. A retained blocker prohibits automatic new work.
