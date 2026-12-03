import type { Catalog, ObservationRow, AggregateRow, ZoneRow, Version } from '../api/client';
import { HOUR, shift } from './time';

export type Selection = { zone: number; hour: string; version?: Version; horizon?: number };
export const COLORS = ['#e1ece1', '#a6d9c6', '#6cc5ae', '#38a38f', '#277c76', '#1d5d65', '#104650'];
export const MISSING = '#677987';
export const color = (value: number | null | undefined) =>
  value == null
    ? MISSING
    : value === 0
      ? COLORS[0]!
      : COLORS[1 + [10, 50, 100, 250, 500].filter((x) => value >= x).length]!;
export const visibleZones = (zones: ZoneRow[], search: string, borough: string) =>
  zones.filter(
    (z) =>
      (!borough || z.borough === borough) &&
      `${z.zone_id} ${z.zone_name}`.toLowerCase().includes(search.toLowerCase()),
  );
export function nyMidnight(year: number, month: number, day: number): string {
  const approximate = Date.UTC(year, month - 1, day, 5);
  const hour = Number(
    new Intl.DateTimeFormat('en-US', {
      timeZone: 'America/New_York',
      hour: 'numeric',
      hourCycle: 'h23',
    }).format(new Date(approximate)),
  );
  return new Date(approximate - hour * HOUR).toISOString().replace('.000Z', 'Z');
}
export function seriesWindow(hour: string, aggregation: 'hour' | 'day' | 'month', c: Catalog) {
  const lower = c.observation_bounds.start_utc;
  if (aggregation === 'hour') {
    const end = shift(hour, 1);
    return {
      start_utc: Date.parse(shift(end, -48)) < Date.parse(lower) ? lower : shift(end, -48),
      end_utc: end,
    };
  }
  const parts = new Intl.DateTimeFormat('en-US', {
    timeZone: 'America/New_York',
    year: 'numeric',
    month: 'numeric',
    day: 'numeric',
  }).formatToParts(new Date(hour));
  const value = (type: string) => Number(parts.find((x) => x.type === type)?.value);
  const year = value('year'),
    month = value('month'),
    day = value('day');
  const end = nyMidnight(year, month, aggregation === 'day' ? day : 1);
  const start =
    aggregation === 'day' ? nyMidnight(year, month, day - 28) : nyMidnight(year, month - 12, 1);
  return { start_utc: Date.parse(start) < Date.parse(lower) ? lower : start, end_utc: end };
}
export function observedValue(row: ObservationRow | AggregateRow): number | null {
  return row.target_available ? row.pickup_count : null;
}
