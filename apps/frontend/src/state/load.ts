import { useEffect, useRef, useState } from 'react';

/** Abort is advisory; generation identity also excludes responses already completing. */
export class LatestRequest {
  private generation = 0;
  private controller: AbortController | undefined;
  start() {
    this.controller?.abort();
    const generation = ++this.generation;
    const controller = new AbortController();
    this.controller = controller;
    return {
      signal: controller.signal,
      current: () => generation === this.generation && !controller.signal.aborted,
    };
  }
  cancel() {
    this.controller?.abort();
    this.generation++;
  }
}
export type Load<T> = { data: T | undefined; loading: boolean; error: Error | undefined };
export function useLoad<T>(
  loader: (signal: AbortSignal) => Promise<T>,
  key: string,
  enabled = true,
  retainWhileLoading = false,
): Load<T> {
  const latest = useRef(new LatestRequest());
  const [state, set] = useState<Load<T>>({ data: undefined, loading: false, error: undefined });
  useEffect(() => {
    if (!enabled) {
      set({ data: undefined, loading: false, error: undefined });
      return;
    }
    const task = latest.current.start();
    set((previous) => ({
      data: retainWhileLoading ? previous.data : undefined,
      loading: true,
      error: undefined,
    }));
    void loader(task.signal).then(
      (data) => {
        if (task.current()) set({ data, loading: false, error: undefined });
      },
      (error) => {
        if (task.current())
          set({
            data: undefined,
            loading: false,
            error: error instanceof Error ? error : new Error('Request failed'),
          });
      },
    );
    return () => latest.current.cancel();
    // The explicit key is the complete selection identity; callers supply all inputs.
  }, [key, enabled]);
  return state;
}
