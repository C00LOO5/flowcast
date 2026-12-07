import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import type { Catalog, ZoneRow } from '../api/client';
import { geometry } from '../api/client';
import type { DecisionData, DecisionRequest, DecisionResults } from '../api/contracts';
import {
  computeDecision,
  decisionCapabilities,
  decisionExperiments,
  decisionResults,
} from '../api/decisions';
import { Field, Section, Status } from '../components/Shared';
import { LatestRequest, useLoad } from '../state/load';
import { format, localLabel, shift, utcHour } from '../state/time';
import {
  allocationRows,
  physicalPolicies,
  policyLabels,
  primaryPolicies,
  retrospectiveMetrics,
  vectorFor,
} from '../state/decisions';
const GeoMap = lazy(() => import('../components/GeoMap'));

type Policy = DecisionRequest['policy_ids'][number];
export default function Decisions({ catalog, zones }: { catalog: Catalog; zones: ZoneRow[] }) {
  const capabilities = useLoad((signal) => decisionCapabilities(signal), 'decision-capabilities');
  const experiments = useLoad((signal) => decisionExperiments(signal), 'decision-experiments');
  const map = useLoad(() => geometry(), 'decision-geometry');
  const [version, setVersion] = useState<DecisionRequest['model_version']>('full-2025');
  const [origin, setOrigin] = useState('2026-01-02T03:00');
  const [scenario, setScenario] = useState<NonNullable<DecisionRequest['scenario_id']>>('D00');
  const [policy, setPolicy] = useState<Policy>('P06'),
    [focus, setFocus] = useState<Policy>('P06');
  const [source, setSource] = useState('ML03'),
    [compare, setCompare] = useState(true);
  const [data, setData] = useState<DecisionData>(),
    [busy, setBusy] = useState(false);
  const [error, setError] = useState(''),
    [notice, setNotice] = useState('');
  const [selectedZone, setSelectedZone] = useState(161),
    [search, setSearch] = useState('');
  const [experiment, setExperiment] = useState('development'),
    [retroOrigin, setRetroOrigin] = useState('2025-11-03T04:00');
  const [retrospective, setRetrospective] = useState<DecisionResults[]>([]);
  const [supportMode, setSupportMode] = useState<'primary' | 'point_only'>('primary');
  const latest = useRef(new LatestRequest()),
    pending = useRef(false);
  const selectionKey = JSON.stringify([
    version,
    origin,
    scenario,
    policy,
    source,
    compare,
    experiment,
    retroOrigin,
    supportMode,
  ]);
  useEffect(() => {
    latest.current.cancel();
    setData(undefined);
    setRetrospective([]);
    setError('');
    return () => latest.current.cancel();
  }, [selectionKey]);
  const cap = capabilities.data?.data,
    selected = vectorFor(data, focus);
  const rows = allocationRows(data, focus);
  const visible = zones.filter((z) =>
    `${z.zone_name} ${z.borough} ${z.zone_id}`.toLowerCase().includes(search.toLowerCase()),
  );
  const retrospectiveSelection =
    retrospective.find((r) => r.rows[0]?.logical_policy_id === focus) ??
    retrospective.find((r) => r.rows[0]?.logical_policy_id === (focus === 'P04' ? 'P06' : focus)) ??
    retrospective.find((r) => r.rows.length > 0);
  async function submit(retro: boolean) {
    if (pending.current) return;
    const task = latest.current.start();
    pending.current = true;
    setBusy(true);
    setError('');
    setNotice('');
    try {
      if (retro) {
        const start = utcHour(retroOrigin),
          results: DecisionResults[] = [];
        const descriptor = experiments.data?.data.find((row) => row.id === experiment);
        for (const id of descriptor?.physical_policy_ids ?? physicalPolicies) {
          if (supportMode === 'point_only' && (id === 'P07' || id === 'P08')) continue;
          const response = await decisionResults(
            experiment,
            {
              start_utc: start,
              end_utc: shift(start, 1),
              policy_id: id,
              limit: '263',
              support_mode: supportMode,
              scenario_id: descriptor?.scenario_id ?? 'D00',
            },
            task.signal,
          );
          results.push(response.data);
        }
        if (task.current()) {
          setRetrospective(results);
          setNotice('Completed retrospective evaluation loaded. No decisions were recomputed.');
        }
      } else {
        if (!cap) throw new Error('Decision capabilities are unavailable.');
        const response = await computeDecision(
          {
            origin_utc: utcHour(origin),
            model_version: version,
            scenario_id: scenario,
            policy_ids: compare && policy !== 'S01' ? [...primaryPolicies] : [policy],
            horizon_hours: 1,
            catalog_sha256: catalog.catalog_sha256,
          },
          cap.control_token,
          task.signal,
        );
        if (task.current()) {
          setData(response.data);
          setFocus(policy);
          setNotice(
            'Bounded computation complete. Planning evidence only; outcomes were not queried.',
          );
        }
      }
    } catch (reason) {
      if (task.current())
        setError(reason instanceof Error ? reason.message : 'Decision operation failed.');
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }
  const sourceDefaults: Record<string, Policy> = {
    B01: 'P01',
    B05: 'P05',
    ML03: 'P06',
    'U01-q10': 'S01',
    'U01-q50': 'P07',
    'U01-q90': 'P08',
  };
  return (
    <div className="decision-workspace">
      <div className="notice simulation-banner" role="note">
        <strong>SYNTHETIC CAPACITY ALLOCATION</strong>
        <p>
          One capacity unit serves at most one recorded-pickup proxy in its assigned hour. Units are
          not taxis, drivers or measured fleet supply. Capacity renews hourly; no routes, vehicle
          movement or causal transportation benefit is simulated.
        </p>
      </div>
      <Status state={capabilities}>
        <section className="panel decision-controls">
          <Section
            eyebrow="EXPLICIT SINGLE-EPOCH COMPUTATION"
            title="Plan capacity from retained h1 forecasts"
          />
          <form
            onSubmit={(event) => {
              event.preventDefault();
              void submit(false);
            }}
          >
            <div className="controls">
              <Field label="Forecast model version">
                <select
                  value={version}
                  onChange={(event) => {
                    const next = event.target.value as typeof version;
                    setVersion(next);
                    setOrigin(next === 'full-2025' ? '2026-01-02T03:00' : '2025-11-03T04:00');
                  }}
                >
                  <option value="full-2025">Full 2025 · Q1 2026</option>
                  <option value="original-2025-jan-aug">Original · Nov–Dec 2025</option>
                </select>
              </Field>
              <Field label="Decision origin hour · UTC">
                <input
                  type="datetime-local"
                  step="3600"
                  required
                  value={origin}
                  onChange={(event) => setOrigin(event.target.value)}
                />
              </Field>
              <Field label="Forecast source">
                <select
                  value={source}
                  onChange={(event) => {
                    const next = event.target.value;
                    setSource(next);
                    setPolicy(sourceDefaults[next]!);
                  }}
                >
                  {Object.keys(sourceDefaults).map((id) => (
                    <option key={id}>{id}</option>
                  ))}
                </select>
              </Field>
              <Field label="Allocation policy">
                <select
                  value={policy}
                  onChange={(event) => setPolicy(event.target.value as Policy)}
                >
                  {Object.entries(cap?.policies ?? {})
                    .filter(([, value]) => value === source)
                    .map(([id]) => (
                      <option key={id} value={id}>
                        {id} · {policyLabels[id]}
                      </option>
                    ))}
                </select>
              </Field>
              <Field label="Synthetic scenario">
                <select
                  value={scenario}
                  onChange={(event) => setScenario(event.target.value as typeof scenario)}
                >
                  {Object.entries(cap?.scenarios ?? {}).map(([id, values]) => (
                    <option key={id} value={id}>
                      {id} · ρ {values[0]} / β {values[1]} / λ {values[2]}
                    </option>
                  ))}
                </select>
              </Field>
            </div>
            <label className="check">
              <input
                type="checkbox"
                checked={compare}
                disabled={policy === 'S01'}
                onChange={(event) => setCompare(event.target.checked)}
              />{' '}
              Compare eight logical primary policies · seven physical allocations
            </label>
            <div className="decision-actions">
              <button className="primary" disabled={busy || !cap}>
                Compute allocation
              </button>
              {busy && (
                <button
                  type="button"
                  onClick={() => {
                    latest.current.cancel();
                    setNotice(
                      'Response cancelled. Native bounded work may still be finishing; ownership remains held until completion.',
                    );
                  }}
                >
                  Cancel response
                </button>
              )}
              <span role="status">
                {busy
                  ? 'Computing or reading bounded local data…'
                  : notice || 'No computation starts when this view opens.'}
              </span>
            </div>
          </form>
        </section>
      </Status>
      {error && (
        <div className="notice error" role="alert">
          <strong>Decision unavailable or invalid</strong>
          <p>{error} No automatic retry is performed.</p>
        </div>
      )}
      {data && (
        <>
          <section className="panel">
            <Section
              eyebrow="FORECAST-BASED PLANNING · NOT REALIZED OUTCOME"
              title="Immutable single-epoch result"
            />
            <p>
              Origin {data.origin_utc} · issuance {data.logical_issued_at_utc}
              <br />
              Target {data.target_start_utc} to {data.target_end_utc} ·{' '}
              {localLabel(data.target_start_utc)}
              <br />
              Actually computed {data.computed_at_utc}
            </p>
            <p>
              Capacity {format(data.capacity, 0)} units · adjustment budget{' '}
              {format(data.adjustment_budget, 0)} · penalty {data.penalty.numerator}/
              {data.penalty.denominator}. Reference uses saved training statistics.
            </p>
            <p>
              P04 aliases P06. Static P01 has no forecast-based service input; its planning value is
              not a forecast-source comparison. Planning F values across different forecasts are not
              realized-policy rankings.
            </p>
            {Object.keys(data.failures).length > 0 && (
              <div className="notice" role="status">
                Unavailable policies:{' '}
                {Object.entries(data.failures)
                  .map(([id, reason]) => `${id}: ${reason}`)
                  .join('; ')}
                . No fallback or zero substitution.
              </div>
            )}
            <div className="table-scroll">
              <table>
                <caption>
                  Logical policy comparison · approximate display, exact evidence retained
                </caption>
                <thead>
                  <tr>
                    <th>Policy / source</th>
                    <th>Planning F ≈</th>
                    <th>Adjustment</th>
                    <th>Cost ≈</th>
                    <th>Feasibility / method</th>
                    <th>Runtime ms</th>
                  </tr>
                </thead>
                <tbody>
                  {data.decisions.map((row) => (
                    <tr key={row.decision_id}>
                      <th>
                        <button onClick={() => setFocus(row.logical_policy_ids[0]!)}>
                          {row.logical_policy_ids.join(' / ')} · {row.forecast_source}
                        </button>
                      </th>
                      <td>{format(row.planning_objective.approximate, 3)}</td>
                      <td>{format(row.adjustment, 0)}</td>
                      <td>{format(row.adjustment_cost.approximate, 3)}</td>
                      <td>Feasible · {row.method}</td>
                      <td>{format(row.runtime_seconds * 1000, 3)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {selected && (
              <p className="decision-exact">
                Selected {focus}: exact F = {selected.planning_objective.numerator} /{' '}
                {selected.planning_objective.denominator}; exact cost ={' '}
                {selected.adjustment_cost.numerator} / {selected.adjustment_cost.denominator}.{' '}
                {selected.status}; canonical specialized algorithm, no numerical reference solver
                called.
              </p>
            )}
          </section>
          <div className="panel">
            <Section
              eyebrow="GEOGRAPHY · DISPLAY ONLY"
              title="Allocation changes from the reference"
            />
            <p>
              Gold: fewer capacity units · green: more · grey: unchanged. Shapes do not imply road
              access, dispatch or demographic fairness.
            </p>
            <Field label="Selected zone">
              <select
                value={selectedZone}
                onChange={(event) => setSelectedZone(Number(event.target.value))}
              >
                {zones.map((zone) => (
                  <option key={zone.zone_id} value={zone.zone_id}>
                    {zone.zone_id} · {zone.zone_name}
                  </option>
                ))}
              </select>
            </Field>
            <Status state={map}>
              {map.data && (
                <Suspense fallback={<p role="status">Loading offline map…</p>}>
                  <GeoMap
                    geometry={map.data}
                    values={rows.map((row) => ({
                      zone: row.zone,
                      value: row.difference,
                      reason: null,
                    }))}
                    visible={zones.map((z) => z.zone_id)}
                    selected={selectedZone}
                    onSelect={setSelectedZone}
                    unitLabel="capacity-unit change"
                    signed
                  />
                </Suspense>
              )}
            </Status>
            <Field label="Filter allocation zones">
              <input
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
            </Field>
            <div className="table-scroll decision-zone-table">
              <table>
                <caption>All mapped zones, including Newark · {focus}</caption>
                <thead>
                  <tr>
                    <th>Zone</th>
                    <th>Reference units</th>
                    <th>Recommended units</th>
                    <th>Difference</th>
                  </tr>
                </thead>
                <tbody>
                  {rows
                    .filter((row) => visible.some((zone) => zone.zone_id === row.zone))
                    .map((row) => (
                      <tr key={row.zone} aria-selected={row.zone === selectedZone}>
                        <th>
                          <button onClick={() => setSelectedZone(row.zone)}>
                            {row.zone} · {zones.find((z) => z.zone_id === row.zone)?.zone_name}
                          </button>
                        </th>
                        <td>{row.reference}</td>
                        <td>{row.recommended}</td>
                        <td>
                          {row.difference > 0 ? '+' : ''}
                          {row.difference}
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </div>
          <details className="panel">
            <summary>Decision provenance and marginal-quantile limitations</summary>
            <p>
              Provenance {data.provenance.id}
              <br />
              Reference {data.provenance.reference_id}
              <br />
              Catalog {data.provenance.catalog_sha256}
              <br />
              Source mode: {data.provenance.source_mode}
              <br />
              Code revision: {data.provenance.source_commit ?? 'Unavailable'}
              {' · '}
              {data.provenance.source_dirty ? 'modified source checkout' : 'clean source checkout'}
            </p>
            {Object.entries(data.provenance.artifact_sha256).map(([id, hash]) => (
              <p className="decision-exact" key={id}>
                {id}: {hash}
              </p>
            ))}
            {data.provenance.limitations.map((text) => (
              <p key={text}>{text}</p>
            ))}
            <details>
              <summary>Model, source, package and dependency-lock identities</summary>
              {Object.entries({
                ...data.provenance.model_sha256,
                ...data.provenance.source_sha256,
                ...data.provenance.dependency_lock_sha256,
                ...data.provenance.package_versions,
              }).map(([id, value]) => (
                <p className="decision-exact" key={id}>
                  {id}: {value}
                </p>
              ))}
            </details>
            <p>
              U01 q10/q50/q90 are rearranged marginal planning inputs. q90 is not simultaneous
              calibrated protection. Exact optimization does not imply the best realized policy.
            </p>
            {selected && selected.quantile_metadata.length > 0 && (
              <p>
                Complete triple/crossing metadata retained for {selected.quantile_metadata.length}{' '}
                zones; selected-zone metadata:{' '}
                {JSON.stringify(selected.quantile_metadata[selectedZone - 1])}
              </p>
            )}
          </details>
        </>
      )}
      <section className="panel">
        <Section
          eyebrow="SEPARATE OUTCOME CONTRACT · COMPLETED PUBLICATIONS ONLY"
          title="Retrospective service-proxy comparison"
        />
        <Field label="Retrospective comparison support">
          <select
            value={supportMode}
            onChange={(event) => setSupportMode(event.target.value as typeof supportMode)}
          >
            <option value="primary">Primary · eight logical policies / seven physical</option>
            <option
              value="point_only"
              disabled={
                !experiments.data?.data
                  .find((row) => row.id === experiment)
                  ?.physical_policy_ids.includes('P02')
              }
            >
              Point only · six logical policies / five physical
            </option>
          </select>
        </Field>
        <p>
          Loading these results never recomputes an allocation. Historical recorded pickups are
          exposed evidence, not fresh independent forecasting evaluation. Missing outcomes remain
          unavailable; no latent demand or real additional trips are measured.
        </p>
        <Status state={experiments}>
          <div className="controls">
            <Field label="Completed decision experiment">
              <select
                value={experiment}
                onChange={(event) => {
                  const id = event.target.value;
                  setExperiment(id);
                  const descriptor = experiments.data?.data.find((row) => row.id === id);
                  if (descriptor?.target_start_utc)
                    setRetroOrigin(shift(descriptor.target_start_utc, -1).slice(0, 16));
                  setSupportMode(
                    descriptor?.physical_policy_ids.includes('P07')
                      ? 'primary'
                      : descriptor?.physical_policy_ids.includes('P02')
                        ? 'point_only'
                        : 'primary',
                  );
                }}
              >
                {experiments.data?.data.map((row) => (
                  <option key={row.id} value={row.id}>
                    {row.id} · completed · {row.physical_decisions} decisions
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Retrospective origin hour · UTC">
              <input
                type="datetime-local"
                step="3600"
                value={retroOrigin}
                onChange={(event) => setRetroOrigin(event.target.value)}
              />
            </Field>
            <button
              disabled={busy || !experiments.data?.data.length}
              onClick={() => void submit(true)}
            >
              Load retrospective comparison
            </button>
          </div>
        </Status>
        {retrospective.length > 0 && (
          <>
            <div className="table-scroll">
              <table>
                <caption>One epoch · complete 263-zone support; P04 shares P06</caption>
                <thead>
                  <tr>
                    <th>Policy</th>
                    <th>Coverage ≈</th>
                    <th>Realized J ≈</th>
                    <th>Served proxy</th>
                    <th>Actual denominator</th>
                    <th>Unserved / unused proxies</th>
                    <th>Capacity utilization ≈</th>
                    <th>Adjustment / cost ≈</th>
                    <th>Support</th>
                  </tr>
                </thead>
                <tbody>
                  {retrospective.map((result, index) => {
                    const row = result.rows[0],
                      metric = retrospectiveMetrics(row);
                    return (
                      <tr key={row?.logical_policy_id ?? `empty-${index}`}>
                        <th>
                          <button
                            onClick={() =>
                              row &&
                              row.logical_policy_id !== 'H01' &&
                              setFocus(row.logical_policy_id)
                            }
                          >
                            {row ? policyLabels[row.logical_policy_id] : 'No result'}
                          </button>
                        </th>
                        <td>
                          {metric.coverage === null
                            ? 'Undefined / unavailable'
                            : `${format(metric.coverage * 100, 2)}%`}
                        </td>
                        <td>{format(metric.utility, 2)}</td>
                        <td>{format(metric.served, 0)}</td>
                        <td>{format(metric.actual, 0)}</td>
                        <td>
                          {format(metric.unserved, 0)} / {format(metric.unused, 0)}
                        </td>
                        <td>
                          {metric.utilization === null
                            ? 'Undefined / unavailable'
                            : `${format(metric.utilization * 100, 2)}%`}
                        </td>
                        <td>
                          {format(metric.adjustment, 0)} / {format(metric.cost, 2)}
                        </td>
                        <td>{metric.reason}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <p>
              Complete-epoch support ID:{' '}
              <span className="decision-exact">
                {retrospectiveMetrics(retrospectiveSelection?.rows[0]).support ??
                  'Unavailable / empty support; no ranking'}
              </span>
              . Hindsight is a separate noncausal benchmark; loading results never computes it.
            </p>
            <details>
              <summary>
                Retained zone allocations · selected policy{' '}
                {retrospectiveSelection?.rows[0]?.logical_policy_id ?? focus}
              </summary>
              <div className="table-scroll decision-zone-table">
                <table>
                  <thead>
                    <tr>
                      <th>Zone</th>
                      <th>Allocated units</th>
                      <th>Planning F ≈</th>
                    </tr>
                  </thead>
                  <tbody>
                    {retrospectiveSelection?.rows.map((row) => (
                      <tr key={row.zone_id}>
                        <th>
                          {row.zone_id} · {zones.find((z) => z.zone_id === row.zone_id)?.zone_name}
                        </th>
                        <td>{row.allocation}</td>
                        <td>{format(row.planning_objective.approximate, 3)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
          </>
        )}
      </section>
    </div>
  );
}
