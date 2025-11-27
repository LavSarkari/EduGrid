"use client";

import { useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { timetablesAPI, batchesAPI } from "@/lib/api";
import Controls from "./Controls";

export default function HoDGeneratedTimetablePage() {
  const searchParams = useSearchParams();
  const timetableId = searchParams.get("id");
  const [timetables, setTimetables] = useState<any[]>([]);
  const [selectedTimetable, setSelectedTimetable] = useState<any>(null);
  const [batches, setBatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [hoveredId, setHoveredId] = useState<number | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (timetableId && timetables.length > 0) {
      const found = timetables.find((t) => t.id === parseInt(timetableId));
      if (found) {
        loadTimetableDetails(found.id);
      }
    }
  }, [timetableId, timetables]);

  const loadData = async () => {
    try {
      const [timetablesData, batchesData] = await Promise.all([
        timetablesAPI.getAll().catch(() => []),
        batchesAPI.getAll().catch(() => []),
      ]);
      setTimetables(Array.isArray(timetablesData) ? timetablesData : []);
      setBatches(Array.isArray(batchesData) ? batchesData : []);

      // If timetableId is in URL, load that timetable
      if (timetableId) {
        const found = Array.isArray(timetablesData)
          ? timetablesData.find((t: any) => t.id === parseInt(timetableId))
          : null;
        if (found) {
          loadTimetableDetails(found.id);
        }
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const loadTimetableDetails = async (id: number) => {
    try {
      const data = await timetablesAPI.getById(id);
      setSelectedTimetable(data);
    } catch (err) {
      console.error("Failed to load timetable details:", err);
    }
  };

  const handleTimetableSelect = (timetable: any) => {
    setSelectedTimetable(timetable);
    loadTimetableDetails(timetable.id);
  };

  const handleDelete = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation(); // Prevent card click
    if (!confirm('Are you sure you want to delete this timetable?')) return;

    try {
      await timetablesAPI.delete(id);
      setTimetables(prev => prev.filter(t => t.id !== id));
      if (selectedTimetable?.id === id) {
        setSelectedTimetable(null);
      }
    } catch (err) {
      console.error('Failed to delete timetable:', err);
      alert('Failed to delete timetable');
    }
  };

  // Extract dynamic days and periods from actual timetable data
  const getDaysAndPeriods = () => {
    if (!selectedTimetable?.cells) return { days: [], periods: [] };

    const uniqueDays = [...new Set(selectedTimetable.cells.map((c: any) => c.day))].sort((a, b) => {
      const dayOrder = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
      return dayOrder.indexOf(a) - dayOrder.indexOf(b);
    });

    const uniquePeriods = [...new Set(selectedTimetable.cells.map((c: any) => c.period))].sort((a, b) => a - b);

    return {
      days: uniqueDays.length > 0 ? uniqueDays : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
      periods: uniquePeriods.length > 0 ? uniquePeriods : [1, 2, 3, 4, 5, 6]
    };
  };

  const { days, periods } = getDaysAndPeriods();

  // Build timetable grid from cells
  const buildTimetableGrid = () => {
    if (!selectedTimetable?.cells) return {};

    const grid: Record<string, Record<number, any>> = {};
    days.forEach((day) => {
      grid[day] = {};
      periods.forEach((period) => {
        grid[day][period] = null;
      });
    });

    selectedTimetable.cells.forEach((cell: any) => {
      if (grid[cell.day] && grid[cell.day][cell.period] !== undefined) {
        grid[cell.day][cell.period] = {
          subject: cell.subject_name || cell.subject?.name || "N/A",
          room: cell.room_code || cell.room?.code || "N/A",
          faculty: cell.faculty_name || cell.faculty?.name || "N/A",
        };
      }
    });

    return grid;
  };

  const timetableGrid = buildTimetableGrid();

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <h2 className="text-2xl font-semibold">Generated Timetables</h2>
        <Controls
          timetables={timetables}
          batches={batches}
          onSelect={handleTimetableSelect}
          selectedTimetable={selectedTimetable}
        />
      </div>

      {timetables.length > 0 && (
        <div className="grid gap-4 md:grid-cols-4">
          {timetables.slice(0, 8).map((t) => (
            <div
              key={t.id}
              className={`card p-4 text-sm cursor-pointer transition-colors relative group ${selectedTimetable?.id === t.id ? "bg-primary text-primary-foreground" : ""
                }`}
              onClick={() => handleTimetableSelect(t)}
              onMouseEnter={() => setHoveredId(t.id)}
              onMouseLeave={() => setHoveredId(null)}
            >
              <div className="font-medium">{t.title || `Timetable #${t.id}`}</div>
              <div className="text-xs opacity-80 mt-1">{t.batch_code || t.batch?.code}</div>
              {t.week && <div className="text-xs opacity-80">{t.week}</div>}

              {hoveredId === t.id && (
                <button
                  onClick={(e) => handleDelete(t.id, e)}
                  className="absolute top-2 right-2 bg-red-500 hover:bg-red-600 text-white p-1.5 rounded-md shadow-lg transition-all z-10"
                  title="Delete Timetable"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {selectedTimetable && (
        <div className="overflow-x-auto">
          <div className="mb-4">
            <h3 className="text-lg font-semibold">{selectedTimetable.title}</h3>
            <p className="text-sm text-muted">
              {selectedTimetable.batch_code} • {selectedTimetable.week || "Current Week"}
            </p>
          </div>
          <table className="w-full text-sm border border-border rounded-xl overflow-hidden">
            <thead>
              <tr className="bg-gray-50 text-left">
                <th className="p-2 border-b border-border">Day / Period</th>
                {periods.map((p) => (
                  <th key={p} className="p-2 border-b border-border">
                    {p}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {days.map((d) => (
                <tr key={d}>
                  <td className="p-2 border-b border-border font-medium">{d}</td>
                  {periods.map((p) => (
                    <td
                      key={`${d}-${p}`}
                      className="p-3 border-b border-l border-border align-top"
                    >
                      {timetableGrid[d]?.[p] ? (
                        <>
                          <div className="text-xs text-muted">
                            {timetableGrid[d][p].subject}
                          </div>
                          <div className="text-sm">{timetableGrid[d][p].room}</div>
                          <div className="text-xs text-muted">
                            {timetableGrid[d][p].faculty}
                          </div>
                        </>
                      ) : (
                        <div className="text-xs text-muted">—</div>
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {!selectedTimetable && timetables.length === 0 && (
        <div className="card p-8 text-center text-muted">
          No timetables generated yet. Create one to get started.
        </div>
      )}
    </div>
  );
}

