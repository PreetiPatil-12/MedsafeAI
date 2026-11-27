import React, { useState } from "react";
import Layout from "../components/Layout";
import Results from "../components/Results";
import api, { errorMessage } from "../api/api";

export default function Checker() {
  const [input, setInput] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    const drugs = input.split(/[,\n]/).map((s) => s.trim()).filter(Boolean);
    if (drugs.length < 2) return setError("Enter at least two medicines, separated by commas.");
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/api/interactions/check", { drugs });
      setResult(res.data);
    } catch (err) {
      setError(errorMessage(err, "Check failed"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout title="Interaction checker">
      <form onSubmit={submit} className="card space-y-3">
        <label className="block text-sm font-medium">Medicine names (generic or brand), separated by commas</label>
        <textarea
          className="input h-24"
          placeholder="e.g. Ecosprin, Warfarin, Dolo 650"
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button className="btn" disabled={loading}>{loading ? "Checking..." : "Check interactions"}</button>
      </form>
      {result && <Results data={result} unrecognized={result.unrecognized} showText={false} />}
    </Layout>
  );
}
