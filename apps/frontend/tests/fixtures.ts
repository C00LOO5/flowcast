import type { Catalog, Evidence } from '../src/api/client';
export const envelope = (data: unknown, mode = 'metadata') => ({
  schema_version: 'phase05-api-v1',
  request_id: 'synthetic',
  generated_at_utc: '2026-12-03T00:00:00Z',
  mode,
  data,
  meta: {
    row_count: Array.isArray(data) ? data.length : 1,
    provenance_ids: ['synthetic'],
    warnings: [],
  },
});
export const catalog = {
  catalog_sha256: 'synthetic',
  model_bundles: {},
  scientific_schemas: {},
  qualifications: [],
  capabilities: [
    'observations-2025',
    'observations-q1-2026',
    'replay:B-2026',
    'replay:A-2025',
    'replay:validation-2025',
    'evaluations:B-2026',
    'evaluations:A-2025',
    'evaluations:validation-2025',
    'statistics:full-2025',
    'statistics:original-2025-jan-aug',
    'full-2025-ML03-h01',
    'full-2025-ML03-h03',
    'full-2025-ML03-h06',
    'full-2025-ML03-h24',
    'full-2025-ML01-h01',
    'full-2025-ML02-h01',
    'original-2025-jan-aug-ML03-h01',
    'full-2025-U01-q10',
    'full-2025-U01-q50',
    'full-2025-U01-q90',
  ].map((id) => ({ id, status: 'ready', reason: null, required_for_default: true })),
  model_versions: (['original-2025-jan-aug', 'full-2025'] as const).map((id, i) => ({
    id,
    fit_start_utc: '2025-01-01T05:00:00Z',
    fit_end_utc: i ? '2026-01-01T05:00:00Z' : '2025-09-01T04:00:00Z',
    selection_available_at_utc: i ? '2026-01-01T05:00:00Z' : '2025-11-01T04:00:00Z',
    provenance_id: 'synthetic',
    earliest_origin_utc: i ? '2026-01-01T04:00:00Z' : '2025-11-01T03:00:00Z',
    models: Object.fromEntries([
      ...['ML01', 'ML02', 'ML03', 'B00', 'B01', 'B02', 'B03', 'B04', 'B05', 'B06'].map((m) => [
        m,
        [1, 3, 6, 24],
      ]),
      ['U01', [1]],
    ]),
  })),
  evidence: Object.fromEntries(
    ['validation-2025', 'A-2025', 'B-2026'].map((id, i) => [
      id,
      {
        model_version: i === 2 ? 'full-2025' : 'original-2025-jan-aug',
        diagnostic: i === 0,
        target_start_utc:
          i === 2 ? '2026-01-01T05:00:00Z' : i ? '2025-11-01T04:00:00Z' : '2025-09-01T04:00:00Z',
        target_end_utc:
          i === 2 ? '2026-04-01T04:00:00Z' : i ? '2026-01-01T05:00:00Z' : '2025-11-01T04:00:00Z',
        evaluation_dimensions: null,
        origin_ranges: Object.fromEntries(
          [1, 3, 6, 24].map((h) => [
            h,
            {
              start_utc:
                i === 2
                  ? '2026-01-01T04:00:00Z'
                  : i
                    ? '2025-11-01T03:00:00Z'
                    : '2025-09-01T03:00:00Z',
              end_utc: new Date(
                Date.parse(i === 2 ? '2026-04-01T04:00:00Z' : '2026-01-01T05:00:00Z') - h * 3600000,
              )
                .toISOString()
                .replace('.000Z', 'Z'),
            },
          ]),
        ),
      },
    ]),
  ) as Record<Evidence, Catalog['evidence'][Evidence]>,
  defaults: { model: 'ML03', comparator: 'B05', model_version: 'full-2025' },
  observation_bounds: { start_utc: '2025-01-01T05:00:00Z', end_utc: '2026-04-01T04:00:00Z' },
  limits: { hourly_hours: 744, rows: 50000 },
  provenance_ids: ['synthetic'],
};
export const zones = [
  {
    zone_id: 1,
    zone_name: 'Newark Airport',
    borough: 'EWR',
    service_zone: 'EWR',
    geometry_available: false,
  },
  {
    zone_id: 161,
    zone_name: 'Midtown Center',
    borough: 'Manhattan',
    service_zone: 'Yellow Zone',
    geometry_available: false,
  },
];
