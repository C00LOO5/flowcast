import { useEffect, useRef } from 'react';
import { init, use } from 'echarts/core';
import { LineChart, ScatterChart, BarChart } from 'echarts/charts';
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  AriaComponent,
  MarkLineComponent,
} from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import type { EChartsCoreOption } from 'echarts/core';

use([
  BarChart,
  LineChart,
  ScatterChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  AriaComponent,
  MarkLineComponent,
  CanvasRenderer,
]);
export default function TimeChart({ option, label }: { option: EChartsCoreOption; label: string }) {
  const target = useRef<HTMLDivElement>(null);
  const chart = useRef<ReturnType<typeof init> | null>(null);
  useEffect(() => {
    if (!target.current) return;
    const instance = init(target.current, undefined, { renderer: 'canvas' });
    chart.current = instance;
    const observer = new ResizeObserver(() => instance.resize());
    observer.observe(target.current);
    return () => {
      observer.disconnect();
      instance.dispose();
      chart.current = null;
    };
  }, []);
  useEffect(() => {
    chart.current?.setOption(
      {
        useUTC: true,
        backgroundColor: 'transparent',
        textStyle: { fontFamily: 'system-ui', color: '#c5d5de', fontSize: 13 },
        aria: { enabled: true },
        grid: { left: 62, right: 24, top: 52, bottom: 58 },
        ...option,
      },
      true,
    );
  }, [option]);
  return <div ref={target} className="time-chart" role="img" aria-label={label} />;
}
