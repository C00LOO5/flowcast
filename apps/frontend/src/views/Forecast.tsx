import { lazy, Suspense, useState } from 'react';
import { forecast, geometry, observations, ready, replay } from '../api/client';
import type {
  Catalog,
  Envelope,
  Evidence,
  ForecastData,
  ForecastRequest,
  ObservationRow,
  Version,
  ZoneRow,
} from '../api/client';
import { useLoad } from '../state/load';
import {
  compareModels,
  explain,
  forecastLegend,
  modelColor,
  modelLabel,
  orderedModels,
} from '../state/presentation';
import type { Selection } from '../state/explore';
import { actualStatus, predictionOption, requestIssue, targetWindow } from '../state/forecast';
import type { PointModel } from '../state/forecast';
import { format, inputHour, localLabel, shift, utcHour, utcLabel } from '../state/time';
import { Empty, Field, Section, Status } from '../components/Shared';
import { Legend } from '../components/Legend';
const GeoMap = lazy(() => import('../components/GeoMap'));
const TimeChart = lazy(() => import('../components/TimeChart'));
type Submission = {
  key: string;
  mode: string;
  evidence: Evidence;
  body: ForecastRequest;
  nonce: number;
};

export default function Forecast({
  catalog: c,
  zones,
  selection,
  select,
  showProvenance,
}: {
  catalog: Catalog;
  zones: ZoneRow[];
  selection: Selection;
  select: (next: Selection) => void;
  showProvenance: (id: string) => void;
}) {
  const [mode, setMode] = useState('retained'),
    [evidence, setEvidence] = useState<Evidence>(
      selection.version === 'original-2025-jan-aug' ? 'A-2025' : 'B-2026',
    );
  const version = selection.version ?? c.defaults.model_version;
  const setVersion = (version: Version) => select({ ...selection, version });
  const [origin, setOrigin] = useState(inputHour(selection.hour));
  const horizon = selection.horizon ?? 1;
  const setHorizon = (horizon: number) => select({ ...selection, horizon });
  const [allHorizons, setAllHorizons] = useState(false),
    [allZones, setAllZones] = useState(true);
  const [models, setModels] = useState<PointModel[]>(['ML03', 'B05']),
    [uncertainty, setUncertainty] = useState(false),
    [mapModel, setMapModel] = useState<PointModel>('ML03');
  const [submission, setSubmission] = useState<Submission>(),
    [actualSubmission, submitActual] = useState('');
  const modelVersion = mode === 'computed' ? version : c.evidence[evidence].model_version;
  const horizons = allHorizons ? [1, 3, 6, 24] : [horizon];
  let originUTC = '';
  try {
    originUTC = utcHour(origin);
  } catch {}
  const body: ForecastRequest = {
    origin_utc: originUTC,
    model_version: modelVersion,
    model_ids: orderedModels(models) as PointModel[],
    horizons,
    zones: allZones ? { all: true } : { zone_id: selection.zone },
    include_uncertainty: uncertainty && horizons.includes(1),
  };
  const key = JSON.stringify({ mode, evidence: mode === 'computed' ? null : evidence, body });
  const scope = c.evidence[evidence].origin_ranges[String(Math.min(...horizons))]!;
  const minimum =
    mode === 'computed'
      ? c.model_versions.find((v) => v.id === version)!.earliest_origin_utc
      : scope.start_utc;
  const maximum = shift(mode === 'computed' ? c.observation_bounds.end_utc : scope.end_utc, -1);
  const issue =
    requestIssue(c, body, mode === 'computed') ??
    (mode === 'retained' && (originUTC < minimum || originUTC > maximum)
      ? 'Origin is outside this retained horizon schedule.'
      : undefined) ??
    (mode === 'retained' && !ready(c, `replay:${evidence}`)
      ? 'Retained evidence capability is unavailable.'
      : undefined);
  const result = useLoad<Envelope<ForecastData>>(
    (signal) => {
      if (!submission) throw new Error('No submitted request');
      const b = submission.body;
      return submission.mode === 'computed'
        ? forecast(b, signal)
        : replay(
            {
              evidence_id: submission.evidence,
              origin_start_utc: b.origin_utc,
              origin_end_utc: shift(b.origin_utc, 1),
              model_ids: b.model_ids.join(','),
              horizons: b.horizons.join(','),
              ...(b.zones.all ? { all_zones: true } : { zone_id: b.zones.zone_id! }),
              include_uncertainty: b.include_uncertainty ?? false,
            },
            signal,
          );
    },
    submission ? `${submission.key}/${submission.nonce}` : '',
    !!submission,
  );
  const stale = !!submission && submission.key !== key;
  const valid = !!result.data && !stale;
  const geo = useLoad(() => geometry(), 'geometry', valid && ready(c, 'geometry'));
  const history = useLoad<
    Envelope<ForecastData> | Envelope<(ObservationRow | import('../api/client').AggregateRow)[]>
  >(
    (signal) => {
      if (!submission) throw new Error('No result');
      const o = submission.body.origin_utc;
      if (submission.mode === 'retained') {
        const start =
          shift(o, -23) < c.evidence[submission.evidence].origin_ranges[String(horizon)]!.start_utc
            ? c.evidence[submission.evidence].origin_ranges[String(horizon)]!.start_utc
            : shift(o, -23);
        return replay(
          {
            evidence_id: submission.evidence,
            origin_start_utc: start,
            origin_end_utc: shift(o, 1),
            model_ids: submission.body.model_ids.join(','),
            horizons: String(horizon),
            zone_id: selection.zone,
            include_uncertainty: !!submission.body.include_uncertainty && horizon === 1,
          },
          signal,
        );
      }
      const start =
        shift(o, -47) < c.observation_bounds.start_utc
          ? c.observation_bounds.start_utc
          : shift(o, -47);
      return observations(
        { start_utc: start, end_utc: shift(o, 1), zone_id: selection.zone },
        signal,
      );
    },
    `${submission?.nonce}/${selection.zone}/${horizon}`,
    valid,
  );
  const plotted =
    history.data && 'points' in history.data.data ? history.data.data : result.data?.data;
  const context =
    history.data && Array.isArray(history.data.data) ? (history.data.data as ObservationRow[]) : [];
  const actualKey = `${submission?.nonce}/${selection.zone}/${horizon}`;
  const targets = plotted ? targetWindow(plotted, c) : { start_utc: '', end_utc: '' };
  const actuals = useLoad(
    async (signal) =>
      targets.start_utc < targets.end_utc
        ? observations({ ...targets, zone_id: selection.zone }, signal)
        : { data: [] as ObservationRow[] },
    actualKey,
    valid && actualSubmission === actualKey && !history.loading,
  );
  const actualQueried = actualSubmission === actualKey && !!actuals.data;
  const actualRows = (actuals.data?.data ?? []) as ObservationRow[];
  const displayedModel = models.includes(mapModel) ? mapModel : models[0]!;
  const selectedPoints =
    result.data?.data.points
      .filter((p) => p.zone_id === selection.zone && p.horizon_hours === horizon)
      .sort((a, b) => compareModels(a.model_id, b.model_id)) ?? [];
  const zone = zones.find((z) => z.zone_id === selection.zone);
  const submit = () => {
    if (!issue) {
      setSubmission({ key, mode, evidence, body, nonce: Date.now() });
      select({ ...selection, hour: originUTC, version: modelVersion });
    }
  };
  const changeEvidence = (id: Evidence) => {
    setEvidence(id);
    select({ ...selection, version: c.evidence[id].model_version });
    setOrigin(inputHour(c.evidence[id].origin_ranges[String(horizon)]!.start_utc));
  };
  return (
    <>
      <div className="mode-switch" aria-label="Forecast source">
        {['retained', 'computed'].map((m) => (
          <button key={m} aria-pressed={mode === m} onClick={() => setMode(m)}>
            {m === 'retained' ? 'Retained replay' : 'Computed inference'}
          </button>
        ))}
      </div>
      <p className="mode-explanation">
        {mode === 'retained'
          ? 'Read accepted stored predictions. No prediction is regenerated.'
          : 'Compute new predictions with frozen estimators from origin-bounded historical context.'}{' '}
        Neither mode represents forecasts actually issued at the historical timestamp.
      </p>
      <form
        className="panel forecast-form"
        onSubmit={(e) => {
          e.preventDefault();
          submit();
        }}
      >
        <div className="controls">
          {mode === 'retained' ? (
            <Field label="Retained evidence">
              <select value={evidence} onChange={(e) => changeEvidence(e.target.value as Evidence)}>
                <option value="B-2026">B · Q1 2026 generalization</option>
                <option value="A-2025">A · exposed Nov–Dec 2025</option>
                <option value="validation-2025">Validation · research diagnostics</option>
              </select>
            </Field>
          ) : (
            <Field label="Frozen model version">
              <select
                value={version}
                onChange={(e) => {
                  const v = e.target.value as Version;
                  setVersion(v);
                  const min = c.model_versions.find((x) => x.id === v)!.earliest_origin_utc;
                  if (originUTC < min) setOrigin(inputHour(min));
                }}
              >
                {c.model_versions.map((v) => (
                  <option key={v.id} value={v.id}>
                    {v.id === 'full-2025' ? 'Full 2025 refit' : 'Original Jan–Aug 2025'}
                  </option>
                ))}
              </select>
            </Field>
          )}
          <Field label="Origin hour · UTC">
            <input
              type="datetime-local"
              step="3600"
              required
              min={inputHour(minimum)}
              max={inputHour(maximum)}
              value={origin}
              onChange={(e) => setOrigin(e.target.value)}
            />
          </Field>
          <Field label="Displayed horizon">
            <select value={horizon} onChange={(e) => setHorizon(Number(e.target.value))}>
              {[1, 3, 6, 24].map((h) => (
                <option key={h} value={h}>
                  h{h} · elapsed UTC hours
                </option>
              ))}
            </select>
          </Field>
          <Field label="Requested zones">
            <select
              value={allZones ? 'all' : 'single'}
              onChange={(e) => setAllZones(e.target.value === 'all')}
            >
              <option value="all">All 263 mapped zones</option>
              <option value="single">Selected zone only</option>
            </select>
          </Field>
          <button className="primary" disabled={!!issue || result.loading}>
            {result.loading
              ? 'Working…'
              : mode === 'computed'
                ? 'Compute forecast'
                : 'Load retained replay'}
          </button>
        </div>
        <div className="choice-row">
          <label>
            <input
              type="checkbox"
              checked={allHorizons}
              onChange={(e) => setAllHorizons(e.target.checked)}
            />{' '}
            Request all four direct horizons
          </label>
          <label>
            <input
              type="checkbox"
              checked={uncertainty && horizons.includes(1)}
              disabled={!horizons.includes(1)}
              onChange={(e) => setUncertainty(e.target.checked)}
            />{' '}
            Independent U01 h1 interval
          </label>
          <span>U01: h1 only; nominal 80%, uncalibrated.</span>
        </div>
        <details>
          <summary>Advanced model comparison · choose up to three point models</summary>
          <div className="model-options">
            {orderedModels(Object.keys(c.model_versions.find((v) => v.id === modelVersion)!.models))
              .filter((m) => m !== 'U01')
              .map((m) => (
                <label key={m}>
                  <input
                    type="checkbox"
                    checked={models.includes(m as PointModel)}
                    disabled={!models.includes(m as PointModel) && models.length >= 3}
                    onChange={(e) =>
                      setModels((previous) =>
                        e.target.checked
                          ? [...previous, m as PointModel]
                          : previous.filter((x) => x !== m),
                      )
                    }
                  />
                  {modelLabel(m)}
                  {m === 'ML03'
                    ? ' · Poisson default'
                    : m === 'B05'
                      ? ' · preselected comparator'
                      : ''}
                </label>
              ))}
          </div>
        </details>
        <p className="local-time">
          {modelVersion} · earliest eligible {mode === 'computed' ? 'serving' : 'retained'} origin{' '}
          {minimum}
        </p>
        {issue && (
          <p className="form-issue" role="status">
            {issue}
          </p>
        )}
      </form>
      {c.evidence[evidence].diagnostic && mode === 'retained' && (
        <div className="notice research">
          Research diagnostics: selection evidence predates selected-model deployment eligibility.
        </div>
      )}
      {stale && (
        <div className="notice" role="status">
          Controls changed. Previous results are stale; submit this selection to display matching
          predictions.
        </div>
      )}
      <Status state={result}>
        {!submission && (
          <Empty>
            Select an origin and explicitly{' '}
            {mode === 'computed' ? 'compute a forecast' : 'load retained predictions'}.
          </Empty>
        )}
        {valid && result.data && submission && (
          <>
            {Array.isArray(result.data.meta.schedule_gaps) &&
              result.data.meta.schedule_gaps.length > 0 && (
                <div className="notice" role="status">
                  <strong>Some retained horizons are unavailable</strong>
                  {(
                    result.data.meta.schedule_gaps as Array<{
                      model_id: string;
                      horizon_hours: number;
                      reason: string;
                    }>
                  ).map((gap, i) => (
                    <p key={i}>
                      {modelLabel(gap.model_id)} · h{gap.horizon_hours}:{' '}
                      {gap.reason === 'boundary_excluded'
                        ? 'Excluded by the retained evaluation boundary; no prediction recorded.'
                        : explain(gap.reason)}
                    </p>
                  ))}
                </div>
              )}
            <div className="temporal-strip">
              <div>
                <span>ORIGIN HOUR</span>
                <strong>{utcLabel(submission.body.origin_utc)}</strong>
              </div>
              <div>
                <span>LOGICAL ISSUANCE</span>
                <strong>{utcLabel(shift(submission.body.origin_utc, 1))}</strong>
              </div>
              <div>
                <span>TARGET H{horizon}</span>
                <strong>{utcLabel(shift(submission.body.origin_utc, horizon))}</strong>
              </div>
              <div>
                <span>
                  {result.data.mode === 'computed_inference' ? 'COMPUTED NOW' : 'RETAINED ARTIFACT'}
                </span>
                <strong>
                  {result.data.mode === 'computed_inference'
                    ? String(
                        result.data.meta.computation_completed_at_utc ??
                          result.data.generated_at_utc,
                      )
                    : evidence}
                </strong>
              </div>
            </div>
            <p className="local-time">
              Target New York label: {localLabel(shift(submission.body.origin_utc, horizon))}.
              Target interval is one hour.
            </p>
            {result.data.meta.warnings.map((w, i) => (
              <div className="notice research" key={i}>
                {w.message ?? w.code}
              </div>
            ))}
            <div className="atlas-grid forecast-grid">
              <section className="panel map-panel">
                <Section
                  eyebrow={result.data.mode.replaceAll('_', ' ').toUpperCase()}
                  title={`${modelLabel(displayedModel)} · h${horizon} · geographical forecast`}
                >
                  <Field label="Map point model">
                    <select
                      value={displayedModel}
                      onChange={(e) => setMapModel(e.target.value as PointModel)}
                    >
                      {orderedModels(models).map((m) => (
                        <option key={m} value={m}>
                          {modelLabel(m)}
                        </option>
                      ))}
                    </select>
                  </Field>
                </Section>
                <p className="local-time">
                  Accepted final predictions · {allZones ? '263 zones' : 'selected-zone response'} ·
                  same fixed scale as Explore
                </p>
                {ready(c, 'geometry') ? (
                  <Status state={geo}>
                    {geo.data && (
                      <Suspense fallback={<Empty>Loading local map…</Empty>}>
                        <GeoMap
                          geometry={geo.data}
                          values={result.data.data.points
                            .filter(
                              (p) => p.model_id === displayedModel && p.horizon_hours === horizon,
                            )
                            .map((p) => ({
                              zone: p.zone_id,
                              value: p.prediction_available ? p.prediction : null,
                              reason: p.failure_code ?? p.native_unavailable_reason,
                            }))}
                          visible={allZones ? zones.map((z) => z.zone_id) : [selection.zone]}
                          selected={selection.zone}
                          onSelect={(id) => select({ ...selection, zone: id })}
                        />
                      </Suspense>
                    )}
                  </Status>
                ) : (
                  <Empty>Geometry unavailable. Forecast values remain in the table.</Empty>
                )}
                <Legend />
              </section>
              <aside className="panel">
                <Section eyebrow={`ZONE ${selection.zone}`} title={zone?.zone_name ?? 'Zone'} />
                <Field label="Inspect zone">
                  <select
                    value={selection.zone}
                    onChange={(e) => select({ ...selection, zone: Number(e.target.value) })}
                  >
                    {zones.map((z) => (
                      <option key={z.zone_id} value={z.zone_id}>
                        {z.zone_id} · {z.zone_name}
                      </option>
                    ))}
                  </select>
                </Field>
                <div className="point-comparison">
                  {selectedPoints.map((p) => (
                    <div key={p.model_id}>
                      <span>
                        {modelLabel(p.model_id)} · {explain(p.prediction_status)}
                      </span>
                      <strong style={{ color: modelColor(p.model_id) }}>
                        {format(p.prediction, 2)}
                      </strong>
                      <small>
                        {p.clipped ? 'Nonnegative clipping applied. ' : ''}
                        {p.fallback_used ? `Fallback: ${modelLabel(p.fallback_id ?? '')}. ` : ''}
                        {(p.failure_code ?? p.native_unavailable_reason) &&
                          explain(p.failure_code ?? p.native_unavailable_reason)}
                      </small>
                      <button
                        className="table-link"
                        onClick={() => showProvenance(p.provenance_id)}
                      >
                        Model identity ↗
                      </button>
                    </div>
                  ))}
                </div>
                <p className="qualification">
                  Recorded fulfilled pickups, not latent demand. No ML fallback. Model parameters
                  remain frozen.
                </p>
              </aside>
            </div>
            <section className="panel series-panel">
              <Section
                eyebrow="TARGET-ALIGNED COMPARISON"
                title={
                  mode === 'retained'
                    ? 'Rolling-origin retained predictions'
                    : 'One origin · direct-horizon points'
                }
              >
                <button
                  className="secondary"
                  onClick={() => submitActual(actualKey)}
                  disabled={actuals.loading || history.loading}
                >
                  {actuals.loading ? 'Loading actuals…' : 'Load actual comparison'}
                </button>
              </Section>
              <p className="local-time">
                {mode === 'retained'
                  ? 'Up to 24 preceding retained origins at the displayed horizon.'
                  : 'Past observations provide context. Sparse direct points do not imply intervening forecasts.'}{' '}
                Actuals:{' '}
                {actuals.error
                  ? 'query failed; availability unknown'
                  : actualQueried
                    ? targets.start_utc < targets.end_utc
                      ? 'queried separately'
                      : 'outside observation coverage'
                    : actuals.loading
                      ? 'loading separately'
                      : 'not queried'}
                .
              </p>
              <p className="qualification issuance-explanation">
                Dashed marker: selected origin’s logical issuance (origin + 1 hour, UTC). Mint shows
                completed observations before that boundary; dashed pale actuals are retrieved
                retrospectively and were unavailable to this inference.
                {mode === 'retained' &&
                  ' Each rolling prediction has its own earlier issuance; the marker and observation split refer only to the selected origin. Retrospective scoring observations do not imply inputs to earlier forecasts.'}
              </p>
              {plotted && (
                <ul className="chart-legend" aria-label="Forecast comparison legend">
                  {forecastLegend(
                    plotted.points.map((p) => p.model_id),
                    plotted.uncertainty.length > 0,
                  ).map((key) => (
                    <li key={key.label}>
                      <i
                        className={`key-${key.kind}`}
                        style={{ color: key.color }}
                        aria-hidden="true"
                      />
                      {key.label}
                    </li>
                  ))}
                </ul>
              )}
              <Status state={history}>
                {plotted &&
                  (plotted.points.some((p) => p.zone_id === selection.zone) ? (
                    <Suspense fallback={<Empty>Loading analytical chart…</Empty>}>
                      <TimeChart
                        option={predictionOption(
                          plotted,
                          selection.zone,
                          mode === 'retained',
                          [...context, ...actualRows],
                          shift(submission.body.origin_utc, 1),
                        )}
                        label="Target-aligned predictions and separately queried observations; U01 interval and median are independent."
                      />
                    </Suspense>
                  ) : (
                    <Empty>
                      No retained prediction at the displayed horizon. Inspect the explicit schedule
                      gap above.
                    </Empty>
                  ))}
              </Status>
              <Status state={actuals}>
                <span />
              </Status>
              <p className="qualification">
                U01 nominal 80% interval uses separate q10/q50/q90 estimators, without calibration.
                q50 is not ML03. ML03 may lie outside the interval. Marginal zone intervals are
                never summed citywide.
              </p>
              <details>
                <summary>Prediction diagnostics, target availability and provenance</summary>
                <div
                  className="table-scroll"
                  tabIndex={0}
                  role="region"
                  aria-label="Scrollable data table"
                >
                  <table>
                    <caption>
                      Raw/native/final values; actuals joined by exact zone and target-hour keys
                    </caption>
                    <thead>
                      <tr>
                        <th>Model / horizon</th>
                        <th>Target UTC</th>
                        <th>Raw</th>
                        <th>Native</th>
                        <th>Final</th>
                        <th>Status</th>
                        <th>Actual</th>
                        <th>Identity</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.data.data.points
                        .filter((p) => p.zone_id === selection.zone)
                        .map((p) => {
                          const actual = actuals.error
                            ? { label: 'Availability unknown · actual query failed', value: null }
                            : actualStatus(p, actualQueried, actualRows, c);
                          return (
                            <tr key={`${p.model_id}/${p.horizon_hours}`}>
                              <td>
                                {modelLabel(p.model_id)} / h{p.horizon_hours}
                              </td>
                              <td>{p.target_start_utc}</td>
                              <td>{format(p.raw_prediction, 4)}</td>
                              <td>{format(p.native_prediction, 4)}</td>
                              <td>{format(p.prediction, 4)}</td>
                              <td>
                                {p.prediction_status}
                                {p.clipped && ' · clipped'}
                                {p.fallback_used && ` · ${p.fallback_id}`}
                                {p.failure_code && ` · ${p.failure_code}`}
                                {p.native_unavailable_reason && (
                                  <small>Native reason code: {p.native_unavailable_reason}</small>
                                )}
                                <small>{p.metadata_unavailable_reason}</small>
                              </td>
                              <td>
                                {actual.label}
                                {actual.value !== null && ` · ${format(actual.value, 0)}`}
                              </td>
                              <td>
                                <button
                                  className="table-link"
                                  onClick={() => showProvenance(p.provenance_id)}
                                >
                                  Inspect
                                </button>
                              </td>
                            </tr>
                          );
                        })}
                    </tbody>
                  </table>
                </div>
                {result.data.data.uncertainty
                  .filter((u) => u.zone_id === selection.zone)
                  .map((u) => (
                    <div className="uncertainty-detail" key={u.target_start_utc}>
                      <h3>U01 · independent h1 quantiles</h3>
                      <p>
                        {u.interval_available
                          ? `q10 ${format(u.lower, 4)} · q50 ${format(u.quantiles.final[1], 4)} · q90 ${format(u.upper, 4)}`
                          : `Interval unavailable · ${explain(u.failure_code)}`}
                      </p>
                      {u.failure_code && <p>Failure code: {u.failure_code}</p>}
                      <p>
                        Raw: {u.quantiles.raw.map((v) => format(v, 4)).join(' / ')} · constrained:{' '}
                        {u.quantiles.constrained.map((v) => format(v, 4)).join(' / ')} · crossing:{' '}
                        {String(u.raw_crossing)}
                      </p>
                      {u.estimator_identity_ids.map((id) => (
                        <button key={id} className="table-link" onClick={() => showProvenance(id)}>
                          {id}
                        </button>
                      ))}
                    </div>
                  ))}
              </details>
            </section>
            <details className="panel">
              <summary>Request provenance and observation cutoff</summary>
              <pre>{JSON.stringify(result.data.meta, null, 2)}</pre>
              <div className="provenance-parents">
                {result.data.meta.provenance_ids.map((id) => (
                  <button className="table-link" key={id} onClick={() => showProvenance(id)}>
                    {id}
                  </button>
                ))}
              </div>
            </details>
          </>
        )}
      </Status>
    </>
  );
}
