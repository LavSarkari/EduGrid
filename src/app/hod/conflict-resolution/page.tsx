"use client";

import { useState, useEffect } from "react";
import { conflictsAPI } from "@/lib/api";

export default function HoDConflictResolution() {
  const [conflicts, setConflicts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadConflicts();
  }, []);

  const loadConflicts = async () => {
    try {
      const data = await conflictsAPI.getAll();
      setConflicts(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("Failed to load conflicts:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleResolve = async (conflictId: number) => {
    try {
      await conflictsAPI.resolve(conflictId);
      await loadConflicts(); // Reload conflicts
    } catch (err: any) {
      alert(err.message || "Failed to resolve conflict");
    }
  };

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Conflict Resolution</h2>
      <div className="text-sm text-muted">
        Some conflicts were detected during timetable generation, possibly due to overlapping classes,
        unavailable teachers, or room capacity limits.
      </div>

      {conflicts.length > 0 ? (
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-3">
            {conflicts.map((conflict) => (
              <div key={conflict.id} className="card">
                <div className="card-content space-y-1">
                  <div className="font-medium">{conflict.description || conflict.conflict_type}</div>
                  <div className="text-sm text-muted">
                    <div>Batch: {conflict.batch_code || conflict.batch?.code || "N/A"}</div>
                    <div>Day: {conflict.day || "N/A"}, Period: {conflict.period || "N/A"}</div>
                    {conflict.suggested_solution && (
                      <div className="mt-2">Suggested: {conflict.suggested_solution}</div>
                    )}
                  </div>
                  <div className="flex gap-2 pt-2">
                    <button
                      className="btn-secondary"
                      onClick={() => handleResolve(conflict.id)}
                    >
                      Mark as Resolved
                    </button>
                    <button className="btn-primary">View Details</button>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="space-y-3">
            <div className="card p-4 text-sm">
              <h3 className="font-semibold mb-2">Conflict Statistics</h3>
              <div className="space-y-1 text-muted">
                <div>Total Conflicts: {conflicts.length}</div>
                <div>Resolved: {conflicts.filter((c) => c.is_resolved).length}</div>
                <div>Pending: {conflicts.filter((c) => !c.is_resolved).length}</div>
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="card p-8 text-center text-muted">
          No conflicts detected. All timetables are conflict-free!
        </div>
      )}
    </div>
  );
}

