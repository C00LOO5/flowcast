import type {
  Catalog,
  ForecastData,
  ForecastRequest,
  ObservationRow,
  PointRow,
} from '../api/client';
import { shift } from './time';

export type PointModel = ForecastRequest['model_ids'][number];
export function pointReady(
  c: Catalog,
  version: string,
  model: string,
  horizons: number[],
): boolean {
  return horizons.every((h) =>
    c.capabilities.some(
      (x) =>
        x.status === 'ready' &&
        x.id ===
          (model.startsWith('B')
            ? `statistics:${version}`
            : `${version}-${model}-h${String(h).padStart(2, '0')}`),
    ),
  );
}
export function quantilesReady(c: Catalog, version: string): boolean {
  return [10, 50, 90].every((q) =>
    c.capabilities.some((x) => x.status === 'ready' && x.id === `${version}-U01-q${q}`),
  );
}
export function requestIssue(
  c: Catalog,
  body: ForecastRequest,
  computed: boolean,
): string | undefined {
  const origin = Date.parse(body.origin_utc),
    earliest = c.model_versions.find((v) => v.id === body.model_version)?.earliest_origin_utc;
  if (!Number.isFinite(origin) || origin % 3600000) return 'Choose an exact UTC origin hour.';
  if (computed && (!earliest || origin < Date.parse(earliest)))
    return `This version requires origin at or after ${earliest}.`;
  if (
    origin < Date.parse(c.observation_bounds.start_utc) ||
    origin >= Date.parse(c.observation_bounds.end_utc)
  )
    return 'Origin is outside retained observation context.';
  if (!body.model_ids.length || body.model_ids.length > 3)
    return 'Choose one to three point models.';
  if (body.include_uncertainty && !body.horizons.includes(1)) return 'U01 is available only at h1.';
  if (computed && body.model_ids.some((m) => !pointReady(c, body.model_version, m, body.horizons)))
    return 'A selected model/horizon capability is unavailable.';
  if (computed && body.include_uncertainty && !quantilesReady(c, body.model_version))
    return 'The complete U01 estimator triple is unavailable.';
  return undefined;
}
export function actualStatus(
  row: PointRow,
  queried: boolean,
  actuals: ObservationRow[],
  c: Catalog,
): { value: number | null; label: string } {
  if (!queried) return { value: null, label: 'Not queried' };
  if (
    row.target_start_utc < c.observation_bounds.start_utc ||
    row.target_start_utc >= c.observation_bounds.end_utc
  )
    return { value: null, label: 'Unavailable · outside observation coverage' };
  const actual = actuals.find(
    (x) => x.zone_id === row.zone_id && x.interval_start_utc === row.target_start_utc,
  );
  return actual?.target_available
    ? { value: actual.pickup_count, label: 'Available' }
    : { value: null, label: `Unavailable · ${actual?.availability_reason ?? 'not returned'}` };
}
export function targetWindow(data: ForecastData, c: Catalog) {
  const times = data.points.map((r) => r.target_start_utc).sort();
  const start = times[0] ?? c.observation_bounds.end_utc,
    end = shift(times.at(-1) ?? start, 1);
  return {
    start_utc: start < c.observation_bounds.start_utc ? c.observation_bounds.start_utc : start,
    end_utc: end > c.observation_bounds.end_utc ? c.observation_bounds.end_utc : end,
  };
}
export function hourlyPairs(
  pairs: ReadonlyArray<readonly [number, number | null]>,
): Array<[number, number | null]> {
  if (!pairs.length) return [];
  const keyed = new Map(pairs),
    times = [...keyed.keys()].sort((a, b) => a - b);
  const result: Array<[number, number | null]> = [];
  for (let time = times[0]!; time <= times.at(-1)!; time += 3600000)
    result.push([time, keyed.get(time) ?? null]);
  return result;
}
function modelPairs(points: PointRow[], rolling: boolean): Array<[number, number | null]> {
  const pairs: Array<[number, number | null]> = points
    .sort((a, b) => a.target_start_utc.localeCompare(b.target_start_utc))
    .map((p) => [Date.parse(p.target_start_utc), p.prediction_available ? p.prediction : null]);
  return rolling ? hourlyPairs(pairs) : pairs;
}
export function predictionOption(
  data: ForecastData,
  zone: number,
  rolling: boolean,
  actuals: ObservationRow[],
) {
  const points = data.points.filter((p) => p.zone_id === zone),
    models = [...new Set(points.map((p) => p.model_id))];
  const palette = ['#e5b878', '#83b6ee', '#e899ac'];
  return {
    grid: { left: 46, right: 20, top: 65, bottom: 45 },
    tooltip: { trigger: 'item' },
    legend: { type: 'scroll', top: 0, textStyle: { color: '#b8cbd3', fontSize: 10 } },
    xAxis: {
      type: 'time',
      axisLabel: {
        color: '#99b1be',
        formatter: (v: number) => new Date(v).toISOString().slice(5, 16).replace('T', '\n'),
      },
    },
    yAxis: {
      type: 'value',
      name: 'Pickups / zone / hour',
      splitLine: { lineStyle: { color: '#2a3c48' } },
    },
    series: [
      {
        name: 'Observed (separate query)',
        type: 'line',
        data: hourlyPairs(
          actuals.map(
            (r) =>
              [
                Date.parse(r.interval_start_utc),
                r.target_available ? r.pickup_count : null,
              ] as const,
          ),
        ),
        connectNulls: false,
        showSymbol: false,
        lineStyle: { color: '#80dbbf', width: 2 },
        itemStyle: { color: '#80dbbf' },
      },
      ...models.map((model, i) => ({
        name: `${model} ${rolling ? 'rolling origins' : 'direct points'}`,
        type: rolling ? 'line' : 'scatter',
        data: modelPairs(
          points.filter((p) => p.model_id === model),
          rolling,
        ),
        connectNulls: false,
        symbolSize: 9,
        itemStyle: { color: palette[i] },
        lineStyle: { color: palette[i], width: 1.5 },
      })),
      {
        name: 'U01 nominal 80% interval',
        type: 'line',
        data: data.uncertainty
          .filter((u) => u.zone_id === zone && u.interval_available)
          .flatMap((u) => [
            [Date.parse(u.target_start_utc), u.lower],
            [Date.parse(u.target_start_utc), u.upper],
            [Date.parse(u.target_start_utc), null],
          ]),
        connectNulls: false,
        showSymbol: false,
        lineStyle: { color: '#c2a8eb', width: 5, opacity: 0.7 },
        itemStyle: { color: '#c2a8eb' },
      },
      {
        name: 'U01 q50 (independent)',
        type: 'scatter',
        symbol: 'diamond',
        symbolSize: 8,
        itemStyle: { color: '#c2a8eb' },
        data: data.uncertainty
          .filter((u) => u.zone_id === zone && u.interval_available)
          .map((u) => [Date.parse(u.target_start_utc), u.quantiles.final[1]]),
      },
    ],
  };
}
