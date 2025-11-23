"use client";

import { useState, useEffect } from "react";
import { facultyAPI } from "@/lib/api";

interface Faculty {
  id: number;
  faculty_id: string;
  name: string;
  subject: string;
  email?: string;
}

export default function FacultyTable() {
  const [faculty, setFaculty] = useState<Faculty[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState<{ [key: number]: Partial<Faculty> }>({});

  useEffect(() => {
    loadFaculty();
  }, []);

  const loadFaculty = async () => {
    try {
      setLoading(true);
      const data = await facultyAPI.getAll();
      setFaculty(data);
    } catch (err: any) {
      setError(err.message || "Failed to load faculty");
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (id: number, field: keyof Faculty, value: string) => {
    setEditing((prev) => ({
      ...prev,
      [id]: { ...prev[id], [field]: value },
    }));
  };

  const handleSave = async (id: number) => {
    try {
      const updates = editing[id];
      if (updates && Object.keys(updates).length > 0) {
        await facultyAPI.update(id, updates);
        await loadFaculty();
        setEditing((prev) => {
          const newEditing = { ...prev };
          delete newEditing[id];
          return newEditing;
        });
      }
    } catch (err: any) {
      setError(err.message || "Failed to update faculty");
    }
  };

  if (loading) {
    return <div className="text-center py-8 text-muted">Loading faculty...</div>;
  }

  if (error) {
    return (
      <div className="text-center py-8 text-red-600">
        {error}
        <button onClick={loadFaculty} className="btn-secondary mt-4">
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="text-left text-muted">
          <tr className="border-b border-border">
            <th className="py-2 pr-4">Name</th>
            <th className="py-2 pr-4">ID</th>
            <th className="py-2 pr-4">Subject</th>
            <th className="py-2 pr-4">Actions</th>
          </tr>
        </thead>
        <tbody>
          {faculty.map((f) => (
            <tr key={f.id} className="border-b border-border last:border-0">
              <td className="py-2 pr-4">
                <input
                  className="w-full rounded-lg border border-border px-2 py-1"
                  defaultValue={f.name}
                  onChange={(e) => handleEdit(f.id, "name", e.target.value)}
                />
              </td>
              <td className="py-2 pr-4">
                <input
                  className="w-full rounded-lg border border-border px-2 py-1"
                  defaultValue={f.faculty_id}
                  readOnly
                />
              </td>
              <td className="py-2 pr-4">
                <input
                  className="w-full rounded-lg border border-border px-2 py-1"
                  defaultValue={f.subject}
                  onChange={(e) => handleEdit(f.id, "subject", e.target.value)}
                />
              </td>
              <td className="py-2 pr-4">
                <button
                  className="btn-secondary"
                  onClick={() => handleSave(f.id)}
                  disabled={!editing[f.id] || Object.keys(editing[f.id]).length === 0}
                >
                  Save
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

