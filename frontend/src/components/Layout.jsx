import React from "react";
import Sidebar from "./Sidebar";

export default function Layout({ title, children }) {
  return (
    <div className="flex flex-col md:flex-row min-h-screen">
      <Sidebar />
      <main className="flex-1 p-4 md:p-8 max-w-5xl">
        {title && <h1 className="text-2xl font-bold mb-6">{title}</h1>}
        {children}
        <p className="mt-10 text-xs text-gray-500">
          MedSafe AI is an educational project and does not provide medical advice. Always
          confirm medicines and interactions with a doctor or pharmacist.
        </p>
      </main>
    </div>
  );
}
