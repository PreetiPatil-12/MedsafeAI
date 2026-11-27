import React from "react";

const STYLES = {
  safe: ["bg-green-100 text-green-800", "No interactions found"],
  warning: ["bg-yellow-100 text-yellow-800", "Check with a pharmacist"],
  danger: ["bg-red-100 text-red-800", "Serious interaction"],
};

export default function StatusBadge({ status }) {
  const [cls, label] = STYLES[status] || STYLES.safe;
  return <span className={`px-2 py-1 rounded-full text-xs font-semibold ${cls}`}>{label}</span>;
}
