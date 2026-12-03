# FlowCast frontend

Standalone React/TypeScript/Vite application. Node **24.23.0** is the verification
baseline (`.node-version`, engines24.x); npm11.x, exact package versions and package-lock
are committed. System Node26 was left untouched; local verification uses an isolated
Node24 runtime under ignored data/tmp/phase05-node24. No Python lock is changed.

From the repository root, with Node24/npm11 on PATH:

```powershell
npm --prefix apps/frontend ci
npm --prefix apps/frontend run dev
npm --prefix apps/frontend run typecheck
npm --prefix apps/frontend test
npm --prefix apps/frontend run build
```

Vite binds127.0.0.1 and proxies /api and /health to the loopback backend on8000. Start
the backend using its [operator guide](../backend/README.md). Production integration
now serves the compiled build from backend8000; Vite is for development only.

Contracts come from actual `create_app().openapi()` using the small maintained exporter:

```powershell
apps/backend/.venv/Scripts/python.exe -B scripts/export_application_contracts.py
apps/backend/.venv/Scripts/python.exe -B scripts/export_application_contracts.py --check
```

Generated TypeScript and JSON schemas are tracked; runtime API validation checks required
fields, shapes, unions/enums and finite numeric types before typed consumers receive data.
Untyped catalog metadata has its own explicit runtime shape. Tests verify malformed data,
null/zero, errors and cancellation/generation guards. Contract checks require the backend
software environment, not retained scientific artifacts. No large code-generation system.

Browser tests use synthetic API responses, not ignored publications or downloads:

```powershell
cd apps/frontend
npx playwright install chromium --only-shell
npm run test:browser
cd ../..
```

Playwright uses a compiled Vite preview on127.0.0.1:4173 and one browser worker.
The software-rendered WebGL arguments support CPU-first local testing. Browser installation
is a separate setup operation. Local browser files/evidence stay ignored and are never
redistributed. Real-artifact visual verification is separate from mocked browser tests.

## Explore behavior

The map uses the backend's official263-feature GeoJSON, including Newark. MapLibre's
worker is an explicit bundled local asset; no tiles, sprites, remote fonts or basemap.
Map selection and the keyboard-accessible zone list share selection with history/table.
Search/borough filters affect display only. All-zone observations are one hour/263 rows;
selected-zone history is48 hours or explicit preceding28 daily/12 monthly buckets.
Daily/monthly bounds are New York calendar midnights; UTC queries stay authoritative.

Fixed shared hourly bins: zero, >0–<10,10–<50,50–<100,100–<250,250–<500,500+.
Gray means unavailable, pale means genuine zero, faded means filtered. The same scale
is retained for forecast comparisons. Incomplete aggregated totals remain null; tables
show observed-hour support and explicitly partial subtotals. Sparse data is not interpolated.
UTC controls submit explicitly; local labels include GMT offsets and never drive arithmetic.

Prettier3.10.2 is development-only formatting tooling; `npm run format:check` checks the
hand-maintained TypeScript/JSX/CSS. Generated schema/types retain exporter formatting.
Initial real browser inspection caught a worker URL resolving to HTML; explicit local
worker bundling fixed it. Desktop1440×1000 and390×844 captures are retained locally under
data/processed/phase05-frontend-verification-v1/m057-responsive-*.png. All263 zones render,
Newark is selectable, unavailable autumn observations remain gray/null, no external
runtime requests or browser-console errors were observed in the successful check.

## Forecast and evidence behavior

Forecast and Replay requires explicit submission in both modes. Retained predictions are
read from accepted artifacts; computed inference calls frozen estimators for one origin.
Shared zone/hour/version/horizon selection survives navigation; result caches do not.
Changing request controls hides stale results. Presentation changes can inspect already
returned all-zone/all-horizon values without another inference. Client requests are
sequenced with at most eight pending selections; cancelled queued work is skipped.
429 is displayed without automatic retries. Native server work may continue after abort.

Retained chart history uses up to24 rolling origins at the displayed horizon. Computed
charts use sparse direct-horizon scatter points, never an invented trajectory. Missing
or unqueried intermediate hours break observation/retained lines. Actual comparison
requires a separate button/query and distinguishes not queried, unavailable, query
failure and available zero. U01 h1 uses independent quantile estimators, an uncalibrated
nominal80% interval and separate q50 marker; no forced ML03 containment or citywide sum.
Diagnostics expose raw/native/final, clipping, fallback, failures and model identities.

Evidence reads accepted metrics/support/counts, separates A/B MASE scales and labels
validation as diagnostics. Six macro-pinball values retain supplementary provenance;
original nulls remain undefined. Curated provenance opens a keyboard-trapped native
dialog with Escape/Close and dependency links. No arbitrary local paths are accepted.
The32.4828% reference is explicitly Experiment B, h1 MAE, ML03 versus B05 and carries
the accepted aggregate/future/significance qualifications.

Native navigation uses /explore, /forecast and /evidence, with reload/back behavior.
No frontend router/state/UI kit is required. The server serves only these known UI paths
and bounded compiled assets; API404s and arbitrary file paths never become an HTML fallback.
Explore retains map/chart instances across loads, marks previous map values stale and
keeps their original UTC label. Charts are cleared/hidden during a new selection load.

Checkpoint C real-artifact evidence is in [report022](../../docs/research/022-phase05-frontend-integration-verification.md).
The native verification harness can run with FLOWCAST_INTEGRATED=1 and
FLOWCAST_FULL_VIEWS=1 using the existing local artifacts and installed Playwright browser;
it launches no frontend serving process. Runtime inspection blocks all non-loopback HTTP
requests and records attempts, WebSockets, errors, identities and screenshot contexts.
The17 unit/integration and five mocked browser tests remain separate from this local smoke.
No frontend percentage coverage gate is invented. Large MapLibre/ECharts bundle warnings
remain disclosed (TD21); no speculative rewrite or threshold suppression.
