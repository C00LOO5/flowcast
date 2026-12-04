import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import * as api from '../api/operations';
import type { LedgerRow, RunCommand, RunCreate, RunDescriptor, ZoneRow } from '../api/contracts';
import { ApiError } from '../api/client';
import { LatestRequest } from '../state/load';
import { modelColor, modelLabel } from '../state/presentation';
import { eligibleAction, instant, label, number, polling, record } from '../state/operations';
import { format, shift } from '../state/time';
import { Empty, Field, Section } from '../components/Shared';
const TimeChart = lazy(() => import('../components/TimeChart'));

const requestID = () => crypto.randomUUID();
const initial: RunCreate = {
  creation_id: '',
  start_utc: '2026-02-09T05:00:00Z',
  end_utc: '2026-02-16T05:00:00Z',
  model_version: 'full-2025',
  horizons: [1, 3, 6, 24],
  include_uncertainty: true,
  scenario: 'none',
  seed: 6004,
};
export default function Operations({ zones }: { zones: ZoneRow[] }) {
  const [list, setList] = useState<RunDescriptor[]>([]),
    [run, setRun] = useState(''),
    [descriptor, setDescriptor] = useState<RunDescriptor>();
  const [error, setError] = useState(''),
    [busy, setBusy] = useState(false),
    [updated, setUpdated] = useState(''),
    [form, setForm] = useState(initial);
  const [speed, setSpeed] = useState(0),
    [zone, setZone] = useState('all'),
    [horizon, setHorizon] = useState('1'),
    [cohort, setCohort] = useState('all');
  const [metrics, setMetrics] = useState<LedgerRow[]>([]),
    [events, setEvents] = useState<LedgerRow[]>([]),
    [points, setPoints] = useState<LedgerRow[]>([]);
  const [next, setNext] = useState<string | null>(null),
    [note, setNote] = useState('Reviewed operational evidence');
  const latest = useRef(new LatestRequest()),
    details = useRef(new LatestRequest()),
    token = useRef(''),
    revision = useRef(-1),
    selected = useRef('');
  const commandRetry = useRef<{ key: string; id: string; revision: number } | undefined>(undefined),
    creationRetry = useRef<{ key: string; id: string } | undefined>(undefined);
  const mounted = useRef(true);
  const reloadList = async (signal?: AbortSignal) => {
    const response = await api.runs(signal);
    if (mounted.current) setList(response.data);
  };
  useEffect(() => {
    mounted.current = true;
    const task = latest.current.start();
    void Promise.all([api.context(task.signal), api.runs(task.signal)]).then(
      ([context, runs]) => {
        if (task.current()) {
          token.current = context.data.control_token;
          setList(runs.data);
        }
      },
      (e) => {
        if (task.current()) setError((e as Error).message);
      },
    );
    return () => {
      mounted.current = false;
      latest.current.cancel();
      details.current.cancel();
    };
  }, []);
  useEffect(() => {
    selected.current = run;
    revision.current = -1;
    setDescriptor(undefined);
    setMetrics([]);
    setEvents([]);
    setPoints([]);
    setNext(null);
    let timer: ReturnType<typeof setTimeout> | undefined;
    const poll = async () => {
      if (!run || document.hidden) return;
      const task = latest.current.start();
      try {
        const response = await api.status(run, task.signal);
        if (
          !task.current() ||
          selected.current !== run ||
          response.data.state_revision < revision.current
        )
          return;
        revision.current = response.data.state_revision;
        setDescriptor(response.data);
        setUpdated(response.generated_at_utc);
        setError('');
        const delay = polling(response.data.state);
        if (delay !== null) timer = setTimeout(() => void poll(), delay);
      } catch (e) {
        if (task.current()) {
          setError((e as Error).message);
        }
      }
    };
    const visible = () => {
      clearTimeout(timer);
      latest.current.cancel();
      if (!document.hidden) void poll();
    };
    document.addEventListener('visibilitychange', visible);
    void poll();
    return () => {
      clearTimeout(timer);
      latest.current.cancel();
      details.current.cancel();
      document.removeEventListener('visibilitychange', visible);
    };
  }, [run]);
  const refresh = async () => {
    if (!run) return;
    const task = latest.current.start();
    const response = await api.status(run, task.signal);
    if (
      task.current() &&
      selected.current === run &&
      response.data.state_revision >= revision.current
    ) {
      revision.current = response.data.state_revision;
      setDescriptor(response.data);
      setUpdated(response.generated_at_utc);
    }
  };
  const perform = async (action: () => Promise<unknown>) => {
    setBusy(true);
    setError('');
    try {
      await action();
      if (mounted.current) {
        await refresh();
        await reloadList();
      }
    } catch (e) {
      if (mounted.current) {
        setError((e as Error).message);
        if (e instanceof ApiError && e.status === 409) await refresh().catch(() => {});
      }
    } finally {
      if (mounted.current) setBusy(false);
    }
  };
  const control = (action: RunCommand['action']) =>
    void perform(async () => {
      if (!descriptor) return;
      const body = { action, expected_state_revision: descriptor.state_revision, speed };
      const key = JSON.stringify([run, action, speed]);
      if (commandRetry.current?.key !== key)
        commandRetry.current = { key, id: requestID(), revision: descriptor.state_revision };
      try {
        await api.command(
          run,
          {
            ...body,
            expected_state_revision: commandRetry.current.revision,
            command_id: commandRetry.current.id,
          },
          token.current,
        );
      } catch (error) {
        if (error instanceof ApiError && error.status === 409) commandRetry.current = undefined;
        throw error;
      }
      commandRetry.current = undefined;
    });
  const acknowledgeEpisode = (episode: Record<string, unknown>) =>
    void perform(async () => {
      const result = await api.acknowledge(
        run,
        number(episode.id)!,
        { command_id: requestID(), expected_alert_revision: number(episode.revision)!, note },
        token.current,
      );
      if (mounted.current && selected.current === run)
        setEvents((previous) =>
          previous.map((row) =>
            record(row.payload.episode).id === episode.id
              ? { ...row, payload: { ...row.payload, episode: result.data } }
              : row,
          ),
        );
    });
  const create = () =>
    void perform(async () => {
      const key = JSON.stringify(form);
      if (creationRetry.current?.key !== key) creationRetry.current = { key, id: requestID() };
      const result = await api.create(
        { ...form, creation_id: creationRetry.current.id },
        token.current,
      );
      creationRetry.current = undefined;
      setRun(result.data.run_id);
    });
  const loadDetails = () =>
    void perform(async () => {
      if (!descriptor) return;
      const task = details.current.start();
      const end = instant(descriptor.configuration.end),
        start = instant(descriptor.configuration.start);
      const cutoff = shift(end, 24);
      const selection = zone === 'all' ? cohort : `zone:${zone}`;
      const queries = [
        ['error', 'MAE', 'ML03'],
        ['error', 'MAE', 'B05'],
        ['feature', 'lag_origin_0', 'ML03'],
        ['feature', 'rolling_mean_24', 'ML03'],
        ['feature', 'rolling_fraction_24', 'ML03'],
        ['feature', 'geo_city_lag_0', 'ML03'],
        ['prediction', 'final', 'ML03'],
        ['coverage', 'empirical', 'U01'],
      ];
      const rows: LedgerRow[] = [];
      for (const [family, sentinel, model] of queries) {
        const response = await api.ledger(
          run,
          'metrics',
          {
            family: family!,
            sentinel: sentinel!,
            model: model!,
            horizon: model === 'U01' ? '1' : horizon,
            cohort: selection,
            window_end_start_utc: start,
            window_end_end_utc: cutoff,
            revision: 'latest',
            limit: '1000',
          },
          task.signal,
        );
        rows.push(...response.data.map((r) => ({ ...r, payload: { ...r.payload, sentinel } })));
      }
      const alert = await api.ledger(
        run,
        'alerts',
        { history: 'false', limit: '1000' },
        task.signal,
      );
      if (task.current() && selected.current === run) {
        setMetrics(rows);
        setEvents(alert.data);
      }
    });
  useEffect(() => {
    details.current.cancel();
    setMetrics([]);
    setEvents([]);
    setPoints([]);
    setNext(null);
  }, [run, zone, horizon, cohort]);
  const predictions = (more = false) =>
    void perform(async () => {
      if (!descriptor) return;
      const task = details.current.start();
      const start = shift(instant(descriptor.configuration.start), -1);
      const response = await api.ledger(
        run,
        'predictions',
        {
          origin_start_utc: start,
          origin_end_utc: shift(start, 1),
          model_ids: 'ML03,B05',
          horizons: horizon,
          ...(zone === 'all' ? { all_zones: 'true' } : { zone_id: zone }),
          include_uncertainty: horizon === '1' ? 'true' : 'false',
          limit: '1000',
          ...(more && next ? { cursor: next } : {}),
        },
        task.signal,
      );
      if (task.current() && selected.current === run) {
        setPoints((previous) => (more ? [...previous, ...response.data] : response.data));
        setNext(response.meta.next_cursor ?? null);
      }
    });
  const summary = record(descriptor?.summary),
    worker = record(summary.runtime),
    counts = record(summary.counts),
    quality = record(summary.quality);
  const metricValue = (p: Record<string, unknown>) => number(p.distance) ?? number(p.current);
  const scores = metrics.filter((r) => record(r.payload.query).family === 'error');
  const chart = {
    tooltip: { trigger: 'axis' as const },
    legend: { data: ['ML03', 'B05'].map(modelLabel) },
    xAxis: { type: 'time' as const },
    yAxis: { type: 'value' as const, name: 'MAE · pickups/hour' },
    series: ['ML03', 'B05'].map((model) => ({
      name: modelLabel(model),
      type: 'line' as const,
      itemStyle: { color: modelColor(model) },
      lineStyle: { color: modelColor(model) },
      connectNulls: false,
      data: scores
        .filter((r) => record(r.payload.query).model === model)
        .map((r) => [number(record(r.payload.query).end)! / 1000, number(r.payload.current)]),
    })),
  };
  return (
    <div className="operations-view">
      {error && (
        <div className="notice error" role="alert">
          {error}
        </div>
      )}
      <Section eyebrow="OPERATIONS / SIMULATION" title="Durable local runs" />
      <div className="controls">
        <Field label="Operational run">
          <select value={run} onChange={(e) => setRun(e.target.value)} disabled={busy}>
            <option value="">Select a retained run</option>
            {list.map((r) => (
              <option key={r.run_id} value={r.run_id}>
                {r.run_id.slice(0, 12)} · {r.state}
              </option>
            ))}
          </select>
        </Field>
        <button disabled={busy} onClick={() => void perform(() => reloadList())}>
          Refresh runs
        </button>
      </div>
      <details>
        <summary>Create a paused simulation</summary>
        <p>
          Creation initializes immutable history; it does not start forecasting. Use only an
          authorized protocol configuration.
        </p>
        <div className="controls">
          <Field label="Issuance start UTC">
            <input
              value={form.start_utc}
              onChange={(e) => setForm({ ...form, start_utc: e.target.value })}
            />
          </Field>
          <Field label="Exclusive end UTC">
            <input
              value={form.end_utc}
              onChange={(e) => setForm({ ...form, end_utc: e.target.value })}
            />
          </Field>
          <Field label="Frozen model version">
            <select
              value={form.model_version}
              onChange={(e) =>
                setForm({
                  ...form,
                  model_version: e.target.value as NonNullable<RunCreate['model_version']>,
                })
              }
            >
              <option value="full-2025">Full-2025</option>
              <option value="original-2025-jan-aug">Original Jan–Aug 2025</option>
            </select>
          </Field>
          <Field label="Scenario">
            <select
              value={form.scenario}
              onChange={(e) =>
                setForm({ ...form, scenario: e.target.value as NonNullable<RunCreate['scenario']> })
              }
            >
              {['none', 'duplicates', 'delays', 'outage', 'drops', 'invalid'].map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
          </Field>
          <Field label="Deterministic seed">
            <input
              type="number"
              value={form.seed}
              onChange={(e) => setForm({ ...form, seed: Number(e.target.value) })}
            />
          </Field>
          <button disabled={busy || !token.current} onClick={create}>
            Initialize paused run
          </button>
        </div>
        <p>
          ML03 + B05 · all 263 zones · h1, h3, h6, h24 · independent U01 h1, nominal 80%,
          uncalibrated.
        </p>
      </details>
      {!descriptor ? (
        <Empty>
          {run
            ? 'Loading run state…'
            : 'No simulation starts when this view loads. Select a retained run or initialize an authorized configuration.'}
        </Empty>
      ) : (
        <>
          <Section
            eyebrow={String(descriptor.configuration.version ?? 'Frozen model version unavailable')}
            title={`${label(descriptor.state)} · ${descriptor.run_id.slice(0, 12)}`}
          />
          <div className="metric-grid">
            <div>
              <small>Virtual clock</small>
              <strong>{descriptor.simulated_now_utc}</strong>
            </div>
            <div>
              <small>Actual status read</small>
              <strong>{updated}</strong>
            </div>
            <div>
              <small>Issuance / scored-target scope</small>
              <strong>
                {instant(descriptor.configuration.start)} → {instant(descriptor.configuration.end)}
              </strong>
            </div>
            <div>
              <small>Scenario / seed</small>
              <strong>
                {String(descriptor.configuration.scenario)} /{' '}
                {String(descriptor.configuration.seed)}
              </strong>
            </div>
          </div>
          <div className="controls">
            <Field label="Requested replay speed">
              <select value={speed} onChange={(e) => setSpeed(Number(e.target.value))}>
                {[0, 1, 60, 3600].map((v) => (
                  <option value={v} key={v}>
                    {v === 0 ? 'Unpaced' : `${v}×`}
                  </option>
                ))}
              </select>
            </Field>
            {(['start', 'pause', 'resume', 'step', 'stop'] as const).map((action) => (
              <button
                key={action}
                disabled={
                  busy || !eligibleAction(descriptor.state, action, summary.read_only === true)
                }
                onClick={() => control(action)}
              >
                {action[0]!.toUpperCase() + action.slice(1)}
              </button>
            ))}
            <button disabled={busy} onClick={() => void perform(refresh)}>
              Refresh status
            </button>
          </div>
          {descriptor.reason && <p className="notice">Run reason: {label(descriptor.reason)}</p>}
          {summary.read_only === true && (
            <p className="notice">Accepted Checkpoint B evidence is read-only.</p>
          )}
          <p>
            Warm-source history: {shift(instant(descriptor.configuration.start), -672)} →{' '}
            {instant(descriptor.configuration.start)}. Outcome drain through{' '}
            {shift(instant(descriptor.configuration.end), 168)}. Reference activation: feature{' '}
            {instant(record(summary.monitor_protocol).feature_activation)};
            prediction/error/coverage{' '}
            {instant(record(summary.monitor_protocol).prediction_activation)}.
          </p>
          <Section eyebrow="ACTUAL WALL TIME" title="Worker and resource health" />
          <div className="metric-grid">
            {[
              ['Achieved virtual seconds / wall second', worker.achieved_speed],
              ['Wall backlog seconds', worker.wall_backlog_seconds],
              ['Database bytes', summary.database_bytes],
              ['WAL bytes', summary.wal_bytes],
              ['Sampled peak RSS bytes', worker.sampled_peak_rss],
              ['Minimum available memory bytes', worker.minimum_available],
              ['Spill bytes', worker.spill],
              ['Cached bundles', worker.cache_resident],
            ].map(([name, value]) => (
              <div key={String(name)}>
                <small>{String(name)}</small>
                <strong>{format(number(value), 2)}</strong>
              </div>
            ))}
          </div>
          <p>
            Heartbeat actual time: {String(worker.actual_at_utc ?? 'Unavailable')} · phase{' '}
            {descriptor.phase}. Pause and stop apply at safe boundaries; they cannot cancel native
            computation.
          </p>
          <details>
            <summary>Recent forecast job timeline</summary>
            <div className="table-wrap">
              <table>
                <caption>Logical origins and actual computation are separate</caption>
                <thead>
                  <tr>
                    <th>Origin UTC</th>
                    <th>Horizon</th>
                    <th>Status</th>
                    <th>Actual start</th>
                    <th>Actual end</th>
                    <th>Compute seconds</th>
                  </tr>
                </thead>
                <tbody>
                  {(Array.isArray(summary.job_timeline) ? summary.job_timeline : []).map(
                    (value) => {
                      const j = record(value);
                      return (
                        <tr key={String(j.identity)}>
                          <td>{instant(j.origin)}</td>
                          <td>{String(j.horizon)}</td>
                          <td>{label(j.state)}</td>
                          <td>{String(j.actual_started ?? 'Unavailable')}</td>
                          <td>{String(j.actual_ended ?? 'Unavailable')}</td>
                          <td>{format(number(j.compute_seconds), 3)}</td>
                        </tr>
                      );
                    },
                  )}
                </tbody>
              </table>
            </div>
          </details>
          <Section eyebrow="OBSERVATION QUALITY" title="Delivery and forecast accounting" />
          <div className="metric-grid">
            {Object.entries(counts).map(([name, value]) => (
              <div key={name}>
                <small>{label(name)}</small>
                <strong>{format(number(value), 0)}</strong>
              </div>
            ))}
          </div>
          <p>
            Latest deadline cohort: {format(number(quality.received), 0)} received /{' '}
            {format(number(quality.expected), 0)} expected; overdue{' '}
            {format(number(quality.overdue), 0)}. Pending observations are unavailable, never
            recorded zero.
          </p>
          <details>
            <summary>Delivery classes and canonical availability</summary>
            <div className="table-wrap">
              <table>
                <caption>
                  Bootstrap and operational counts are separate; DST and availability are
                  overlapping diagnostics
                </caption>
                <thead>
                  <tr>
                    <th>Population / disposition</th>
                    <th>Count</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(record(summary.receipt_counts)).map(([key, value]) => (
                    <tr key={key}>
                      <td>{key.replaceAll('_', ' ')}</td>
                      <td>{format(number(value), 0)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
          <Section eyebrow="EXPLICIT DETAIL READ" title="Monitoring evidence" />
          <div className="controls">
            <Field label="Drill-down zone">
              <select value={zone} onChange={(e) => setZone(e.target.value)}>
                <option value="all">Cohort</option>
                {zones.map((z) => (
                  <option key={z.zone_id} value={z.zone_id}>
                    {z.zone_id} · {z.zone_name}
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Cohort">
              <input
                value={cohort}
                onChange={(e) => setCohort(e.target.value)}
                placeholder="all / borough:Manhattan"
              />
            </Field>
            <Field label="Horizon">
              <select value={horizon} onChange={(e) => setHorizon(e.target.value)}>
                {[1, 3, 6, 24].map((h) => (
                  <option key={h}>{h}</option>
                ))}
              </select>
            </Field>
            <button disabled={busy} onClick={loadDetails}>
              Load monitoring and alerts
            </button>
          </div>
          <p>
            Seven-day diagnostics require frozen reference activation and sufficient support.
            Distribution change does not establish model failure or a causal change. Synthetic
            scenarios are interventions, not historical source conditions.
          </p>
          {metrics.length === 0 ? (
            <Empty>
              No monitoring detail loaded. Warm-up, inactive reference and insufficient support are
              distinct from healthy monitoring.
            </Empty>
          ) : (
            <>
              {scores.some((r) => number(r.payload.current) !== null) ? (
                <Suspense fallback={<p>Loading MAE chart…</p>}>
                  <TimeChart
                    label="Rolling adjusted MAE with B05 on declared support"
                    option={chart}
                  />
                </Suspense>
              ) : (
                <Empty>
                  No finite adjusted MAE is available for this reference and support. This is not a
                  healthy monitoring result.
                </Empty>
              )}
              <div className="table-wrap">
                <table>
                  <caption>Window evidence · declared support and provisional/final status</caption>
                  <thead>
                    <tr>
                      <th>Family / model</th>
                      <th>Sentinel</th>
                      <th>Window end UTC</th>
                      <th>Value</th>
                      <th>Reference</th>
                      <th>Rows / hours</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metrics.map((r) => {
                      const p = r.payload,
                        q = record(p.query),
                        s = record(p.support);
                      return (
                        <tr key={r.sequence}>
                          <td>
                            {String(q.family)} · {modelLabel(String(q.model))}
                          </td>
                          <td>
                            {String(
                              p.distance !== undefined
                                ? `${String(p.sentinel)} · JS distance`
                                : q.family === 'coverage'
                                  ? 'Empirical coverage'
                                  : 'Adjusted MAE',
                            )}
                          </td>
                          <td>{instant(q.end)}</td>
                          <td>{format(metricValue(p), 3)}</td>
                          <td>{format(number(p.reference), 3)}</td>
                          <td>
                            {format(number(s.rows), 0)} / {format(number(s.hours), 0)}
                          </td>
                          <td>
                            {p.reason ? label(p.reason) : `Eligible · level ${String(p.level)}`} ·{' '}
                            {p.final ? 'Finalized' : 'Provisional'}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </>
          )}
          <details>
            <summary>U01 uncertainty diagnostics</summary>
            <p>
              Independent zone intervals, nominal 80%, uncalibrated. Coverage is descriptive and
              uses explicit eligible outcomes.
            </p>
            <div className="table-wrap">
              <table>
                <caption>Available intervals, scored triples and raw/final pinball loss</caption>
                <thead>
                  <tr>
                    <th>Window end UTC</th>
                    <th>Coverage</th>
                    <th>Width</th>
                    <th>Available / scheduled / scored</th>
                    <th>Pinball raw q10 / q50 / q90</th>
                    <th>Pinball final q10 / q50 / q90</th>
                    <th>Crossings / population</th>
                  </tr>
                </thead>
                <tbody>
                  {metrics
                    .filter((r) => record(r.payload.query).family === 'coverage')
                    .map((r) => {
                      const p = r.payload,
                        pin = record(p.pinball),
                        q = record(p.query);
                      return (
                        <tr key={r.sequence}>
                          <td>{instant(q.end)}</td>
                          <td>{format(number(p.empirical_coverage), 3)}</td>
                          <td>{format(number(p.mean_width), 2)}</td>
                          <td>
                            {format(number(p.interval_available), 0)} /{' '}
                            {format(number(p.scheduled), 0)} / {format(number(p.scored), 0)}
                          </td>
                          <td>
                            {[10, 50, 90]
                              .map((q) => format(number(pin['raw_q' + q]), 3))
                              .join(' / ')}
                          </td>
                          <td>
                            {[10, 50, 90]
                              .map((q) => format(number(pin['final_q' + q]), 3))
                              .join(' / ')}
                          </td>
                          <td>
                            {(Array.isArray(p.crossing_populations)
                              ? p.crossing_populations
                              : []
                            ).map((value) => {
                              const c = record(value);
                              return (
                                <p key={String(c.population)}>
                                  {label(c.population)}: {format(number(c.crossing_count), 0)} /{' '}
                                  {format(number(c.count), 0)}
                                </p>
                              );
                            })}
                          </td>
                        </tr>
                      );
                    })}
                </tbody>
              </table>
            </div>
          </details>
          <Section eyebrow="HUMAN REVIEW" title="Alert episodes" />
          <Field label="Acknowledgement note">
            <input maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} />
          </Field>
          {events.length === 0 ? (
            <Empty>
              No alert episodes in the selected retained evidence. This does not establish detector
              effectiveness.
            </Empty>
          ) : (
            <div className="table-wrap">
              <table>
                <caption>Acknowledgement does not resolve an ongoing condition</caption>
                <thead>
                  <tr>
                    <th>Family / severity</th>
                    <th>State</th>
                    <th>Simulated evidence</th>
                    <th>Review</th>
                  </tr>
                </thead>
                <tbody>
                  {events.map((r) => {
                    const e = record(r.payload.episode);
                    return (
                      <tr key={r.sequence}>
                        <td>
                          {String(e.family)} / {String(e.severity)}
                        </td>
                        <td>{label(e.state)}</td>
                        <td>{instant(e.last)}</td>
                        <td>
                          {e.acknowledgement ? (
                            'Acknowledged'
                          ) : (
                            <button disabled={busy} onClick={() => acknowledgeEpisode(e)}>
                              Acknowledge
                            </button>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
          <Section eyebrow="IMMUTABLE PUBLICATION" title="First-origin prediction ledger" />
          <button disabled={busy} onClick={() => predictions()}>
            Inspect first origin
          </button>
          {next && (
            <button disabled={busy} onClick={() => predictions(true)}>
              Next prediction page
            </button>
          )}
          {points.length > 0 && (
            <div className="table-wrap">
              <table>
                <caption>
                  Unavailable predictions retain their status; zone intervals are not summed
                  citywide
                </caption>
                <thead>
                  <tr>
                    <th>Zone / model</th>
                    <th>Origin UTC</th>
                    <th>Logical issuance UTC</th>
                    <th>Target UTC</th>
                    <th>Final value</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {points.map((r) => {
                    const p = r.payload;
                    return (
                      <tr key={r.identity}>
                        <td>
                          {String(p.zone_id)} / {String(p.model_id)}
                        </td>
                        <td>{String(p.origin_utc)}</td>
                        <td>{String(p.logical_issued_at_utc)}</td>
                        <td>{String(p.target_start_utc)}</td>
                        <td>{format(number(p.prediction), 2)}</td>
                        <td>
                          {label(
                            p.prediction_status ??
                              (p.interval_available
                                ? 'interval available'
                                : 'interval unavailable'),
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
          <details>
            <summary>Run and immutable source/model identities</summary>
            <dl>
              {Object.entries(descriptor.provenance).map(([key, value]) => (
                <div key={key}>
                  <dt>{key}</dt>
                  <dd className="hash">{String(value)}</dd>
                </div>
              ))}
            </dl>
          </details>
        </>
      )}
    </div>
  );
}
