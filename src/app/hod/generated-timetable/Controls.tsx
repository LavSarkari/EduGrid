"use client";

import { useState } from "react";

interface ControlsProps {
  batches: any[];
  selectedBatch: string;
  onBatchChange: (batchId: string) => void;
}

export default function Controls({ batches, selectedBatch, onBatchChange }: ControlsProps) {
  return (
    <div className="flex gap-2 flex-wrap">
      <select
        className="input"
        value={selectedBatch}
        onChange={(e) => onBatchChange(e.target.value)}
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

