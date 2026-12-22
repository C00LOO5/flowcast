# Remaining technical debt

These engineering limitations remain in the completed release.

| Area | What remains |
|---|---|
| Dependency declarations | The scientific package imports SciPy directly, though it is currently only pinned transitively at `scipy==1.18.1` (HiGHS is called through `scipy.optimize`). The forecasting freeze binds the existing root lockfile, so leaving it untouched avoids invalidating the freeze. The historical overnight controller also imports transitively pinned `psutil`. |
| Artifact portability | Serving the dashboard and verifying retained science both require the ignored local publications. Some older manifests still store original absolute paths. The app's import step validates artifact digests and tracks the current checkout's source and lockfile identity separately. |
| Frozen uncertainty summary (TD16) | Six validation macro pinball fields are null in the original publication. [Supplement 019](research/019-phase04-validation-uncertainty-supplement.md) supplies the defined-zone means; saved predictions and final benchmark metrics are unaffected. |
| Resource constraints (TD22/TD23) | The accepted operational replay is a bounded 355-origin run. A longer workload was deferred because of storage limits and shared-host memory pressure. See the [Phase 06 acceptance report](research/037-phase06-formal-acceptance.md). |
| Numerical reference scope (TD25) | The fixed decision census retains 12 numerical-artifact-inconclusive cases, one witnessed numerical infeasibility, and 156 historically qualified cases. The native HiGHS reference checked 115 of the 2,159 H01 epochs. See the [Phase 07 completion report](research/050-phase07-checkpoint-c-completion.md). |
| Application tooling | Starlette prints a `TestClient` deprecation warning. The MapLibre and ECharts bundles exceed Vite's advisory chunk-size warning. Hosted Chromium checks run on Ubuntu only. |

The [Phase 07 erratum](research/phase07-reporting-erratum.md) supersedes the published borough totals and fixes one utility transcription error. Earlier research records keep their original findings and dispositions as published.
