"use client";

import { useState } from "react";
import FacultyTable from "./FacultyTable";
import DataImport from "@/components/DataImport";

export default function AdminInputDataPage() {
  const [showImport, setShowImport] = useState(false);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-semibold">Input Data</h2>
        <button
          onClick={() => setShowImport(!showImport)}
          className="btn-secondary text-sm"
        >
          {showImport ? "Switch to Manual Entry" : "Bulk Import via CSV/Excel"}
        </button>
      </div>

      {showImport ? (
        <div className="card">
          <div className="card-header">Import Faculty</div>
          <div className="card-content">
            <DataImport
              type="faculty"
              onSuccess={() => {
                // Optional: switch back to list view
                // setShowImport(false);
              }}
            />
          </div>
        </div>
      ) : (
        <div className="card">
          <div className="card-header">Faculty</div>
          <div className="card-content">
            <FacultyTable />
          </div>
        </div>
      )}
    </div>
  );
}
