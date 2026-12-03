import { expect, it } from 'vitest';
import {
  color,
  MISSING,
  nyMidnight,
  observedValue,
  seriesWindow,
  visibleZones,
} from '../src/state/explore';
import { catalog, zones } from './fixtures';
import type { Catalog, ObservationRow } from '../src/api/client';
it('distinguishes zero, positive and unavailable with a fixed map scale', () => {
  expect(color(null)).toBe(MISSING);
  expect(color(0)).not.toBe(MISSING);
  expect(color(0)).not.toBe(color(0.1));
  expect(color(500)).toBe(color(5000));
});
it('includes Newark, filters locally and does not change all-zone context', () => {
  expect(visibleZones(zones, 'newark', '')).toEqual([zones[0]]);
  expect(visibleZones(zones, '', 'Manhattan')).toEqual([zones[1]]);
  expect(visibleZones(zones, 'absent', '')).toEqual([]);
  expect(zones).toHaveLength(2);
});
it('calendar boundaries preserve spring/autumn day length without host timezone arithmetic', () => {
  expect(nyMidnight(2026, 3, 8)).toBe('2026-03-08T05:00:00Z');
  expect(nyMidnight(2026, 3, 9)).toBe('2026-03-09T04:00:00Z');
  expect(nyMidnight(2025, 11, 2)).toBe('2025-11-02T04:00:00Z');
  expect(nyMidnight(2025, 11, 3)).toBe('2025-11-03T05:00:00Z');
});
it('bounds single-zone hourly and explicit aggregate windows', () => {
  const c = catalog as Catalog;
  expect(seriesWindow('2025-01-01T05:00:00Z', 'hour', c)).toEqual({
    start_utc: c.observation_bounds.start_utc,
    end_utc: '2025-01-01T06:00:00Z',
  });
  expect(seriesWindow('2026-03-10T04:00:00Z', 'day', c)).toEqual({
    start_utc: '2026-02-10T05:00:00Z',
    end_utc: '2026-03-10T04:00:00Z',
  });
  expect(seriesWindow('2026-03-10T04:00:00Z', 'month', c)).toEqual({
    start_utc: '2025-03-01T05:00:00Z',
    end_utc: '2026-03-01T05:00:00Z',
  });
});
it('unavailable values never become chart zeros', () => {
  expect(observedValue({ target_available: false, pickup_count: 0 } as ObservationRow)).toBeNull();
  expect(observedValue({ target_available: true, pickup_count: 0 } as ObservationRow)).toBe(0);
});
