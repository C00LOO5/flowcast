import { expect, it } from 'vitest';
import {
  ACCEPTED_B_H1,
  forecastLegend,
  MODEL_ORDER,
  modelColor,
  modelLabel,
  orderedModels,
  explain,
  metricLabel,
} from '../src/state/presentation';
import { utcLabel, localLabel } from '../src/state/time';
it('labels every approved model with immutable ID and assigns stable unique colors', () => {
  for (const id of MODEL_ORDER) expect(modelLabel(id)).toContain(`· ${id}`);
  expect(new Set(MODEL_ORDER.map(modelColor)).size).toBe(MODEL_ORDER.length);
  expect(modelLabel('ML03')).toBe('LightGBM Poisson · ML03');
  expect(modelLabel('B05')).toBe('Weekday-hour mean · B05');
  expect(orderedModels(['B00', 'B05', 'ML03', 'ML03'])).toEqual(['ML03', 'B05', 'B00']);
  expect(modelLabel('unknown')).toBe('unknown');
});
it('keeps unavailable, undefined, zero and not recorded distinct without invented reasons', () => {
  expect(explain('dst_ambiguous')).toContain('Repeated New York hour');
  expect(explain('not_queried')).toBe('Not queried');
  expect(explain('not_recorded_in_source')).toBe('Not recorded in the source');
  expect(explain('undefined_training_scale')).toBe('Training scale is undefined');
  expect(explain('future_code')).toBe('Unclassified reason (future_code)');
  expect(metricLabel('mae')).toBe('MAE');
});
it('preserves the fixed accepted B h1 reference and authoritative UTC display with DST offsets', () => {
  expect(ACCEPTED_B_H1).toMatchObject({
    reductionPercent: '32.48',
    primaryMae: '3.249910',
    comparatorMae: '4.813456',
    samples: '567,817',
    zones: '263',
  });
  expect(utcLabel('2025-11-02T05:00:00Z')).toBe('02 Nov 2025, 05:00 UTC');
  expect(localLabel('2025-11-02T05:00:00Z')).toContain('GMT-04:00');
  expect(localLabel('2025-11-02T06:00:00Z')).toContain('GMT-05:00');
});

it('provides a full wrapping legend with the same model order/colors and distinct observation/quantile keys', () => {
  const keys = forecastLegend(['B05', 'ML03'], true);
  expect(keys.map((k) => k.label)).toEqual([
    'Completed observations · before issuance',
    'Actuals · retrospective comparison',
    modelLabel('ML03'),
    modelLabel('B05'),
    'Independent quantiles · U01 nominal 80% interval',
    'Independent quantile median · U01 q50',
  ]);
  expect(keys[2]?.color).toBe(modelColor('ML03'));
  expect(keys[3]?.color).toBe(modelColor('B05'));
  expect(keys[1]?.kind).toBe('dashed');
  expect(forecastLegend(['ML03'], false)).toHaveLength(3);
});
