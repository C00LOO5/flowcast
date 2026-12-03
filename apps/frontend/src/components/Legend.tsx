import { COLORS, MISSING } from '../state/explore';
export function Legend() {
  return (
    <div className="legend" aria-label="Fixed pickup color scale">
      <span className="legend-title">PICKUPS / ZONE / HOUR</span>
      {['0', '>0–<10', '10–<50', '50–<100', '100–<250', '250–<500', '500+'].map((v, i) => (
        <span key={v}>
          <i style={{ background: COLORS[i] }} />
          {v}
        </span>
      ))}
      <span>
        <i style={{ background: MISSING }} />
        Unavailable
      </span>
      <span className="filtered-key">Faded = filtered out</span>
    </div>
  );
}
