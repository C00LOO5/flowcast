import { useEffect, useRef } from 'react';
import { provenance } from '../api/client';
import { useLoad } from '../state/load';
import { Status } from './Shared';

export function Provenance({
  id,
  close,
  open,
}: {
  id: string;
  close: () => void;
  open: (id: string) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const data = useLoad((signal) => provenance(id, signal), id);
  useEffect(() => {
    dialog.current?.showModal();
    return () => dialog.current?.close();
  }, []);
  return (
    <dialog
      ref={dialog}
      className="provenance-dialog"
      aria-labelledby="provenance-heading"
      onCancel={close}
    >
      <header>
        <div>
          <span className="eyebrow">VERIFIED ARTIFACT IDENTITY</span>
          <h2 id="provenance-heading">Provenance</h2>
        </div>
        <button className="secondary" onClick={close} autoFocus>
          Close
        </button>
      </header>
      <p className="identity">{id}</p>
      <Status state={data}>
        {data.data && (
          <>
            <dl>
              {Object.entries(data.data.data)
                .filter(([k]) => k !== 'parent_ids')
                .map(([key, value]) => (
                  <div key={key}>
                    <dt>{key.replaceAll('_', ' ')}</dt>
                    <dd>
                      {typeof value === 'object' ? (
                        <pre>{JSON.stringify(value, null, 2)}</pre>
                      ) : (
                        String(value)
                      )}
                    </dd>
                  </div>
                ))}
            </dl>
            {Array.isArray(data.data.data.parent_ids) && (
              <div className="provenance-parents">
                <h3>Verified dependencies</h3>
                {data.data.data.parent_ids.map(
                  (id) =>
                    typeof id === 'string' && (
                      <button className="table-link" key={id} onClick={() => open(id)}>
                        {id}
                      </button>
                    ),
                )}
              </div>
            )}
          </>
        )}
      </Status>
    </dialog>
  );
}
