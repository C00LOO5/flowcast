# Remaining technical debt

The completed release retains the following engineering limitations.

| Area | Limitation |
|---|---|
| Dependency declarations | The scientific package directly imports SciPy, which is currently pinned transitively at `scipy==1.18.1`. HiGHS is accessed through `scipy.optimize`. The accepted forecasting freeze binds the existing root lockfile. The historical overnight controller also imports transitively pinned `psutil`. |
| Artifact portability | Running the dashboard or verifying retained science requires the ignored local publications. Some historical manifests contain original absolute paths. The current application import validates artifact digests and keeps the checkout's source and lockfile provenance separate. |
| Frozen uncertainty summary (TD16) | Six validation macro pinball fields in the original publication are null. [Supplement 019](research/019-phase04-validation-uncertainty-supplement.md) supplies the defined-zone means. Retained predictions and final benchmark metrics are unaffected. |
| Resource constraints (TD22/TD23) | The accepted operational replay is a bounded 355-origin run. The original longer workload was deferred under storage and shared-host memory constraints. See the [Phase 06 acceptance report](research/037-phase06-formal-acceptance.md). |
| Numerical reference scope (TD25) | The fixed decision census retains 12 numerical-artifact-inconclusive cases, one witnessed numerical infeasibility, and 156 historically qualified cases. The native reference independently checked 115 of the 2,159 H01 epochs. See the [Phase 07 completion report](research/050-phase07-checkpoint-c-completion.md). |
| Application tooling | Starlette emits a TestClient deprecation warning. The MapLibre and ECharts chunks exceed Vite's advisory size warning. The hosted Chromium checks run on Ubuntu. |

The [Phase 07 erratum](research/phase07-reporting-erratum.md) supersedes the
published borough breakdown and corrects one utility transcription. The
historical research records retain the original findings and dispositions.
