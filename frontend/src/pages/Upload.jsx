import React, { useEffect, useState } from "react";
import Layout from "../components/Layout";
import Results from "../components/Results";
import api, { errorMessage } from "../api/api";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!file) return setPreview(null);
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const submit = async () => {
    if (!file) return setError("Select an image first");
    setError("");
    setData(null);
    setLoading(true);
    try {
      const form = new FormData();
      form.append("file", file);
      const res = await api.post("/api/prescription/upload", form);
      setData(res.data);
    } catch (err) {
      setError(errorMessage(err, "Upload failed"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout title="Upload prescription">
      <div className="card space-y-4">
        <input
          type="file"
          accept="image/png,image/jpeg,image/webp,image/bmp,image/gif"
          className="input"
          onChange={(e) => { setFile(e.target.files[0] || null); setData(null); setError(""); }}
        />
        {preview && <img src={preview} alt="Prescription preview" className="max-h-64 rounded border" />}
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button className="btn" onClick={submit} disabled={loading}>
          {loading ? "Analysing (this can take a few seconds)..." : "Upload & analyse"}
        </button>
        <p className="text-xs text-gray-500">
          The prescription is saved to your history. Clear, well-lit photos give the best results.
        </p>
      </div>
      {data && <Results data={data} />}
    </Layout>
  );
}
