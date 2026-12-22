import { lazy, Suspense, useState } from 'react';
import { evaluations, ready } from '../api/client';
import type { Catalog, Evidence as EvidenceId, MetricRow, ZoneRow } from '../api/client';
import { useLoad } from '../state/load';
import {
  ACCEPTED_B_H1,
  compareModels,
  explain,
  metricLabel,
  modelColor,
  modelLabel,
  orderedModels,
} from '../state/presentation';
import type { Selection } from '../state/explore';
import { format } from '../state/time';
import { Empty, Field, Section, Status } from '../components/Shared';
const TimeChart = lazy(() => import('../components/TimeChart'));

export default function Evidence({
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
  const [evidence, updateEvidence] = useState<EvidenceId>(
    selection.version === 'original-2025-jan-aug' ? 'A-2025' : 'B-2026',
  );
  const setEvidence = (id: EvidenceId) => {
    updateEvidence(id);
    select({ ...selection, version: c.evidence[id].model_version });
  };
  const horizon = selection.horizon ?? 1;
  const setHorizon = (horizon: number) => select({ ...selection, horizon });
  const zone = selection.zone;
  const setZone = (zone: number) => select({ ...selection, zone });
  const [model, setModel] = useState('ML03');
  const [aggregation, setAggregation] = useState('pooled'),
    [support, setSupport] = useState('final_common'),
    [uncertaintyAggregation, setUncertaintyAggregation] = useState('pooled');
  const [artifactSearch, setArtifactSearch] = useState('');
  const capability = ready(c, `evaluations:${evidence}`);
  const query = {
    evidence_id: evidence,
    horizon_hours: horizon,
    scoring_mode: support,
    aggregation,
    ...(aggregation === 'per_zone' ? { zone_id: zone } : {}),
  };
  const pointMetrics = useLoad(
    async (signal) => {
      const primary = await evaluations({ ...query, model_id: model }, signal);
      const comparator =
        model === c.defaults.comparator
          ? undefined
          : await evaluations({ ...query, model_id: c.defaults.comparator }, signal);
      return [...primary.data, ...(comparator?.data ?? [])];
    },
    JSON.stringify({ ...query, model }),
    capability,
  );
  const quantileMetrics = useLoad(
    (signal) =>
      evaluations(
        {
          evidence_id: evidence,
          horizon_hours: 1,
          model_id: 'U01',
          scoring_mode: 'uncertainty',
          aggregation: uncertaintyAggregation,
          ...(uncertaintyAggregation === 'per_zone' ? { zone_id: zone } : {}),
        },
        signal,
      ),
    `${evidence}/${horizon}/${uncertaintyAggregation}/${zone}/${pointMetrics.loading}`,
    capability && horizon === 1 && !pointMetrics.loading,
  );
  const names = {
    'validation-2025': 'Validation · research diagnostics',
    'A-2025': 'Experiment A · exposed Nov–Dec 2025',
    'B-2026': 'Experiment B · Q1 2026 temporal generalization',
  };
  const points = [...(pointMetrics.data ?? [])].sort((a, b) =>
      compareModels(a.model_id, b.model_id),
    ),
    metrics = [...new Set(points.map((r) => r.metric))];
  const mae = points.filter((r) => r.metric === 'mae');
  const chart = {
    tooltip: { trigger: 'item' },
    xAxis: {
      type: 'category',
      data: mae.map((r) => modelLabel(r.model_id).replace(' · ', '\n')),
      axisLabel: { color: '#c5d5de', fontSize: 12, interval: 0 },
    },
    yAxis: {
      type: 'value',
      name: 'MAE · pickups / zone / hour',
      axisLabel: { color: '#bacbd6', fontSize: 12 },
      nameTextStyle: { color: '#bacbd6', fontSize: 12 },
      splitLine: { lineStyle: { color: '#2a3c48' } },
    },
    series: [
      {
        name: 'Accepted MAE',
        type: 'bar',
        barMaxWidth: 75,
        data: mae.map((r) => ({
          value: r.value,
          itemStyle: { color: modelColor(r.model_id) },
        })),
      },
    ],
  };
  const metricTable = (rows: MetricRow[]) => (
    <div className="table-scroll" tabIndex={0} role="region" aria-label="Scrollable data table">
      <table>
        <caption>Accepted metrics with exact support and source identities</caption>
        <thead>
          <tr>
            <th>Model / metric</th>
            <th>Value</th>
            <th>Units / scale</th>
            <th>Support</th>
            <th>Samples / zones</th>
            <th>Provenance</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={`${r.model_id}/${r.metric}/${i}`}>
              <td>
                {modelLabel(r.model_id)} · {metricLabel(r.metric)}
                {r.population_name && <small>{r.population_name}</small>}
              </td>
              <td>
                {r.value === null
                  ? `Undefined · ${explain(r.undefined_reason)}`
                  : format(r.value, 5)}
                {r.population_id && (
                  <small>
                    Crossings {format(r.numerator, 0)} / {format(r.denominator, 0)}
                  </small>
                )}
                {r.value === null && <small>Code: {r.undefined_reason ?? 'not recorded'}</small>}
              </td>
              <td>
                {r.units}
                {r.training_scale_id && <small>MASE scale: {r.training_scale_id}</small>}
              </td>
              <td>
                {r.support_id}
                <small>
                  {r.aggregation}
                  {r.zone_id ? ` / zone${r.zone_id}` : ''}
                  {r.group ? ` / ${r.group}` : ''}
                </small>
              </td>
              <td>
                {format(r.sample_count, 0)} /{' '}
                {r.zone_count === null ? 'not recorded' : format(r.zone_count, 0)}
                {r.excluded_zone_count !== null && (
                  <small>{r.excluded_zone_count} zones excluded</small>
                )}
              </td>
              <td>
                <button className="table-link" onClick={() => showProvenance(r.provenance_id)}>
                  Source ↗
                </button>
                {r.supplement_provenance_id && (
                  <button
                    className="table-link supplement"
                    onClick={() => showProvenance(r.supplement_provenance_id!)}
                  >
                    Validation supplement ↗
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
  return (
    <>
      <div className="research-reference" aria-label="Fixed accepted Experiment B reference">
        <span className="eyebrow">ACCEPTED RESEARCH REFERENCE</span>
        <div className="reference-result">
          <div>
            <strong>{ACCEPTED_B_H1.reductionPercent}%</strong>
            <p>lower h1 MAE</p>
          </div>
          <div className="reference-comparators">
            <p>
              <b style={{ color: modelColor('ML03') }}>{modelLabel('ML03')}</b>
              <span>3.25 MAE</span>
            </p>
            <p>
              <b style={{ color: modelColor('B05') }}>{modelLabel('B05')}</b>
              <span>4.81 MAE</span>
            </p>
          </div>
        </div>
        <p>{ACCEPTED_B_H1.experiment} · preselected B05 comparator.</p>
        <p className="reference-support">
          {ACCEPTED_B_H1.samples} scored zone-hours · {ACCEPTED_B_H1.zones} zones · h1 pooled final
          all-point-model common support. MAE: pickups per zone-hour.
        </p>
        <small>
          Fixed research reference, independent of the experiment and controls selected below.
          Values rounded for display; accepted MAEs: {ACCEPTED_B_H1.primaryMae} (ML03),{' '}
          {ACCEPTED_B_H1.comparatorMae} (B05); accepted reduction 32.4828%.
        </small>
        <small>
          This aggregate result does not apply to every zone, horizon or future period. No
          statistical significance claim.
        </small>
      </div>
      <div className="controls evidence-controls">
        <Field label="Evidence experiment">
          <select value={evidence} onChange={(e) => setEvidence(e.target.value as EvidenceId)}>
            {(Object.keys(c.evidence) as EvidenceId[]).map((id) => (
              <option key={id} value={id}>
                {names[id]}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Evidence horizon">
          <select value={horizon} onChange={(e) => setHorizon(Number(e.target.value))}>
            {[1, 3, 6, 24].map((h) => (
              <option key={h} value={h}>
                h{h}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Point model">
          <select value={model} onChange={(e) => setModel(e.target.value)}>
            {orderedModels(
              Object.keys(
                c.model_versions.find((v) => v.id === c.evidence[evidence].model_version)!.models,
              ),
            )
              .filter((m) => m !== 'U01')
              .map((m) => (
                <option key={m} value={m}>
                  {modelLabel(m)}
                </option>
              ))}
          </select>
        </Field>
        <Field label="Scoring support">
          <select value={support} onChange={(e) => setSupport(e.target.value)}>
            {['final_common', 'native_common', 'final_own', 'native_own'].map((s) => (
              <option key={s} value={s}>
                {explain(s)}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Point aggregation">
          <select value={aggregation} onChange={(e) => setAggregation(e.target.value)}>
            <option value="pooled">Pooled samples</option>
            <option value="macro">Macro zones</option>
            <option value="per_zone">Selected zone</option>
          </select>
        </Field>
      </div>
      {(aggregation === 'per_zone' || uncertaintyAggregation === 'per_zone') && (
        <div className="controls">
          <Field label="Evidence zone">
            <select value={zone} onChange={(e) => setZone(Number(e.target.value))}>
              {zones.map((z) => (
                <option key={z.zone_id} value={z.zone_id}>
                  {z.zone_id} · {z.zone_name}
                </option>
              ))}
            </select>
          </Field>
        </div>
      )}
      <div className={`notice ${c.evidence[evidence].diagnostic ? 'research' : ''}`}>
        {names[evidence]}.{' '}
        {evidence === 'validation-2025'
          ? 'Selection evidence, not deployment replay.'
          : evidence === 'A-2025'
            ? 'Exposed historical evaluation.'
            : 'Q1 2026 was reserved for evaluation before acquisition and scoring. This is the completed evaluation.'}{' '}
        MASE uses{' '}
        {evidence === 'B-2026'
          ? 'full-2025 training scale B'
          : 'January–August 2025 training scale A'}
        ; A/B scales are distinct.
      </div>
      {!capability && (
        <Empty>
          This evaluation capability is unavailable. Artifact identities remain in the catalog
          below.
        </Empty>
      )}
      <section className="panel evidence-panel">
        <Section
          eyebrow="POINT FORECAST COMPARISON"
          title={`${modelLabel(model)} and ${modelLabel(c.defaults.comparator)} · h${horizon}`}
        />
        <p className="qualification">
          Common support compares models on the same scored keys. Own support can differ by model.
          Native scores exclude fallback predictions. Final scores include them where the model
          supports fallback. The dashboard reads these metrics from frozen publications.
        </p>
        <Status state={pointMetrics}>
          {points.length ? (
            <>
              <div className="evidence-chart">
                <Suspense fallback={<Empty>Loading comparison…</Empty>}>
                  <TimeChart
                    option={chart}
                    label="Accepted mean absolute error comparison on the selected experiment, horizon and support."
                  />
                </Suspense>
                <div className="metric-summary">
                  {metrics.map((metric) => (
                    <div key={metric}>
                      <span>{metricLabel(metric)}</span>
                      {points
                        .filter((p) => p.metric === metric)
                        .map((r) => (
                          <p key={r.model_id}>
                            <b style={{ color: modelColor(r.model_id) }}>
                              {modelLabel(r.model_id)}
                            </b>{' '}
                            {r.value === null
                              ? `Undefined · ${explain(r.undefined_reason)}`
                              : format(r.value, 4)}
                            <small>{r.training_scale_id ?? r.units}</small>
                          </p>
                        ))}
                    </div>
                  ))}
                </div>
              </div>
              {metricTable(points)}
            </>
          ) : (
            <Empty>No matching point evidence is available.</Empty>
          )}
        </Status>
      </section>
      <section className="panel evidence-panel">
        <Section eyebrow="INDEPENDENT U01 · H1 ONLY" title="Uncertainty diagnostics">
          <Field label="Uncertainty aggregation">
            <select
              value={uncertaintyAggregation}
              onChange={(e) => setUncertaintyAggregation(e.target.value)}
            >
              {['pooled', 'macro', 'per_zone', 'activity', 'borough'].map((s) => (
                <option key={s} value={s}>
                  {explain(s)}
                </option>
              ))}
            </select>
          </Field>
        </Section>
        <p className="qualification">
          Nominal 80% marginal interval, no calibration; separate quantile estimators.
          Coverage/width refer to accepted support, not operational guarantees. Crossing and
          unavailable counts have their own retained denominators. All finite predictions include
          triples with unavailable targets; available-target predictions require scoring actuals.
          Separate all-finite counts/rates are retained only for A/B pooled evidence, not inferred
          for validation, macro or grouped dimensions.
        </p>
        {horizon !== 1 ? (
          <Empty>U01 uncertainty diagnostics exist only at h1. Select h1 to inspect them.</Empty>
        ) : (
          <Status state={quantileMetrics}>
            {quantileMetrics.data && (
              <>
                {quantileMetrics.data.data.some((r) => r.supplement_provenance_id) && (
                  <div className="notice">
                    Six validation macro-pinball fields use the accepted supplementary evidence.
                    Original missing fields remain unchanged and are never zero.
                  </div>
                )}
                <div
                  className="table-scroll"
                  tabIndex={0}
                  role="region"
                  aria-label="Raw crossing population comparison"
                >
                  <table>
                    <caption>Raw quantile crossing populations · retained evidence</caption>
                    <thead>
                      <tr>
                        <th>Population</th>
                        <th>Crossings / eligible triples</th>
                        <th>Crossing rate</th>
                        <th>Source</th>
                      </tr>
                    </thead>
                    <tbody>
                      {quantileMetrics.data.data
                        .filter(
                          (r) =>
                            r.metric === 'raw_crossing_rate' ||
                            r.metric === 'raw_crossing_rate_all_finite',
                        )
                        .map((r) => (
                          <tr key={r.metric}>
                            <td>
                              {r.population_name ?? 'Available-target predictions'}
                              <small>{explain(r.aggregation)}</small>
                            </td>
                            <td>
                              {r.numerator === null ? 'Not recorded' : format(r.numerator, 0)} /{' '}
                              {r.denominator === null ? 'Not recorded' : format(r.denominator, 0)}
                            </td>
                            <td>
                              {r.value === null
                                ? `Undefined · ${explain(r.undefined_reason)}`
                                : new Intl.NumberFormat('en-US', {
                                    style: 'percent',
                                    maximumFractionDigits: 6,
                                  }).format(r.value)}
                              <small>
                                Retained ratio: {r.value === null ? 'undefined' : String(r.value)}
                              </small>
                            </td>
                            <td>
                              <button
                                className="table-link"
                                onClick={() => showProvenance(r.provenance_id)}
                              >
                                Crossing source ↗
                              </button>
                              <small>{r.support_id}</small>
                            </td>
                          </tr>
                        ))}
                    </tbody>
                  </table>
                </div>
                {metricTable(quantileMetrics.data.data)}
              </>
            )}
          </Status>
        )}
      </section>
      <section className="panel evidence-panel">
        <Section eyebrow="ARTIFACT AND MODEL PROVENANCE" title="Inspect the accepted identities" />
        <Field label="Find artifact identity">
          <input
            type="search"
            value={artifactSearch}
            onChange={(e) => setArtifactSearch(e.target.value)}
            placeholder="Model, observation, freeze or supplement ID"
          />
        </Field>
        <div className="artifact-list">
          {c.provenance_ids
            .filter((id) => id.toLowerCase().includes(artifactSearch.toLowerCase()))
            .map((id) => (
              <button key={id} className="table-link" onClick={() => showProvenance(id)}>
                {id} ↗
              </button>
            ))}
        </div>
        <p className="qualification">
          Catalog {c.catalog_sha256}. Curated identities contain no arbitrary workstation file
          access. Prediction-level clipping, fallback and native/final diagnostics are in Forecast
          and Replay.
        </p>
      </section>
      <section className="panel scientific-notes">
        <Section eyebrow="SCIENTIFIC QUALIFICATIONS" title="What these results measure" />
        <p>
          Unreconciled recorded fulfilled Yellow Taxi pickups across 263 mapped zones. This does not
          estimate latent passenger demand or establish operational hourly TLC timeliness.
        </p>
        <p>
          Models, F04 features and transformations are frozen. Original selected models serve only
          after the accepted selection boundary; full-year models after their fitting cutoff. U01 is
          separate from Poisson and its intervals are not joint citywide uncertainty.
        </p>
        <p>
          No new scientific fits, calibration or evaluation populations are generated by this
          application. The completed experimental ledger remains 55/55.
        </p>
      </section>
    </>
  );
}
