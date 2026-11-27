import React, { useCallback, useEffect, useState } from "react";
import Layout from "../components/Layout";
import Results from "../components/Results";
import StatusBadge from "../components/StatusBadge";
import api, { errorMessage } from "../api/api";

function PrescriptionImage({ id }) {
  const [src, setSrc] = useState(null);

  useEffect(() => {
    let url;
    api.get(`/api/prescription/${id}/image`, { responseType: "blob" })
      .then((r) => { url = URL.createObjectURL(r.data); setSrc(url); })
      .catch(() => {});
    return () => url && URL.revokeObjectURL(url);
  }, [id]);

  return src ? <img src={src} alt="Prescription" className="max-h-64 rounded border mt-3" /> : null;
}

export default function History() {
  const [items, setItems] = useState(null);
  const [openId, setOpenId] = useState(null);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    api.get("/api/prescription/history")
      .then((r) => setItems(r.data))
      .catch((e) => setError(errorMessage(e, "Could not load history")));
  }, []);

  useEffect(load, [load]);

  const remove = async (item) => {
    if (!window.confirm(`Delete "${item.filename}"? This cannot be undone.`)) return;
    try {
      await api.delete(`/api/prescription/${item.id}`);
      setItems((prev) => prev.filter((p) => p.id !== item.id));
    } catch (e) {
      setError(errorMessage(e, "Delete failed"));
    }
  };

  return (
    <Layout title="Prescription history">
      {error && <p className="text-sm text-red-600 mb-3">{error}</p>}
      {items === null && !error && <p className="text-gray-500">Loading...</p>}
      {items?.length === 0 && <p className="text-gray-500">No prescriptions saved yet.</p>}

      <div className="space-y-3">
        {items?.map((p) => (
          <div key={p.id} className="card">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-semibold">{p.filename}</p>
                <p className="text-xs text-gray-500">{new Date(p.created_at).toLocaleString()}</p>
              </div>
              <StatusBadge status={p.status} />
            </div>
            <p className="text-sm mt-2">
              <b>Medicines:</b>{" "}
              {p.drugs.length ? p.drugs.map((d) => d.name).join(", ") : "none identified"}
            </p>
            <div className="mt-3 flex gap-3 text-sm">
              <button className="text-blue-600" onClick={() => setOpenId(openId === p.id ? null : p.id)}>
                {openId === p.id ? "Hide details" : "View details"}
              </button>
              <button className="text-red-600" onClick={() => remove(p)}>Delete</button>
            </div>
            {openId === p.id && (
              <>
                <PrescriptionImage id={p.id} />
                <Results data={p} />
              </>
            )}
          </div>
        ))}
      </div>
    </Layout>
  );
}
