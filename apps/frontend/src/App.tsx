import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { catalog, zones } from './api/client';
import { useLoad } from './state/load';
import { Status } from './components/Shared';
import { Provenance } from './components/Provenance';
import { shift } from './state/time';
import type { Selection } from './state/explore';
const Explore = lazy(() => import('./views/Explore'));
const Forecast = lazy(() => import('./views/Forecast'));
const Evidence = lazy(() => import('./views/Evidence'));
const Operations = lazy(() => import('./views/Operations'));
const Decisions = lazy(() => import('./views/Decisions'));

const pages = [
  'Explore',
  'Forecast and Replay',
  'Evidence and Provenance',
  'Operations — Simulation',
  'Decision Allocation — Simulation',
] as const;
const routes = ['/explore', '/forecast', '/evidence', '/operations', '/decisions'];
const routePage = () => Math.max(0, routes.indexOf(window.location.pathname));
export default function App() {
  const [page, setPage] = useState(routePage);
  const navigate = (page: number) => {
    window.history.pushState(null, '', routes[page] ?? '/explore');
    setPage(page);
  };
  const title = useRef<HTMLHeadingElement>(null);
  const mounted = useRef(false);
  const [selection, select] = useState<Selection>({ zone: 161, hour: '' });
  const data = useLoad((signal) => catalog(signal), 'metadata');
  const zoneData = useLoad((signal) => zones(signal), 'zones', !!data.data);
  const [provenanceID, showProvenance] = useState('');
  useEffect(() => {
    if (mounted.current) title.current?.focus();
    mounted.current = true;
  }, [page]);
  useEffect(() => {
    const changed = () => setPage(routePage());
    window.addEventListener('popstate', changed);
    return () => window.removeEventListener('popstate', changed);
  }, []);
  return (
    <div className="application">
      <a className="skip" href="#workspace">
        Skip to workspace
      </a>
      <aside className="sidebar">
        <a
          href="/explore"
          className="brand"
          onClick={(event) => {
            event.preventDefault();
            navigate(0);
          }}
        >
          <span className="brand-mark">F</span>FLOWCAST
          <span className="brand-sub">MOBILITY ATLAS</span>
        </a>
        <p className="sidebar-label">LOCAL RESEARCH WORKSPACE</p>
        <nav aria-label="Primary">
          {pages.map((name, i) => (
            <button
              key={name}
              aria-current={page === i ? 'page' : undefined}
              onClick={() => navigate(i)}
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
        {page === 3 && (
          <div className="notice simulation-banner" role="note">
            <strong>SIMULATED HISTORICAL OPERATION</strong>
            <p>
              Controlled arrival of historical observations. Virtual time and actual execution are
              separate. No live TLC feed or automatic model changes.
            </p>
          </div>
        )}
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
                  catalog={data.data}
                  zones={zoneData.data?.data ?? []}
                  selection={{
                    ...selection,
                    hour: selection.hour || shift(data.data.observation_bounds.end_utc, -24),
                  }}
                  select={select}
                />
              ) : page === 1 ? (
                <Forecast
                  catalog={data.data}
                  zones={zoneData.data?.data ?? []}
                  selection={{
                    ...selection,
                    hour: selection.hour || shift(data.data.observation_bounds.end_utc, -24),
                  }}
                  select={select}
                  showProvenance={showProvenance}
                />
              ) : page === 2 ? (
                <Evidence
                  catalog={data.data}
                  zones={zoneData.data?.data ?? []}
                  selection={selection}
                  select={select}
                  showProvenance={showProvenance}
                />
              ) : page === 3 ? (
                <Operations zones={zoneData.data?.data ?? []} />
              ) : (
                <Decisions catalog={data.data} zones={zoneData.data?.data ?? []} />
              )}
            </Suspense>
          )}
        </Status>
        {zoneData.error && (
          <p className="notice" role="status">
            Zone metadata is unavailable. {zoneData.error.message}
          </p>
        )}
        <footer>
          {page === 3 ? (
            <>
              Historical observations follow the scenario’s simulated arrival times. UTC is
              authoritative.
            </>
          ) : (
            <>
              Retrospective analysis under a timely completed-hour observation assumption. UTC is
              authoritative.
            </>
          )}
        </footer>
      </main>
      {provenanceID && (
        <Provenance id={provenanceID} close={() => showProvenance('')} open={showProvenance} />
      )}
    </div>
  );
}
