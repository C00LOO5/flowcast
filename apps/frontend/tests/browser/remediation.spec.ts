import { expect, test } from '@playwright/test';
import { catalog, envelope, zones } from '../fixtures';
import { point } from '../prediction-fixtures';

test('mixed replay permits eligible horizons and exposes excluded h24 without a forecast', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (r) => r.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (r) => r.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/observations?*', (r) =>
    r.fulfill({ json: envelope([], 'observations') }),
  );
  await page.route('**/api/v1/replay?*', (r) => {
    const q = new URL(r.request().url()).searchParams;
    const points = [1, 3, 6].flatMap((h) =>
      ['ML03', 'B05'].map((m) => point(m as 'ML03' | 'B05', h, '2026-03-31T12:00:00Z')),
    );
    return r.fulfill({
      json: {
        ...envelope({ points, uncertainty: [] }, 'retained_replay'),
        meta: {
          row_count: 6,
          provenance_ids: ['synthetic'],
          warnings: [],
          schedule_gaps:
            q.get('horizons') === '24'
              ? [
                  {
                    model_id: 'ML03',
                    horizon_hours: 24,
                    reason: 'boundary_excluded',
                    origin_start_utc: '2026-03-31T12:00:00Z',
                    origin_end_utc: '2026-03-31T13:00:00Z',
                  },
                ]
              : [
                  {
                    model_id: 'ML03',
                    horizon_hours: 24,
                    reason: 'boundary_excluded',
                    origin_start_utc: '2026-03-31T12:00:00Z',
                    origin_end_utc: '2026-03-31T13:00:00Z',
                  },
                  {
                    model_id: 'B05',
                    horizon_hours: 24,
                    reason: 'boundary_excluded',
                    origin_start_utc: '2026-03-31T12:00:00Z',
                    origin_end_utc: '2026-03-31T13:00:00Z',
                  },
                ],
        },
      },
    });
  });
  await page.goto('/forecast');
  await page.getByLabel('Origin hour · UTC').fill('2026-03-31T12:00');
  await page.getByLabel('Request all four direct horizons').check();
  await expect(
    page.getByRole('button', { name: 'Load retained replay', exact: true }),
  ).toBeEnabled();
  await page.getByRole('button', { name: 'Load retained replay', exact: true }).click();
  await expect(
    page.getByText('Some retained horizons are unavailable', { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByText(
      'LightGBM Poisson · ML03 · h24: Excluded by the retained evaluation boundary; no prediction recorded.',
      { exact: true },
    ),
  ).toBeVisible();
  await page.getByLabel('Request all four direct horizons').uncheck();
  await page.getByRole('combobox', { name: 'Displayed horizon', exact: true }).selectOption('24');
  await expect(
    page.getByRole('button', { name: 'Load retained replay', exact: true }),
  ).toBeDisabled();
});

test('Experiment A crossing populations display their exact distinct counts and sources', async ({
  page,
}) => {
  await page.route('**/api/v1/catalog', (r) => r.fulfill({ json: envelope(catalog) }));
  await page.route('**/api/v1/zones', (r) => r.fulfill({ json: envelope(zones) }));
  await page.route('**/api/v1/evaluations?*', (r) => {
    const q = new URL(r.request().url()).searchParams,
      model = q.get('model_id')!;
    const base = {
      evidence_id: q.get('evidence_id'),
      model_version: q.get('evidence_id') === 'A-2025' ? 'original-2025-jan-aug' : 'full-2025',
      model_id: model,
      horizon_hours: 1,
      scoring_mode: model === 'U01' ? 'uncertainty' : 'final_common',
      aggregation: 'pooled',
      zone_id: null,
      group: 'all',
      units: 'ratio',
      undefined_reason: null,
      sample_count: 384769,
      zone_count: null,
      excluded_zone_count: null,
      training_scale_id: null,
      supplement_provenance_id: null,
    };
    const data =
      model === 'U01'
        ? [
            {
              ...base,
              metric: 'raw_crossing_rate',
              value: 0.030129766171391147,
              numerator: 11593,
              denominator: 384769,
              population_id: 'available_target_predictions',
              population_name: 'Available-target predictions',
              support_id: 'A:h1:available-target',
              provenance_id: 'synthetic-metrics',
            },
            {
              ...base,
              metric: 'raw_crossing_rate_all_finite',
              value: 0.030309243566617787,
              numerator: 11678,
              denominator: 385295,
              population_id: 'all_finite_predictions',
              population_name: 'All finite predictions',
              support_id: 'A:h1:all-finite',
              provenance_id: 'synthetic-populations',
            },
          ]
        : [
            {
              ...base,
              metric: 'mae',
              value: 1,
              numerator: null,
              denominator: null,
              support_id: 'common',
              provenance_id: 'synthetic',
            },
          ];
    return r.fulfill({ json: envelope(data, 'evaluation') });
  });
  await page.goto('/evidence');
  await page
    .getByRole('combobox', { name: 'Evidence experiment', exact: true })
    .selectOption('A-2025');
  const table = page.getByRole('region', { name: 'Raw crossing population comparison' });
  await expect(table.getByText('11,678 / 385,295', { exact: true })).toBeVisible();
  await expect(table.getByText('11,593 / 384,769', { exact: true })).toBeVisible();
  await expect(table.getByText('3.030924%', { exact: false })).toBeVisible();
  await expect(table.getByText('3.012977%', { exact: false })).toBeVisible();
  await expect(table.getByText('All finite predictions', { exact: false })).toBeVisible();
  await expect(table.getByText('Available-target predictions', { exact: false })).toBeVisible();
  await expect(table.getByRole('button', { name: 'Crossing source ↗' })).toHaveCount(2);
});
