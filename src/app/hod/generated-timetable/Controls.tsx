"use client";

import { useState, useEffect, useMemo } from "react";

interface ControlsProps {
  batches: any[];
  selectedBatch: string;
  onBatchChange: (batchId: string) => void;
}
export default function Controls({ batches, selectedBatch, onBatchChange }: ControlsProps) {
  const [selectedYear, setSelectedYear] = useState<string>("");

  // Extract unique years
  const years = useMemo(() => {
    const uniqueYears = Array.from(new Set(batches.map(b => b.year))).filter(Boolean).sort((a, b) => a - b);
    return uniqueYears;
  }, [batches]);

  // Sync selectedYear when selectedBatch changes externally
  useEffect(() => {
    if (selectedBatch) {
      const batch = batches.find(b => b.id.toString() === selectedBatch);
      if (batch && batch.year) {
        setSelectedYear(batch.year.toString());
      }
    }
  }, [selectedBatch, batches]);

  // Filter batches by selected year
  const filteredBatches = useMemo(() => {
    if (!selectedYear) return [];
    return batches.filter(b => b.year?.toString() === selectedYear);
  }, [batches, selectedYear]);

  const handleYearChange = (year: string) => {
    setSelectedYear(year);
    onBatchChange(""); // Clear batch selection when year changes
  };

  return (
    <div className="flex gap-2 flex-wrap items-center">
      {/* Year Selector */}
      <select
        className="input p-2 border border-gray-300 rounded-md text-sm"
        value={selectedYear}
        onChange={(e) => handleYearChange(e.target.value)}
      >
        <option value="">Select Year</option>
        {years.map((y) => (
          <option key={y} value={y}>
            Year {y}
          </option>
        ))}
      </select>

      {/* Batch Selector */}
      <select
        className="input p-2 border border-gray-300 rounded-md text-sm"
        value={selectedBatch}
        onChange={(e) => onBatchChange(e.target.value)}
        disabled={!selectedYear}
      >
        <option value="">{selectedYear ? "Select Batch" : "Select Year First"}</option>
        {filteredBatches.map((b) => (
          <option key={b.id} value={b.id}>
            {b.code} - {b.program}
          </option>
        ))}
      </select>
    </div>
  );
}
