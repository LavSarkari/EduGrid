"use client";

import { useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { timetablesAPI, batchesAPI } from "@/lib/api";
import Controls from "./Controls";

const days = ["Mon", "Tue", "Wed", "Thu", "Fri"] as const;
const periods = [1, 2, 3, 4, 5, 6] as const;

export default function HoDGeneratedTimetablePage() {
  const searchParams = useSearchParams();
  const timetableId = searchParams.get("id");
  const [timetables, setTimetables] = useState<any[]>([]);
  const [selectedTimetable, setSelectedTimetable] = useState<any>(null);
  const [batches, setBatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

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
              className={`card p-4 text-sm cursor-pointer transition-colors ${
                selectedTimetable?.id === t.id ? "bg-primary text-primary-foreground" : ""
              }`}
              onClick={() => handleTimetableSelect(t)}
            >
              <div className="font-medium">{t.title || `Timetable #${t.id}`}</div>
              <div className="text-xs opacity-80 mt-1">{t.batch_code || t.batch?.code}</div>
              {t.week && <div className="text-xs opacity-80">{t.week}</div>}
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

