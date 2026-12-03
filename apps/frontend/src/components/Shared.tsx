import type { ReactNode } from 'react';
import { ApiError } from '../api/client';
import type { Load } from '../state/load';

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}
export function Status<T>({ state, children }: { state: Load<T>; children: ReactNode }) {
  if (state.loading)
    return (
      <div className="loading" role="status">
        <span className="skeleton" />
        Loading verified local data…
      </div>
    );
  if (state.error)
    return (
      <div className="notice error" role="alert">
        <strong>
          {state.error instanceof ApiError && state.error.status === 503
            ? 'Capability unavailable'
            : 'Unable to load this selection'}
        </strong>
        <p>{state.error.message}</p>
        {state.error instanceof ApiError && state.error.requestId && (
          <small>Request {state.error.requestId}</small>
        )}
      </div>
    );
  return <>{children}</>;
}
export function Empty({ children }: { children: ReactNode }) {
  return <div className="notice">{children}</div>;
}
export function Section({
  eyebrow,
  title,
  children,
}: {
  eyebrow: string;
  title: string;
  children?: ReactNode;
}) {
  return (
    <header className="section-heading">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h2>{title}</h2>
      </div>
      {children}
    </header>
  );
}
