/** Display metadata only: immutable scientific IDs remain unchanged in API/provenance. */
export const MODEL_ORDER = [
  'ML03',
  'B05',
  'ML02',
  'ML01',
  'B00',
  'B01',
  'B02',
  'B03',
  'B04',
  'B06',
  'U01',
];
const MODELS: Record<string, { name: string; color: string }> = {
  ML03: { name: 'LightGBM Poisson', color: '#e5b878' },
  B05: { name: 'Weekday-hour mean', color: '#83b6ee' },
  ML02: { name: 'LightGBM L1', color: '#e899ac' },
  ML01: { name: 'Ridge regression', color: '#f69c72' },
  B00: { name: 'Zero baseline', color: '#c4ced7' },
  B01: { name: 'Zone mean', color: '#decf83' },
  B02: { name: 'Last observation', color: '#87c9e8' },
  B03: { name: '24-hour seasonal', color: '#b5c689' },
  B04: { name: '168-hour seasonal', color: '#e3b0d7' },
  B06: { name: 'Exponential smoothing', color: '#a1a8e8' },
  U01: { name: 'Independent quantiles', color: '#c2a8eb' },
};
export const modelLabel = (id: string) => (MODELS[id] ? `${MODELS[id].name} · ${id}` : id);
export const modelColor = (id: string) => MODELS[id]?.color ?? '#c4ced7';
export function compareModels(a: string, b: string): number {
  const rank = (id: string) => {
    const i = MODEL_ORDER.indexOf(id);
    return i < 0 ? MODEL_ORDER.length : i;
  };
  return rank(a) - rank(b) || a.localeCompare(b);
}
export function orderedModels(ids: string[]): string[] {
  return [...new Set(ids)].sort(compareModels);
}
const EXPLANATIONS: Record<string, string> = {
  dst_ambiguous: 'Repeated New York hour; observation unavailable',
  source_coverage_unavailable: 'Source coverage unavailable',
  incomplete_bucket: 'Incomplete observation coverage',
  not_queried: 'Not queried',
  not_recorded_in_source: 'Not recorded in the source',
  missing_retained_key: 'No retained prediction for this key',
  native: 'Direct prediction',
  fallback: 'Fallback prediction',
  failed: 'Prediction failed',
  unavailable: 'Unavailable',
  missing_history: 'Required historical observation unavailable',
  missing_training_statistic: 'Required frozen training statistic unavailable',
  no_prior_observation: 'No prior available observation',
  missing_seasonal_observation: 'Exact seasonal observation unavailable',
  uninitialized_model: 'No training observation initialized this model',
  invalid_prediction: 'Estimator returned an invalid prediction',
  no_training_observations: 'No available training observations',
  missing_seasonal_reference: 'Required seasonal observation unavailable',
  nonfinite_quantile_triple: 'At least one quantile estimator returned an invalid value',
  invalid_statistical_output: 'Statistical estimator returned an invalid value',
  zero_denominator: 'Scoring denominator is zero',
  empty_support: 'No eligible scoring samples',
  empty_scoring_support: 'No eligible scoring samples',
  no_defined_zones: 'No zones with a defined metric',
  zero_actual_sum: 'Observed pickups sum to zero on this support',
  undefined_training_scale: 'Training scale is undefined',
  zero_training_scale: 'Training scale is zero',
  zero_scale: 'Training scale is zero',
  final_common: 'Final · common support',
  native_common: 'Native · common support',
  final_own: 'Final · own support',
  native_own: 'Native · own support',
  pooled: 'Pooled samples',
  macro: 'Macro zones',
  per_zone: 'Selected zone',
  activity: 'Training activity groups',
  borough: 'Borough groups',
};
/** Unknown codes remain explicitly unexplained, rather than inventing scientific meaning. */
export const explain = (code: string | null | undefined) =>
  code == null ? 'Reason not recorded' : (EXPLANATIONS[code] ?? `Unclassified reason (${code})`);
const METRICS: Record<string, string> = {
  raw_crossing_count: 'Raw crossings · available targets',
  raw_crossing_rate: 'Raw crossing rate · available targets',
  finite_triples: 'Finite prediction triples',
  raw_crossing_count_all_finite: 'Raw crossings · all finite predictions',
  raw_crossing_rate_all_finite: 'Raw crossing rate · all finite predictions',
  mae: 'MAE',
  rmse: 'RMSE',
  mase: 'MASE',
  wape: 'WAPE',
  mean_signed_error: 'Mean signed error',
  coverage: 'Interval coverage',
  mean_width: 'Mean interval width',
  median_width: 'Median interval width',
};
export const metricLabel = (code: string) => METRICS[code] ?? code.replaceAll('_', ' ');
/** Fixed accepted reference from research/016; never recalculated from UI selections. */
export const ACCEPTED_B_H1 = {
  reductionPercent: '32.48',
  primaryMae: '3.249910',
  comparatorMae: '4.813456',
  samples: '567,817',
  zones: '263',
  experiment: 'Experiment B · January–March 2026',
};

export function forecastLegend(models: string[], uncertainty: boolean) {
  return [
    { label: 'Completed observations · before issuance', color: '#80dbbf', kind: 'line' },
    { label: 'Actuals · retrospective comparison', color: '#d9e3ea', kind: 'dashed' },
    ...orderedModels(models).map((id) => ({
      label: modelLabel(id),
      color: modelColor(id),
      kind: 'point',
    })),
    ...(uncertainty
      ? [
          {
            label: 'Independent quantiles · U01 nominal 80% interval',
            color: modelColor('U01'),
            kind: 'interval',
          },
          {
            label: 'Independent quantile median · U01 q50',
            color: modelColor('U01'),
            kind: 'diamond',
          },
        ]
      : []),
  ];
}
