import React, { useEffect, useState } from "react";
import Layout from "../components/Layout";
import api, { errorMessage } from "../api/api";

export default function Profile() {
  const [form, setForm] = useState(null);
  const [msg, setMsg] = useState({ type: "", text: "" });
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api.get("/api/user/profile")
      .then((r) => setForm({ ...r.data, age: r.data.age ?? "" }))
      .catch((e) => setMsg({ type: "error", text: errorMessage(e, "Failed to load profile") }));
  }, []);

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMsg({ type: "", text: "" });
    try {
      const res = await api.put("/api/user/profile", {
        name: form.name, age: form.age, allergies: form.allergies, conditions: form.conditions,
      });
      localStorage.setItem("name", res.data.name || "");
      setMsg({ type: "ok", text: "Profile saved" });
    } catch (err) {
      setMsg({ type: "error", text: errorMessage(err, "Save failed") });
    } finally {
      setSaving(false);
    }
  };

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  return (
    <Layout title="Profile">
      {!form ? (
        <p className="text-gray-500">{msg.text || "Loading..."}</p>
      ) : (
        <form onSubmit={save} className="card max-w-lg space-y-3">
          <div>
            <label className="text-sm font-medium">Name</label>
            <input className="input" value={form.name} onChange={set("name")} required />
          </div>
          <div>
            <label className="text-sm font-medium">Email</label>
            <input className="input bg-gray-100" value={form.email} disabled />
          </div>
          <div>
            <label className="text-sm font-medium">Age</label>
            <input className="input" type="number" min="1" max="129" value={form.age} onChange={set("age")} />
          </div>
          <div>
            <label className="text-sm font-medium">Allergies</label>
            <textarea className="input" value={form.allergies} onChange={set("allergies")} />
          </div>
          <div>
            <label className="text-sm font-medium">Medical conditions</label>
            <textarea className="input" value={form.conditions} onChange={set("conditions")} />
          </div>
          {msg.text && (
            <p className={`text-sm ${msg.type === "ok" ? "text-green-700" : "text-red-600"}`}>{msg.text}</p>
          )}
          <button className="btn" disabled={saving}>{saving ? "Saving..." : "Save profile"}</button>
        </form>
      )}
    </Layout>
  );
}
