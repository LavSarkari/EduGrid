"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { timetablesAPI, batchesAPI } from "@/lib/api";

export default function HoDCreateTimetablePage() {
  const router = useRouter();
  const [batches, setBatches] = useState<any[]>([]);
  const [selectedBatch, setSelectedBatch] = useState<number | null>(null);
  const [semester, setSemester] = useState<number>(1);
  const [loading, setLoading] = useState(false);

  // Configuration State
  const [workingDays, setWorkingDays] = useState<string[]>(['Mon', 'Tue', 'Wed', 'Thu', 'Fri']);
  const [startTime, setStartTime] = useState("09:00");
  const [endTime, setEndTime] = useState("16:00");
  const [slotDuration, setSlotDuration] = useState(60);
  const [breakDuration, setBreakDuration] = useState(0);
  const [lunchBreakAfter, setLunchBreakAfter] = useState(4);

  useEffect(() => {
    loadBatches();
  }, []);

  const loadBatches = async () => {
    try {
      const data = await batchesAPI.getAll();
      setBatches(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("Failed to load batches:", err);
    }
  };

  const handleDayToggle = (day: string) => {
    if (workingDays.includes(day)) {
      setWorkingDays(workingDays.filter(d => d !== day));
    } else {
      setWorkingDays([...workingDays, day]);
    }
  };

  const handleGenerate = async () => {
    if (!selectedBatch) {
      alert("Please select a batch and semester");
      return;
    }

    if (workingDays.length === 0) {
      alert("Please select at least one working day");
      return;
    }

    setLoading(true);
    try {
      const config = {
        working_days: workingDays,
        start_time: startTime,
        end_time: endTime,
        slot_duration: slotDuration,
        break_duration: breakDuration,
        fixed_breaks: [
          { period: lunchBreakAfter + 1, label: 'Lunch' }
        ]
      };

      const configStr = encodeURIComponent(JSON.stringify(config));
      router.push(`/hod/timetable-comparison?batch_id=${selectedBatch}&semester=${semester}&config=${configStr}`);
    } catch (err: any) {
      alert(err.message || "Failed to generate timetable");
    } finally {
      setLoading(false);
    }
  };

  // Get max semester based on selected batch year
  const getMaxSemester = () => {
    if (!selectedBatch) return 2;
    const batch = batches.find(b => b.id === selectedBatch);
    return batch ? batch.year * 2 : 2;
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <h2 className="text-2xl font-semibold">Create Timetable</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Selection Card */}
        <div className="card">
          <div className="card-header">1. Select Batch & Semester</div>
          <div className="card-content space-y-4">
            <div>
              <label className="text-sm font-medium">Select Batch</label>
              <select
                className="input w-full"
                value={selectedBatch || ""}
                onChange={(e) => {
                  setSelectedBatch(parseInt(e.target.value) || null);
                  setSemester(1); // Reset semester when batch changes
                }}
              >
                <option value="">Select a batch</option>
                {batches.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.code} - {b.program} (Year {b.year}, Section {b.section})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-sm font-medium mb-2 block">Semester</label>
              <div className="flex gap-2 flex-wrap">
                {Array.from({ length: getMaxSemester() }, (_, i) => i + 1).map((sem) => (
                  <button
                    key={sem}
                    onClick={() => setSemester(sem)}
                    className={`px-4 py-2 rounded-lg transition-colors ${semester === sem
                        ? 'bg-primary text-white'
                        : 'bg-gray-100 hover:bg-gray-200 text-foreground'
                      }`}
                  >
                    Semester {sem}
                  </button>
                ))}
              </div>
              <p className="text-sm text-muted mt-2">
                {selectedBatch && batches.find(b => b.id === selectedBatch)
                  ? `Year ${batches.find(b => b.id === selectedBatch)!.year} students: Select Semester 1-${getMaxSemester()}`
                  : 'Select a batch to see available semesters'
                }
              </p>
            </div>
          </div>
        </div>

        {/* Configuration Card */}
        <div className="card">
          <div className="card-header">2. Configure Timings</div>
          <div className="card-content space-y-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Working Days</label>
              <div className="flex flex-wrap gap-2">
                {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
                  <button
                    key={day}
                    type="button"
                    onClick={() => handleDayToggle(day)}
                    className={`px-3 py-1 rounded text-sm border ${workingDays.includes(day)
                      ? "bg-primary text-white border-primary"
                      : "bg-white border-border text-gray-600"
                      }`}
                  >
                    {day}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium">Start Time</label>
                <input
                  type="time"
                  className="input w-full"
                  value={startTime}
                  onChange={(e) => setStartTime(e.target.value)}
                />
              </div>
              <div>
                <label className="text-sm font-medium">End Time</label>
                <input
                  type="time"
                  className="input w-full"
                  value={endTime}
                  onChange={(e) => setEndTime(e.target.value)}
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium">Slot Duration (min)</label>
                <input
                  type="number"
                  className="input w-full"
                  value={slotDuration}
                  onChange={(e) => setSlotDuration(parseInt(e.target.value))}
                  min={30}
                  step={15}
                />
              </div>
              <div>
                <label className="text-sm font-medium">Lunch Break After (Period)</label>
                <input
                  type="number"
                  className="input w-full"
                  value={lunchBreakAfter}
                  onChange={(e) => setLunchBreakAfter(parseInt(e.target.value))}
                  min={1}
                  max={8}
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-content">
          <button
            className="btn-primary w-full py-3 text-lg"
            onClick={handleGenerate}
            disabled={loading || !selectedBatch || workingDays.length === 0}
          >
            {loading ? "Generating..." : "Generate 4 Alternative Timetables"}
          </button>
          <p className="text-sm text-muted text-center mt-2">
            This will generate 4 draft timetables for you to compare and approve.
          </p>
        </div>
      </div>
    </div>
  );
}
