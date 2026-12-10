import { explain } from '../state/presentation';
import { useEffect, useRef, useState } from 'react';
import * as maplibregl from 'maplibre-gl';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';
import type { Geometry } from '../api/client';
import { color } from '../state/explore';
import { format } from '../state/time';

maplibregl.setWorkerUrl(workerUrl);

export type MapValue = { zone: number; value: number | null; reason: string | null };
export default function GeoMap({
  geometry,
  values,
  visible,
  selected,
  onSelect,
  unitLabel = 'pickups',
  signed = false,
}: {
  geometry: Geometry;
  values: MapValue[];
  visible: number[];
  selected: number;
  onSelect: (id: number) => void;
  unitLabel?: string;
  signed?: boolean;
}) {
  const container = useRef<HTMLDivElement>(null),
    map = useRef<maplibregl.Map | null>(null);
  const callback = useRef(onSelect);
  callback.current = onSelect;
  const [loaded, setLoaded] = useState(false),
    [error, setError] = useState(''),
    [hover, setHover] = useState<number>();
  useEffect(() => {
    if (!container.current) return;
    let m: maplibregl.Map;
    try {
      m = new maplibregl.Map({
        container: container.current,
        style: {
          version: 8,
          sources: {},
          layers: [
            { id: 'background', type: 'background', paint: { 'background-color': '#0c1820' } },
          ],
        },
        center: [-73.96, 40.72],
        zoom: 9.5,
        attributionControl: false,
        canvasContextAttributes: { preserveDrawingBuffer: true },
      });
    } catch {
      setError('WebGL is unavailable. Use the complete zone list and table below.');
      return;
    }
    map.current = m;
    let extent: maplibregl.LngLatBounds | undefined;
    m.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
    m.on('load', () => {
      m.addSource('zones', { type: 'geojson', data: geometry });
      m.addLayer({
        id: 'zone-fill',
        type: 'fill',
        source: 'zones',
        paint: {
          'fill-color': ['coalesce', ['feature-state', 'color'], '#677987'],
          'fill-opacity': ['case', ['boolean', ['feature-state', 'visible'], true], 0.96, 0.12],
        },
      });
      m.addLayer({
        id: 'zone-lines',
        type: 'line',
        source: 'zones',
        paint: {
          'line-color': [
            'case',
            ['boolean', ['feature-state', 'selected'], false],
            '#ffc979',
            '#172c37',
          ],
          'line-width': ['case', ['boolean', ['feature-state', 'selected'], false], 2.5, 0.5],
        },
      });
      const bounds = new maplibregl.LngLatBounds();
      function extend(v: unknown): void {
        if (!Array.isArray(v)) return;
        if (typeof v[0] === 'number' && typeof v[1] === 'number') bounds.extend([v[0], v[1]]);
        else v.forEach(extend);
      }
      geometry.features.forEach((f) => extend(f.geometry.coordinates));
      extent = bounds;
      m.fitBounds(bounds, { padding: 28, duration: 0 });
      setLoaded(true);
    });
    m.on('click', 'zone-fill', (event) => {
      const id = Number(event.features?.[0]?.id);
      if (id >= 1 && id <= 263) callback.current(id);
    });
    m.on('mousemove', 'zone-fill', (event) => {
      setHover(Number(event.features?.[0]?.id));
      m.getCanvas().style.cursor = 'pointer';
    });
    m.on('mouseleave', 'zone-fill', () => {
      setHover(undefined);
      m.getCanvas().style.cursor = '';
    });
    m.on('error', () =>
      setError('Map rendering encountered an error. Zone data remains available in the table.'),
    );
    const observer = new ResizeObserver(() => {
      m.resize();
      if (extent) m.fitBounds(extent, { padding: 24, duration: 0 });
    });
    observer.observe(container.current);
    return () => {
      observer.disconnect();
      m.remove();
      map.current = null;
    };
  }, [geometry]);
  useEffect(() => {
    if (!loaded || !map.current) return;
    const byId = new Map(values.map((v) => [v.zone, v]));
    geometry.features.forEach((f) =>
      map.current?.setFeatureState(
        { source: 'zones', id: Number(f.id) },
        {
          color: signed
            ? (byId.get(Number(f.id))?.value ?? 0) < 0
              ? '#e5b878'
              : (byId.get(Number(f.id))?.value ?? 0) > 0
                ? '#80dbbf'
                : '#677987'
            : color(byId.get(Number(f.id))?.value),
          visible: visible.includes(Number(f.id)),
          selected: f.id === selected,
        },
      ),
    );
  }, [loaded, geometry, values, visible, selected, signed]);
  const hovered = values.find((v) => v.zone === hover),
    name = geometry.features.find((f) => f.id === hover)?.properties.zone_name;
  return (
    <div
      className="map-frame"
      data-render-state={loaded ? 'ready' : 'loading'}
      data-zone-count={geometry.features.length}
    >
      <div
        ref={container}
        className="map-canvas"
        aria-label="Taxi-zone choropleth. Use the zone list for keyboard selection."
      />
      {error && (
        <div className="map-callout" role="status">
          {error}
        </div>
      )}
      {name && (
        <div className="map-hover">
          {name}
          <strong>
            {format(hovered?.value)} {unitLabel}
          </strong>
          {hovered?.reason && <small>{explain(hovered.reason)}</small>}
        </div>
      )}
      <div className="map-attribution">
        {geometry.attribution} · {geometry.geometry_version} · no street basemap
      </div>
    </div>
  );
}
