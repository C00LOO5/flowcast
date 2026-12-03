import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';
import type { MetricRow } from '../../src/api/client';

test('evidence preserves undefined metrics, A/B scales and supplementary validation pinball identities', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (r) => r.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (r) => r.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/observations?*', (r) =>
    r.fulfill({ json: envelope([], 'observations') }),
  );
  await page.route('**/api/v1/evaluations?*', (route) => {
    const q = new URL(route.request().url()).searchParams;
    const model = q.get('model_id')!,
      eid = q.get('evidence_id')!;
    const row: MetricRow = {
      evidence_id: eid as MetricRow['evidence_id'],
      model_version: eid === 'B-2026' ? 'full-2025' : 'original-2025-jan-aug',
      model_id: model,
      horizon_hours: Number(q.get('horizon_hours')),
      scoring_mode: q.get('scoring_mode')!,
      aggregation: q.get('aggregation')!,
      zone_id: null,
      group: null,
      metric: 'mae',
      value: model === 'ML03' ? 10 : 20,
      units: 'recorded_pickups_per_zone_hour',
      undefined_reason: null,
      sample_count: 100,
      zone_count: 263,
      excluded_zone_count: 0,
      support_id: `${eid}:h1:final_common`,
      numerator: null,
      denominator: null,
      training_scale_id: null,
      provenance_id: 'synthetic',
      supplement_provenance_id: null,
    };
    const data =
      model === 'U01'
        ? [
            { ...row, metric: 'coverage', value: 0.75, units: 'ratio' },
            {
              ...row,
              metric: 'final_pinball_q10',
              value: 0.5,
              supplement_provenance_id:
                eid === 'validation-2025' && q.get('aggregation') === 'macro'
                  ? 'validation-supplement'
                  : null,
            },
          ]
        : [
            row,
            {
              ...row,
              metric: 'mase',
              value: null,
              undefined_reason: 'zero_training_scale',
              units: 'dimensionless',
              training_scale_id: eid === 'B-2026' ? 'B-full-2025' : 'A-jan-aug-2025',
            },
          ];
    return route.fulfill({ json: envelope(data, 'evaluation') });
  });
  await page.goto('/');
  await page.getByRole('button', { name: 'Evidence and Provenance', exact: false }).click();
  await expect(page.getByText('32.48%', { exact: true })).toBeVisible();
  await expect(page.getByText('Undefined · Training scale is zero').first()).toBeVisible();
  await expect(page.getByText('MASE scale: B-full-2025').first()).toBeVisible();
  await page
    .getByRole('combobox', { name: 'Evidence experiment', exact: true })
    .selectOption('validation-2025');
  await page
    .getByRole('combobox', { name: 'Uncertainty aggregation', exact: true })
    .selectOption('macro');
  await expect(
    page.getByText('Six validation macro-pinball fields', { exact: false }),
  ).toBeVisible();
  await expect(page.getByRole('button', { name: 'Validation supplement ↗' })).toBeVisible();
  await expect(page.getByText('32.48%', { exact: true })).toBeVisible();
  await expect(page.getByText('567,817 scored zone-hours', { exact: false })).toBeVisible();
  await expect(
    page.getByText('Fixed research reference, independent', { exact: false }),
  ).toBeVisible();
  await page.getByRole('combobox', { name: 'Evidence horizon', exact: true }).selectOption('3');
  await expect(
    page.getByText('U01 uncertainty diagnostics exist only at h1.', { exact: false }),
  ).toBeVisible();
});
