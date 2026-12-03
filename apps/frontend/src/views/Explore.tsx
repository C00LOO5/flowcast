import { explain } from '../state/presentation';
import { lazy, Suspense, useEffect, useState } from 'react';
import { geometry, observations, ready } from '../api/client';
import type { Catalog, ZoneRow, ObservationRow } from '../api/client';
import { useLoad } from '../state/load';
import { color, observedValue, seriesWindow, visibleZones } from '../state/explore';
import type { Selection } from '../state/explore';
import { format, inputHour, localLabel, shift, utcHour } from '../state/time';
import { Empty, Field, Section, Status } from '../components/Shared';
import { Legend } from '../components/Legend';
const GeoMap = lazy(() => import('../components/GeoMap'));
const TimeChart = lazy(() => import('../components/TimeChart'));

export default function Explore({
  catalog,
  zones,
  selection,
  select,
}: {
  catalog: Catalog;
  zones: ZoneRow[];
  selection: Selection;
  select: (next: Selection) => void;
}) {
  const [draft, setDraft] = useState(inputHour(selection.hour)),
    [search, setSearch] = useState(''),
    [borough, setBorough] = useState(''),
    [aggregation, setAggregation] = useState<'hour' | 'day' | 'month'>('hour');
  const visible = visibleZones(zones, search, borough),
    bounds = catalog.observation_bounds;
  const mapData = useLoad(
    async (signal) =>
      observations(
        { start_utc: selection.hour, end_utc: shift(selection.hour, 1), all_zones: true },
        signal,
      ),
    selection.hour,
    true,
    true,
  );
  const window = seriesWindow(selection.hour, aggregation, catalog);
  const series = useLoad(
    (signal) => observations({ ...window, zone_id: selection.zone, aggregation }, signal),
    `${selection.zone}/${selection.hour}/${aggregation}`,
    window.start_utc < window.end_utc,
  );
  const geo = useLoad(() => geometry(), 'geometry', ready(catalog, 'geometry') && !!mapData.data);
  const rows = (mapData.data?.data ?? []) as ObservationRow[],
    selected = rows.find((r) => r.zone_id === selection.zone),
    zone = zones.find((z) => z.zone_id === selection.zone);
  const filtered = rows.filter((r) => visible.some((z) => z.zone_id === r.zone_id));
  const changeHour = (hour: string) => {
    select({ ...selection, hour });
    setDraft(inputHour(hour));
  };
  const chartRows = series.data?.data ?? [];
  const [chartReady, setChartReady] = useState(false);
  useEffect(() => {
    if (series.data?.data.length) setChartReady(true);
  }, [series.data]);
  const displayedHour = rows[0]?.interval_start_utc ?? selection.hour;
  const chartOption = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: chartRows.map((r) => r.interval_start_utc),
      axisLabel: {
        formatter: (s: string) => s.slice(5, 16).replace('T', '\n'),
        color: '#bacbd6',
        fontSize: 12,
        hideOverlap: true,
      },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#bacbd6', fontSize: 12 },
      nameTextStyle: { color: '#bacbd6', fontSize: 12 },
      name: aggregation === 'hour' ? 'Pickups / hour' : `Pickups / ${aggregation}`,
      splitLine: { lineStyle: { color: '#2a3c48' } },
    },
    series: [
      {
        name: 'Observed fulfilled pickups',
        type: 'line',
        data: chartRows.map(observedValue),
        connectNulls: false,
        showSymbol: false,
        lineStyle: { color: '#80dbbf', width: 2 },
        areaStyle: { color: '#80dbbf', opacity: 0.06 },
      },
    ],
  };
  return (
    <>
      <form
        className="controls explore-controls"
        onSubmit={(e) => {
          e.preventDefault();
          changeHour(utcHour(draft));
        }}
      >
        <Field label="Observation hour · UTC">
          <input
            type="datetime-local"
            step="3600"
            required
            min={inputHour(bounds.start_utc)}
            max={inputHour(shift(bounds.end_utc, -1))}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
          />
        </Field>
        <button className="primary" type="submit">
          Explore hour
        </button>
        <div className="hour-stepper">
          <button
            type="button"
            className="secondary"
            aria-label="Previous UTC hour"
            disabled={selection.hour <= bounds.start_utc}
            onClick={() => changeHour(shift(selection.hour, -1))}
          >
            ←
          </button>
          <button
            type="button"
            className="secondary"
            aria-label="Next UTC hour"
            disabled={shift(selection.hour, 1) >= bounds.end_utc}
            onClick={() => changeHour(shift(selection.hour, 1))}
          >
            →
          </button>
        </div>
        <Field label="Search zones">
          <input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Name or zone ID"
          />
        </Field>
        <Field label="Borough">
          <select value={borough} onChange={(e) => setBorough(e.target.value)}>
            <option value="">All boroughs</option>
            {[...new Set(zones.map((z) => z.borough))].map((b) => (
              <option key={b}>{b}</option>
            ))}
          </select>
        </Field>
      </form>
      <div className="atlas-grid">
        <section className="panel map-panel">
          <Section eyebrow="OBSERVED FULFILLED PICKUPS" title="An hour across the city">
            <span className="tag">{displayedHour}</span>
          </Section>
          <p className="local-time">New York · {localLabel(displayedHour)}</p>
          {mapData.loading && mapData.data && (
            <p className="form-issue" role="status">
              Loading selected hour; previous map is stale and remains labelled with its original
              UTC hour.
            </p>
          )}
          <Status
            state={mapData.data && mapData.loading ? { ...mapData, loading: false } : mapData}
          >
            {mapData.data && (
              <>
                {ready(catalog, 'geometry') ? (
                  <Status state={geo}>
                    {geo.data && (
                      <Suspense fallback={<Empty>Loading local renderer…</Empty>}>
                        <GeoMap
                          geometry={geo.data}
                          values={rows.map((r) => ({
                            zone: r.zone_id,
                            value: r.pickup_count,
                            reason: explain(r.availability_reason),
                          }))}
                          visible={visible.map((z) => z.zone_id)}
                          selected={selection.zone}
                          onSelect={(id) => select({ ...selection, zone: id })}
                        />
                      </Suspense>
                    )}
                  </Status>
                ) : (
                  <Empty>
                    Verified boundary geometry is unavailable. Use the complete zone list and data
                    table.
                  </Empty>
                )}
                <Legend />
              </>
            )}
          </Status>
          <div className="map-summary">
            <span>
              {filtered.filter((r) => r.target_available).length}/{visible.length} displayed zones
              observed
            </span>
            <span>Unavailable ≠ zero · fixed shared scale</span>
          </div>
        </section>
        <aside className="panel zone-inspector">
          <Section eyebrow={`ZONE ${selection.zone}`} title={zone?.zone_name ?? 'Select a zone'} />
          <p className="zone-borough">
            {zone?.borough} / {zone?.service_zone}
          </p>
          <div className="selected-value">
            {format(selected?.pickup_count, 0)}
            <span>recorded pickups / hour</span>
          </div>
          <p className="availability">
            {mapData.loading && mapData.data && 'Previous hour · '}
            {selected
              ? selected.target_available
                ? 'Observed · available'
                : `Unavailable · ${explain(selected.availability_reason)}`
              : 'Observation not loaded'}
          </p>
          <div className="zone-list-heading">
            <h3>Mapped zones</h3>
            <span>{visible.length}</span>
          </div>
          <div className="zone-list" role="group" aria-label="Select a mapped zone">
            {visible.map((z) => (
              <button
                key={z.zone_id}
                aria-pressed={z.zone_id === selection.zone}
                onClick={() => select({ ...selection, zone: z.zone_id })}
              >
                <span
                  className="zone-dot"
                  style={{
                    background: color(rows.find((r) => r.zone_id === z.zone_id)?.pickup_count),
                  }}
                />
                <span>
                  {z.zone_name}
                  <small>
                    {z.borough} · {z.zone_id}
                  </small>
                </span>
                <b>{format(rows.find((r) => r.zone_id === z.zone_id)?.pickup_count, 0)}</b>
              </button>
            ))}
            {!visible.length && <Empty>No zones match these filters.</Empty>}
          </div>
        </aside>
      </div>
      <section className="panel series-panel">
        <Section
          eyebrow="SELECTED ZONE HISTORY"
          title={`${zone?.zone_name ?? selection.zone} · observed pickups`}
        >
          <Field label="History resolution">
            <select
              value={aggregation}
              onChange={(e) => setAggregation(e.target.value as typeof aggregation)}
            >
              <option value="hour">Hourly · last 48 hours</option>
              <option value="day">Daily · preceding 28 days</option>
              <option value="month">Monthly · preceding 12 months</option>
            </select>
          </Field>
        </Section>
        <p className="local-time">
          UTC chart keys · calendar buckets use New York midnight boundaries. Gaps remain
          unavailable.
        </p>
        <Status state={series}>
          <span />
        </Status>
        {chartReady && (
          <div hidden={series.loading || !!series.error || !chartRows.length}>
            <Suspense fallback={<Empty>Loading analytical renderer…</Empty>}>
              <TimeChart
                option={chartOption}
                label="Selected-zone observed pickups. Missing intervals are gaps; exact values are in the table."
              />
            </Suspense>
          </div>
        )}
        {!series.loading && !series.error && !chartRows.length && (
          <Empty>No completed history buckets precede this selection.</Empty>
        )}
        <details>
          <summary>Accessible history table and availability</summary>
          <div
            className="table-scroll"
            tabIndex={0}
            role="region"
            aria-label="Scrollable data table"
          >
            <table>
              <caption>Observed values; incomplete totals remain unavailable</caption>
              <thead>
                <tr>
                  <th>UTC start</th>
                  <th>New York / bucket</th>
                  <th>Pickups</th>
                  <th>Availability</th>
                </tr>
              </thead>
              <tbody>
                {chartRows.map((r) => (
                  <tr key={r.interval_start_utc}>
                    <td>{r.interval_start_utc}</td>
                    <td>{'timestamp_local' in r ? r.timestamp_local : r.local_bucket}</td>
                    <td>{format(r.pickup_count, 0)}</td>
                    <td>
                      {r.target_available ? 'Available' : explain(r.availability_reason)}
                      {!r.target_available && (
                        <small>Code: {r.availability_reason ?? 'not recorded'}</small>
                      )}
                      {'available_hours' in r &&
                        ` · ${r.available_hours}/${r.expected_hours} hours; partial subtotal ${format(r.available_pickup_sum, 0)}`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </section>
      <details className="panel">
        <summary>All displayed zones · accessible map data</summary>
        <div className="table-scroll" tabIndex={0} role="region" aria-label="Scrollable data table">
          <table>
            <caption>Recorded fulfilled pickups for {selection.hour}</caption>
            <thead>
              <tr>
                <th>Zone</th>
                <th>Borough</th>
                <th>Pickups</th>
                <th>Availability</th>
              </tr>
            </thead>
            <tbody>
              {visible.map((z) => {
                const r = rows.find((x) => x.zone_id === z.zone_id);
                return (
                  <tr key={z.zone_id}>
                    <td>
                      <button
                        className="table-link"
                        onClick={() => select({ ...selection, zone: z.zone_id })}
                      >
                        {z.zone_id} · {z.zone_name}
                      </button>
                    </td>
                    <td>{z.borough}</td>
                    <td>{format(r?.pickup_count, 0)}</td>
                    <td>
                      {r
                        ? r.target_available
                          ? 'Available'
                          : explain(r.availability_reason)
                        : 'Not loaded'}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </details>
    </>
  );
}
