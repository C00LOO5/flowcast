import { expect, it } from 'vitest';
import {
  hourlyPairs,
  actualStatus,
  predictionOption,
  quantilesReady,
  requestIssue,
  targetWindow,
} from '../src/state/forecast';
import { modelLabel } from '../src/state/presentation';
import { catalog } from './fixtures';
import { observed, point, predictionData } from './prediction-fixtures';
import type { Catalog, ForecastRequest } from '../src/api/client';
const c = catalog as Catalog;
it('breaks lines across absent retained or unqueried actual hours', () => {
  const hour = Date.parse('2026-01-02T03:00:00Z');
  expect(
    hourlyPairs([
      [hour, 0],
      [hour + 7200000, 5],
    ]),
  ).toEqual([
    [hour, 0],
    [hour + 3600000, null],
    [hour + 7200000, 5],
  ]);
});
const body: ForecastRequest = {
  origin_utc: '2026-01-01T04:00:00Z',
  model_version: 'full-2025',
  model_ids: ['ML03'],
  horizons: [1],
  zones: { all: true },
};
it('enforces exact model-version origin gates without user issuance overrides', () => {
  expect(requestIssue(c, body, true)).toBeUndefined();
  expect(requestIssue(c, { ...body, origin_utc: '2026-01-01T03:00:00Z' }, true)).toContain(
    'requires origin',
  );
  expect(
    requestIssue(
      c,
      { ...body, model_version: 'original-2025-jan-aug', origin_utc: '2025-11-01T03:00:00Z' },
      true,
    ),
  ).toBeUndefined();
  expect(
    requestIssue(
      c,
      { ...body, model_version: 'original-2025-jan-aug', origin_utc: '2025-11-01T02:00:00Z' },
      true,
    ),
  ).toContain('requires origin');
  expect(requestIssue(c, { ...body, origin_utc: '2025-10-01T04:00:00Z' }, false)).toBeUndefined();
});
it('disables absent estimator triples and unsupported uncertainty horizons', () => {
  expect(quantilesReady(c, 'full-2025')).toBe(true);
  expect(requestIssue(c, { ...body, include_uncertainty: true, horizons: [3] }, true)).toContain(
    'h1',
  );
  const missing = { ...c, capabilities: c.capabilities.filter((x) => !x.id.endsWith('U01-q90')) };
  expect(requestIssue(missing, { ...body, include_uncertainty: true }, true)).toContain('triple');
});
it('keeps unqueried actuals distinct from unavailable and genuine zero', () => {
  expect(actualStatus(point(), true, [], c)).toEqual({
    value: null,
    label: 'Availability unknown · observation not returned',
  });
  expect(actualStatus(point(), false, [], c)).toEqual({ value: null, label: 'Not queried' });
  expect(actualStatus(point(), true, [observed()], c)).toEqual({ value: 0, label: 'Available' });
  expect(
    actualStatus(
      point(),
      true,
      [
        {
          ...observed(),
          target_available: false,
          pickup_count: null,
          availability_reason: 'dst_ambiguous',
        },
      ],
      c,
    ).label,
  ).toContain('Repeated New York hour');
  expect(
    actualStatus({ ...point(), target_start_utc: '2026-04-02T00:00:00Z' }, true, [], c).label,
  ).toContain('outside');
});
it('renders direct horizons as sparse points and independent U01 without containment', () => {
  const data = predictionData();
  data.points.push(point('ML03', 24));
  const chart = predictionOption(data, 161, false, []);
  expect(chart.series.find((s) => s.name === `${modelLabel('ML03')} direct points`)?.type).toBe(
    'scatter',
  );
  expect(
    chart.series.find((s) => s.name === `${modelLabel('ML03')} direct points`)?.data,
  ).toHaveLength(2);
  expect(data.points[0]?.prediction).toBe(10);
  expect(data.uncertainty[0]?.upper).toBe(5);
  expect(chart.series.find((s) => s.name === 'U01 q50 (independent)')?.data).toEqual([
    [Date.parse(point().target_start_utc), 2],
  ]);
  expect(
    predictionOption(data, 161, true, []).series.find(
      (s) => s.name === `${modelLabel('ML03')} rolling origins`,
    )?.type,
  ).toBe('line');
  expect(targetWindow(data, c)).toEqual({
    start_utc: point().target_start_utc,
    end_utc: '2026-01-03T04:00:00Z',
  });
});

it('splits completed context and retrospective actuals at issuance, never at computation time', () => {
  const data = predictionData();
  const issue = Date.parse(point().logical_issued_at_utc);
  const observations = [
    observed(point().origin_utc),
    observed(),
    { ...observed('2026-01-02T05:00:00Z'), target_available: false, pickup_count: null },
  ];
  const option = predictionOption(data, 161, false, observations);
  const context = option.series[0]!,
    actual = option.series[1]!;
  expect(context.data).toEqual([
    [issue - 3600000, 0],
    [issue, null],
    [issue + 3600000, null],
  ]);
  expect(actual.data).toEqual([
    [issue - 3600000, null],
    [issue, 0],
    [issue + 3600000, null],
  ]);
  expect(context).toMatchObject({ markLine: { data: [{ xAxis: issue }] } });
  expect(actual).toMatchObject({ lineStyle: { type: 'dashed' }, showSymbol: true });
  expect(
    predictionOption(data, 161, false, [{ ...observed(), zone_id: 1 }]).series[1]!.data,
  ).toEqual([]);
});
it('keeps model order and colors independent of payload order and retained/computed mode', () => {
  const data = predictionData();
  const before = JSON.stringify(data);
  const computed = predictionOption(data, 161, false, []);
  const retained = predictionOption({ ...data, points: [...data.points].reverse() }, 161, true, []);
  for (const [index, id] of ['ML03', 'B05'].entries()) {
    expect(computed.series[index + 2]!.name).toContain(modelLabel(id));
    expect(retained.series[index + 2]!.name).toContain(modelLabel(id));
    expect(computed.series[index + 2]!.itemStyle.color).toBe(
      retained.series[index + 2]!.itemStyle.color,
    );
  }
  expect(JSON.stringify(data)).toBe(before);
});

it('keeps the selected issuance marker when the latest replay origin is boundary-excluded', () => {
  const issuance = '2026-03-31T13:00:00Z';
  const chart = predictionOption(predictionData(), 161, true, [], issuance);
  expect(chart.series[0]).toMatchObject({ markLine: { data: [{ xAxis: Date.parse(issuance) }] } });
});
