"use client";

import { useState } from "react";

interface ControlsProps {
  timetables: any[];
  batches: any[];
  onSelect: (timetable: any) => void;
  selectedTimetable: any;
}

export default function Controls({ timetables, batches, onSelect, selectedTimetable }: ControlsProps) {
  const [filterBatch, setFilterBatch] = useState<string>("");

  const filteredTimetables = filterBatch
    ? timetables.filter((t) => t.batch_id === parseInt(filterBatch))
    : timetables;

  return (
    <div className="flex gap-2 flex-wrap">
      <select
        className="input"
        value={filterBatch}
        onChange={(e) => setFilterBatch(e.target.value)}
      >
        <option value="">All Batches</option>
        {batches.map((b) => (
          <option key={b.id} value={b.id}>
            {b.code} - {b.program}
          </option>
        ))}
      </select>
    </div>
  );
}

