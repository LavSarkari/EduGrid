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
  const [lecturesPerDay, setLecturesPerDay] = useState<number>(6);
  const [usePriorityQueue, setUsePriorityQueue] = useState(true); // NEW: Use priority queue by default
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
      // Use new Priority Queue based Multi-Alternative Generation
      const result = await timetablesAPI.generateAlternatives({
        batch_id: selectedBatch,
        semester: semester,
        num_alternatives: 4, // 1 Base + 3 Alternatives
        config: {
          working_days: workingDays,
          lectures_per_day: lecturesPerDay,
          // Recess logic is handled automatically by backend now
        }
      });

      if (result.success) {
        // Redirect to comparison page
        // We need to pass the config so the comparison page knows the context if needed
        const configStr = encodeURIComponent(JSON.stringify({
          working_days: workingDays,
          lectures_per_day: lecturesPerDay
        }));
        router.push(`/hod/timetable-comparison?batch_id=${selectedBatch}&semester=${semester}&config=${configStr}`);
      } else {
        alert(result.message || 'Generation failed');
      }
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
          <div className="card-header">2. Configure Schedule</div>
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
              <p className="text-xs text-muted mt-1">{workingDays.length} days selected</p>
            </div>

            {/* Lectures Per Day */}
            <div>
              <label className="text-sm font-medium mb-2 block">
                Lectures Per Day: {lecturesPerDay}
              </label>
              <input
                type="range"
                min={4}
                max={10}
                value={lecturesPerDay}
                onChange={(e) => setLecturesPerDay(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-muted mt-1">
                <span>4 lectures</span>
                <span>10 lectures</span>
              </div>
              <p className="text-xs text-muted mt-1">
                Total slots: {workingDays.length} days × {lecturesPerDay} lectures = {workingDays.length * lecturesPerDay} slots
              </p>
              <div className="mt-2 p-2 bg-blue-50 text-blue-700 text-xs rounded border border-blue-100">
                <strong>Note:</strong> Lunch break will be automatically scheduled at period {
                  lecturesPerDay % 2 !== 0 ? (lecturesPerDay + 1) / 2 : lecturesPerDay / 2
                }.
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
            {loading
              ? "Generating Alternatives..."
              : "Generate Timetable Alternatives"}
          </button>
          <p className="text-sm text-muted text-center mt-2">
            Generates 1 base timetable using Priority Queue algorithm + 3 randomized alternatives for comparison.
          </p>
        </div>
      </div>
    </div>
  );
}
