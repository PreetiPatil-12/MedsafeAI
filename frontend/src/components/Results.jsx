import React from "react";
import StatusBadge from "./StatusBadge";

const SEVERITY = {
  Major: "bg-red-50 border-red-500 text-red-700",
  Moderate: "bg-yellow-50 border-yellow-500 text-yellow-700",
  Minor: "bg-blue-50 border-blue-400 text-blue-700",
};

const cap = (s) => (s ? s.charAt(0).toUpperCase() + s.slice(1) : s);

export default function Results({ data, unrecognized = [], showText = true }) {
  const { text, drugs = [], interactions = [], status } = data;

  return (
    <div className="space-y-4 mt-6">
      <div className="flex items-center gap-3">
        <h2 className="text-lg font-bold">Result</h2>
        <StatusBadge status={status} />
      </div>

      {showText && text && (
        <div className="card">
          <h3 className="font-semibold mb-2">Extracted text</h3>
          <pre className="text-sm text-gray-600 whitespace-pre-wrap font-sans max-h-48 overflow-auto">{text}</pre>
        </div>
      )}

      <div className="card">
        <h3 className="font-semibold mb-2">Identified medicines</h3>
        {drugs.length === 0 ? (
          <p className="text-sm text-gray-500">No known medicines were identified.</p>
        ) : (
          <div className="flex flex-wrap gap-2">
            {drugs.map((d) => (
              <span
                key={d.name}
                title={d.matched_text ? `Matched from "${d.matched_text}"` : undefined}
                className={`px-3 py-1 rounded-full text-sm ${
                  d.confidence >= 90 ? "bg-blue-100 text-blue-800" : "bg-orange-100 text-orange-800"
                }`}
              >
                {cap(d.name)}
                {d.dose ? ` ${d.dose}` : ""} · {d.confidence}%
                {d.confidence < 90 ? " (verify)" : ""}
              </span>
            ))}
          </div>
        )}
        {unrecognized.length > 0 && (
          <p className="text-sm text-orange-700 mt-3">
            Not recognised: {unrecognized.join(", ")}
          </p>
        )}
      </div>

      <div className="card">
        <h3 className="font-semibold mb-3">Interactions</h3>
        {interactions.length === 0 ? (
          <p className="text-sm text-green-700">
            No interactions found in our reference list. This does not guarantee safety.
          </p>
        ) : (
          <div className="space-y-3">
            {interactions.map((i, idx) => (
              <div key={idx} className={`border-l-4 rounded p-3 ${SEVERITY[i.severity] || SEVERITY.Minor}`}>
                <p className="font-semibold">
                  {cap(i.drug1)} + {cap(i.drug2)} <span className="text-xs font-normal">({i.severity})</span>
                </p>
                <p className="text-sm text-gray-700 mt-1">{i.message}</p>
                {i.common_effects?.length > 0 && (
                  <p className="text-xs text-gray-600 mt-1">Shared effects: {i.common_effects.join(", ")}</p>
                )}
                <p className="text-sm mt-1 font-medium text-gray-800">{i.suggestion}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
