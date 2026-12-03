# Phase 04 formal acceptance

**Date:** 2026-12-03 (Europe/Berlin). **Status:** Phase 04 and M04.10 formally accepted by the owner. Scientific/implementation work, regular PR3 merge, merged-main verification and the exact authorized cleanup are complete. Actual outcomes are recorded below; final documentation follows normal PR/CI safeguards. Phase 05 has not started.

## Acceptance and milestone completion

The owner formally accepted Phase 04 after successful independent review, supplementary reporting and hosted Windows/Ubuntu CI at `6d64a2566ebb79b79aeb0244769701bfcafa87e8`. This closure session verified that clean `development/phase-04` checkout, synchronization with origin, [PR #3](https://github.com/C00LOO5/flowcast/pull/3) open against main at the same SHA, and the accepted successful run. The owner authorizes a documentation closure commit, final-revision CI, a regular two-parent merge, local main synchronization and only the inventoried storage cleanup. Preserve the development branch and milestone history.

| Milestone | Completed output and acceptance |
|---|---|
| M04.1 | Architecture/methodology, exact temporal folds, candidate/feature/uncertainty/resource/artifact contracts; accepted at ddc81a7 |
| M04.2 | Shared leakage-safe causal feature builder and F01-F05 registry; Stage A accepted |
| M04.3 | Versioned feature/training contracts and fold-isolated fitting datasets; Stage A accepted |
| M04.4 | Global sparse Ridge, constrained predictions, serialization and bounded pilot; Stage A accepted |
| M04.5 | LightGBM L1/Poisson, categorical mappings, serialization and bounded pilots; Stage A accepted at e4d7a7b |
| M04.6 | Two-fold h1 candidate search and deterministic fixed-iteration derivation; Stage B accepted |
| M04.7 | Five cumulative ablations, bounded interpretability, h1 quantile uncertainty; Stage B accepted |
| M04.8 | Final validation selection, inference CLI, immutable model publication and complete experiment freeze; Stage B accepted at 0a8537f |
| M04.9 | Frozen exposed-2025 historical comparison, approved Q1 acquisition/baseline preprocessing, full-2025 refits and separate 2026 generalization; Stage C now formally accepted |
| M04.10 | Final research/verification, independent review, reporting supplement, hosted CI and owner acceptance; formally complete |

## Review and hosted evidence

[Independent review 018](018-phase04-independent-review.md) reviewed `3806e5af95163629e30f0d6ed90216a98f2789fc` and returned **Accept pending hosted CI**. Critical0, High0, Medium0, Low1; no blocking scientific or engineering defect. Its retained evidence includes665 child hashes/186 manifests,15 monthly raw hashes,8,000 independently reconstructed metrics, complete Q1 raw aggregation with zero mismatches,30 loaded final bundles and60 sampled inference batches/15,780 raw predictions with maximum absolute difference0.0. Full-population aggregation/metric checks remain distinct from sampled inference and inspected historical resource measurements. Prior Q1 non-exposure is owner-confirmed testimony, not independently established.

The Low validation reporting omission is supplemented by [report019](019-phase04-validation-uncertainty-supplement.md): six individual raw/final macro quantile pinball values were calculated from retained per-zone metrics using equal-weight defined-zone means and independently checked by compensated summation. All263 zones were included, no undefined exclusions. Original predictions, summaries/manifests, selection and freeze remain unchanged. **TD-16's implementation correction remains Low/deferred** until the reporting component is next materially revised; it is not reopened here.

Accepted hosted [run46993581521](https://github.com/C00LOO5/flowcast/actions/runs/46993581521), at6d64a2566ebb79b79aeb0244769701bfcafa87e8:

| Hosted platform | Tests | Seconds | Combined statement/branch coverage | Ruff lint/format |
|---|---:|---:|---:|---|
| [Windows](https://github.com/C00LOO5/flowcast/actions/runs/46993581521/job/143866835478) | 327 passed | 90.75 | 93.04% | Passed |
| [Ubuntu](https://github.com/C00LOO5/flowcast/actions/runs/46993581521/job/143866835135) | 327 passed | 86.75 | 92.24% | Passed |

The unchanged90% combined coverage gate is satisfied on both platforms. Hosted synthetic regression verifies portability and engineering invariants; it does not independently reconstruct canonical scientific outcomes. Reviewer327 tests/116.98s/93.00% and implementation-local327/117.03s/93.00% are separate historical runs. Hosted metadata/logs are retained under `data/processed/phase04-hosted-ci-v1/run-46993581521/`; its manifest SHA-256 is `17acaa699c8f19a54be03ee1453bb3a050eb636ade35f9404fb55da263d895c9`.

## Accepted frozen conclusions

Global direct-horizon models forecast recorded pickups across263 zones at1/3/6/24 elapsed UTC hours; h1 remains primary. **ML03 Poisson, F04 features and B05 comparator remain frozen**. Ridge uses alpha10000; LightGBM L1/Poisson use T3 (63 leaves, minimum100 leaf rows, L2=10), learning rate0.05, fixed749/1000 rounds respectively. The same h1-selected configurations apply across horizons. U01 quantiles0.1/0.5/0.9 inherit ML02 T3/F04/749 at h1. Raw finite regression predictions are clipped at zero without rounding; nonfinite outputs remain failures, no ML fallback. Quantiles are clipped then rearranged ascending.

Independently reconstructed January-March2026 pooled common-support MAE improvements of ML03 against preselected B05 are:

| Horizon | MAE improvement |
|---|---:|
| h1 | 32.4828% |
| h3 | 17.9223% |
| h6 | 10.9142% |
| h24 | 7.7745% |

These are paired observed error reductions, not statistical-significance claims or a new selection criterion. All models/controls, negative longer-horizon Ridge comparisons and metric tradeoffs remain in [benchmark016](016-phase04-final-benchmark.md). B05 is validation-preselected rather than retrospectively chosen from final outcomes.

Experiment A preserves January-August2025 training, September-October validation and no final refit before the **previously exposed** November-December historical comparison. It is not an untouched test set. Experiment B preserves the frozen full-2025 refit policy, owner-confirmed previously unexamined Q1-2026 temporal generalization, fixed fitted parameters with causal observation-state updates, common support and boundary exclusions. Training scales differ, so A/B MASE remain separately reported. Subsequent outcome-guided development must reclassify Q1 as exposed evidence.

Qualifications remain: recorded fulfilled pickups are not latent demand; timely completed-hour observations are assumed, not demonstrated by monthly TLC publication; coverage is a proxy; autumn ambiguity and missing observations persist. Finite seasonal history, one future quarter, validation reuse, ML02-led shared feature selection, shared h1 tuning, iteration transfer and the Poisson cap limit conclusions. Feature importance is not causal evidence. Nominal80% marginal intervals do not establish calibration, uniform activity-level coverage or a joint spatial demand distribution. No new significance, operational timeliness or calibrated-uncertainty claim is made.

## Fit accounting, integrity and reproducibility

**55/55 experimental calls completed:** three Stage A pilots,18 development, five ablation,11 remaining point, three quantile and15 full-year refits. No failed/interrupted experimental fit is hidden; the RAM headroom preflight allocated no call. Synthetic test fits remain separate. No additional training, tuning, calibration, feature search or benchmark rerun is authorized or performed by closure.

This session verified the three owner-supplied anchors before changes:

| Original artifact | SHA-256 |
|---|---|
| Experiment freeze | `2aec6cb0483eea21095be4defeaaba8d2a9fc97b2e5665d4e2fa51501c276217` |
| Generalization manifest | `6e6d7afb31e37c8d02c9c2fbca9205d2be12a58545436b1deb9ef44c44b31674` |
| Independent-review retention manifest | `644682666f74f4fac119910e1f80b69aa8ac07f70876ecde07c9dfcd4b43a02f` |

Preserve original2025/2026 raw/reference inputs, canonical Phase02 and accepted Phase03 publications, required Stage A/B/C evidence, original/refitted bundles, feature/category/transform contracts, freeze, ledgers/resources, predictions/metrics, exact execution-source snapshots, reviewer/supplement/hosted evidence, dependency environment/lock and provenance. Original scientific manifests/publications must not be modified. Reproduction instructions in reports015-019 are not authority to rerun exhausted training allocations or overwrite immutable evidence.

TD-13 retains explicitly versioned exact-byte/CRLF-normalized identities without changing legacy fingerprints; exact historical source snapshots remain required. TD-15 retains bounded reference relocation with mandatory original digest validation. TD-14 stays deferred at SES alpha1; TD-16 stays deferred as described above. No unrelated debt is reopened.

## Administrative closure and authorization boundary

The owner formally accepts Phase04 and M04.10 now. A closure commit must pass both hosted jobs on its final PR revision before a regular two-parent PR3 merge. Verify synchronized clean local/origin main and merged-main CI before cleanup. The exact cleanup authority is `data/processed/phase04-review-retention-v1/inventory.json`: **77 roots /273,830,595 logical bytes**. Revalidate each path/population, skip material discrepancies, confirm idle processes, protect links and retain pre/post protected-artifact hashes. Actual cleanup counts/sizes must be recorded afterward in the [storage record](../plans/phase-04-storage-retention.md) and [development log](../development-log.md), through a normal follow-up branch/PR/CI if needed.

No branch deletion, history rewriting, Git garbage collection, broad cleanup, additional independent audit, ML experiment or Phase05 implementation is authorized. Stop after closure and await owner authorization.

## Executed merge and cleanup outcomes

Closure commit `07827c2a7641482192a1fa2803a701f7973cf63f` passed [final PR3 CI47017118870](https://github.com/C00LOO5/flowcast/actions/runs/47017118870): Windows327 tests/155.88s/93.12% combined coverage, Ubuntu327/93.15s/92.24%; Ruff passed on both. PR3 merged with regular two-parent commit `50e0872c400b3959382723d83f6cf641ddc40914`, parents97b553b3 and07827c2a. Local main synchronized cleanly with origin/main; development/phase-04 and full milestone history were preserved. No squash, rebase or branch deletion.

[Merged-main CI47017721549](https://github.com/C00LOO5/flowcast/actions/runs/47017721549) passed Windows327/165.40s/93.12% and Ubuntu327/65.43s/92.24%, Ruff passed. These subsequent hosted runs remain distinct from the original owner-accepted run and independent scientific checks. The unchanged90% gate passed throughout; no CI remediation or coverage changes occurred.

After that successful merged-main verification, exact-authority cleanup removed **77 roots, zero skips,273,830,595 logical bytes**. Workspace measured6,252,876,886 bytes immediately before and5,979,046,291 after, matching the removed-byte sum. All2,551 protected file hashes and165 retained link targets matched; all three supplied anchors remained unchanged.950 links/junctions within approved roots were unlinked without following targets. Superseded StageA metadata copies, original raw/reference/canonical publications, required scientific/model/reviewer/supplement/hosted evidence, environment and Git were preserved. No extra root, cache outside the inventory or Git garbage was removed.

See the [actual storage record](../plans/phase-04-storage-retention.md) for precise measurement semantics, paths and hashes. Required cleanup evidence is `data/processed/phase04-closure-v1/cleanup/`; outcomes SHA-256 `a218ea910fb280b1a3abdd6aa28cf7045bf27ac34e1be909fadaa03c29fb4d22`, completion manifest `bc5cca633265cc0befde884747e641511097c07c16836237a828fe44b2305fe3`. Actual-outcome documentation is being published through a normal follow-up branch/PR/hosted-CI process; subsequent final-main revision/check records are retained under `phase04-closure-v1` rather than claiming that a prior run validates a later commit.

Phase04/M04.10 are accepted and complete, with merge and authorized cleanup executed. Outstanding TD-14/TD-16 deferrals and TD-13/TD-15 support scope remain unchanged. No additional experimental fits, benchmark reruns, independent audit or Phase05 work occurred.
