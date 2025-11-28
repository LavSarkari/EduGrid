"use client";

import { useState, useEffect } from "react";
import { facultyAPI, batchesAPI, roomsAPI } from "@/lib/api";
import FacultyTable from "@/app/admin/input-data/FacultyTable";

import DataImport from "@/components/DataImport";

export default function HoDInputDataPage() {
  const [activeTab, setActiveTab] = useState<"faculty" | "batches" | "rooms">("faculty");
  const [batches, setBatches] = useState<any[]>([]);
  const [rooms, setRooms] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showImport, setShowImport] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [batchesData, roomsData] = await Promise.all([
        batchesAPI.getAll().catch(() => []),
        roomsAPI.getAll().catch(() => []),
      ]);
      setBatches(Array.isArray(batchesData) ? batchesData : []);
      setRooms(Array.isArray(roomsData) ? roomsData : []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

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

      {/* Tabs */}
      <div className="flex gap-2 border-b border-border">
        <button
          onClick={() => setActiveTab("faculty")}
          className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeTab === "faculty"
              ? "border-primary text-primary"
              : "border-transparent text-muted hover:text-black"
            }`}
        >
          Faculty
        </button>
        <button
          onClick={() => setActiveTab("batches")}
          className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeTab === "batches"
              ? "border-primary text-primary"
              : "border-transparent text-muted hover:text-black"
            }`}
        >
          Batches
        </button>
        <button
          onClick={() => setActiveTab("rooms")}
          className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeTab === "rooms"
              ? "border-primary text-primary"
              : "border-transparent text-muted hover:text-black"
            }`}
        >
          Rooms
        </button>
      </div>

      {/* Import View */}
      {showImport && (
        <div className="card">
          <div className="card-header">
            Import {activeTab.charAt(0).toUpperCase() + activeTab.slice(1)}
          </div>
          <div className="card-content">
            <DataImport
              type={activeTab}
              onSuccess={() => {
                loadData();
                // Optional: switch back to list view or stay in import
                // setShowImport(false); 
              }}
            />
          </div>
        </div>
      )}

      {/* Manual/List View */}
      {!showImport && (
        <>
          {activeTab === "faculty" && (
            <div className="card">
              <div className="card-header">Faculty</div>
              <div className="card-content">
                <FacultyTable />
              </div>
            </div>
          )}

          {activeTab === "batches" && (
            <div className="card">
              <div className="card-header">Batches</div>
              <div className="card-content">
                {loading ? (
                  <div className="text-center py-8 text-muted">Loading batches...</div>
                ) : batches.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="text-left text-muted">
                        <tr className="border-b border-border">
                          <th className="py-2 pr-4">Code</th>
                          <th className="py-2 pr-4">Program</th>
                          <th className="py-2 pr-4">Year</th>
                          <th className="py-2 pr-4">Section</th>
                          <th className="py-2 pr-4">Students</th>
                        </tr>
                      </thead>
                      <tbody>
                        {batches.map((b) => (
                          <tr key={b.id} className="border-b border-border last:border-0">
                            <td className="py-2 pr-4">{b.code}</td>
                            <td className="py-2 pr-4">{b.program}</td>
                            <td className="py-2 pr-4">Year {b.year}</td>
                            <td className="py-2 pr-4">{b.section}</td>
                            <td className="py-2 pr-4">{b.student_count || 0}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="text-muted text-center py-8">No batches found</p>
                )}
              </div>
            </div>
          )}

          {activeTab === "rooms" && (
            <div className="card">
              <div className="card-header">Rooms</div>
              <div className="card-content">
                {loading ? (
                  <div className="text-center py-8 text-muted">Loading rooms...</div>
                ) : rooms.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="text-left text-muted">
                        <tr className="border-b border-border">
                          <th className="py-2 pr-4">Code</th>
                          <th className="py-2 pr-4">Capacity</th>
                          <th className="py-2 pr-4">Type</th>
                          <th className="py-2 pr-4">Shared</th>
                        </tr>
                      </thead>
                      <tbody>
                        {rooms.map((r) => (
                          <tr key={r.id} className="border-b border-border last:border-0">
                            <td className="py-2 pr-4">{r.code}</td>
                            <td className="py-2 pr-4">{r.capacity}</td>
                            <td className="py-2 pr-4">{r.room_type || "Lecture"}</td>
                            <td className="py-2 pr-4">{r.is_shared ? "Yes" : "No"}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="text-muted text-center py-8">No rooms found</p>
                )}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

