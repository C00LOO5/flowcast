import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { catalog, zones } from './api/client';
import { useLoad } from './state/load';
import { Section, Status } from './components/Shared';
import { shift } from './state/time';
import type { Selection } from './state/explore';
const Explore = lazy(() => import('./views/Explore'));

const pages = ['Explore', 'Forecast and Replay', 'Evidence and Provenance'] as const;
export default function App() {
  const [page, setPage] = useState(0);
  const title = useRef<HTMLHeadingElement>(null);
  const mounted = useRef(false);
  const [selection, select] = useState<Selection>({ zone: 161, hour: '' });
  const data = useLoad(
    async (signal) => ({ catalog: await catalog(signal), zones: (await zones(signal)).data }),
    'metadata',
  );
  useEffect(() => {
    if (mounted.current) title.current?.focus();
    mounted.current = true;
  }, [page]);
  return (
    <div className="application">
      <a className="skip" href="#workspace">
        Skip to workspace
      </a>
      <aside className="sidebar">
        <a href="#explore" className="brand" onClick={() => setPage(0)}>
          <span className="brand-mark">F</span>FLOWCAST
          <span className="brand-sub">MOBILITY ATLAS</span>
        </a>
        <p className="sidebar-label">LOCAL RESEARCH WORKSPACE</p>
        <nav aria-label="Primary">
          {pages.map((name, i) => (
            <button
              key={name}
              aria-current={page === i ? 'page' : undefined}
              onClick={() => setPage(i)}
            >
              <span className="nav-number">0{i + 1}</span>
              {name}
            </button>
          ))}
        </nav>
        <div className="sidebar-foot">
          <span className="tag">HISTORICAL DATA</span>
          <p>
            Recorded fulfilled Yellow Taxi pickups.
            <br />
            263 mapped zones · New York
          </p>
          <small>No live observations or latent demand estimates.</small>
        </div>
      </aside>
      <main id="workspace">
        <div className="topline">
          <span>NYC YELLOW TAXI / HISTORICAL ANALYTICS</span>
          <span className="tag">LOCAL · CPU</span>
        </div>
        <h1 ref={title} tabIndex={-1}>
          {pages[page]}
        </h1>
        <p className="intro">
          Understand recorded mobility. Inspect forecasts with their evidence.
        </p>
        <Status state={data}>
          {data.data && (
            <Suspense
              fallback={
                <div className="loading" role="status">
                  Loading workspace…
                </div>
              }
            >
              {page === 0 ? (
                <Explore
                  catalog={data.data.catalog}
                  zones={data.data.zones}
                  selection={{
                    ...selection,
                    hour:
                      selection.hour || shift(data.data.catalog.observation_bounds.end_utc, -24),
                  }}
                  select={select}
                />
              ) : (
                <div className="panel">
                  <Section eyebrow="WORKSPACE FOUNDATION" title={pages[page] ?? 'Explore'} />
                  <p>
                    Verified API connected. {data.data.zones.length} mapped zones;{' '}
                    {data.data.catalog.capabilities.filter((c) => c.status === 'ready').length}{' '}
                    capabilities available.
                  </p>
                  <p>
                    {page === 1
                      ? 'Retained replay and explicitly submitted inference will share this workspace.'
                      : 'Accepted validation, A/B evidence and curated provenance will be available here.'}
                  </p>
                </div>
              )}
            </Suspense>
          )}
        </Status>
        <footer>
          Retrospective analysis under a timely completed-hour observation assumption. UTC is
          authoritative.
        </footer>
      </main>
    </div>
  );
}
