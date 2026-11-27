import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import api from "../api/api";

export default function Dashboard() {
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [recent, setRecent] = useState([]);
  const name = localStorage.getItem("name");

  useEffect(() => {
    api.get("/api/prescription/stats").then((r) => setStats(r.data)).catch(() => {});
    api.get("/api/prescription/history").then((r) => setRecent(r.data.slice(0, 5))).catch(() => {});
  }, []);

  const cards = [
    ["Prescriptions", stats?.prescriptions],
    ["Unique medicines", stats?.medicines],
    ["With warnings", stats?.warnings],
  ];

  return (
    <Layout title={name ? `Welcome, ${name}` : "Dashboard"}>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
        {cards.map(([label, value]) => (
          <div key={label} className="card">
            <p className="text-3xl font-bold">{value ?? "–"}</p>
            <p className="text-sm text-gray-500">{label}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
        <button onClick={() => navigate("/upload")} className="card text-left hover:shadow-lg transition">
          <h2 className="font-semibold">Upload a prescription</h2>
          <p className="text-sm text-gray-500 mt-1">Extract medicines and check interactions.</p>
        </button>
        <button onClick={() => navigate("/checker")} className="card text-left hover:shadow-lg transition">
          <h2 className="font-semibold">Check medicines manually</h2>
          <p className="text-sm text-gray-500 mt-1">Type medicine names to see if they interact.</p>
        </button>
      </div>

      <div className="card">
        <h2 className="font-semibold mb-3">Recent prescriptions</h2>
        {recent.length === 0 ? (
          <p className="text-sm text-gray-500">Nothing yet – upload your first prescription.</p>
        ) : (
          <ul className="divide-y">
            {recent.map((p) => (
              <li key={p.id} className="py-2 flex items-center justify-between gap-3">
                <div>
                  <p className="text-sm font-medium">{p.filename}</p>
                  <p className="text-xs text-gray-500">{new Date(p.created_at).toLocaleString()}</p>
                </div>
                <StatusBadge status={p.status} />
              </li>
            ))}
          </ul>
        )}
      </div>
    </Layout>
  );
}
