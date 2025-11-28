"use client";

import { useState, useEffect } from "react";
import { timetablesAPI, batchesAPI } from "@/lib/api";

export default function ExportPage() {
    const [batches, setBatches] = useState<any[]>([]);
    const [selectedBatch, setSelectedBatch] = useState<string>("");
    const [selectedSemester, setSelectedSemester] = useState<string>("");
    const [loading, setLoading] = useState(false);
    const [exporting, setExporting] = useState(false);

    useEffect(() => {
        loadBatches();
    }, []);

    const loadBatches = async () => {
        try {
            const data = await batchesAPI.getAll();
            setBatches(data);
        } catch (err) {
            console.error("Failed to load batches", err);
        }
    };

    const handleExport = async () => {
        setExporting(true);
        try {
            await timetablesAPI.exportBulk({
                batch_id: selectedBatch ? parseInt(selectedBatch) : undefined,
                semester: selectedSemester ? parseInt(selectedSemester) : undefined,
            });
            alert("Export started! The download will begin shortly.");
        } catch (err) {
            console.error("Export failed", err);
            alert("Failed to start export. Please try again.");
        } finally {
            setExporting(false);
        }
    };

    return (
        <div className="p-6 max-w-4xl mx-auto">
            <div className="mb-8">
                <h1 className="text-2xl font-bold text-gray-900">Export Timetables</h1>
                <p className="text-gray-600 mt-2">
                    Download all approved timetables in a structured ZIP file.
                    The export includes both PDF and Excel formats, organized by Year and Section.
                </p>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
                <h2 className="text-lg font-semibold mb-4">Export Configuration</h2>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Filter by Batch (Optional)
                        </label>
                        <select
                            className="w-full p-2 border border-gray-300 rounded-md"
                            value={selectedBatch}
                            onChange={(e) => setSelectedBatch(e.target.value)}
                        >
                            <option value="">All Batches</option>
                            {batches.map((b) => (
                                <option key={b.id} value={b.id}>
                                    {b.code} - {b.program} (Year {b.year})
                                </option>
                            ))}
                        </select>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Filter by Semester (Optional)
                        </label>
                        <select
                            className="w-full p-2 border border-gray-300 rounded-md"
                            value={selectedSemester}
                            onChange={(e) => setSelectedSemester(e.target.value)}
                        >
                            <option value="">All Semesters</option>
                            {[1, 2, 3, 4, 5, 6, 7, 8].map((sem) => (
                                <option key={sem} value={sem}>
                                    Semester {sem}
                                </option>
                            ))}
                        </select>
                    </div>
                </div>

                <div className="flex items-center justify-end gap-4 pt-4 border-t border-gray-100">
                    <button
                        onClick={handleExport}
                        disabled={exporting}
                        className={`px-6 py-2.5 rounded-lg font-medium text-white flex items-center gap-2 transition-all ${exporting
                                ? "bg-gray-400 cursor-not-allowed"
                                : "bg-blue-600 hover:bg-blue-700 shadow-md hover:shadow-lg"
                            }`}
                    >
                        {exporting ? (
                            <>
                                <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                </svg>
                                Generating Export...
                            </>
                        ) : (
                            <>
                                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                                    <polyline points="7 10 12 15 17 10"></polyline>
                                    <line x1="12" y1="15" x2="12" y2="3"></line>
                                </svg>
                                Download Bulk Export (ZIP)
                            </>
                        )}
                    </button>
                </div>
            </div>

            <div className="mt-8 bg-blue-50 p-4 rounded-lg border border-blue-100">
                <h3 className="text-sm font-semibold text-blue-800 mb-2">Note on Exports</h3>
                <ul className="list-disc list-inside text-sm text-blue-700 space-y-1">
                    <li>Exports are cached for performance. If you recently updated a timetable, it might take a moment to regenerate.</li>
                    <li>The ZIP file contains folders organized by <strong>Year &gt; Section</strong>.</li>
                    <li>Both PDF (printable) and Excel (editable) formats are included.</li>
                </ul>
            </div>
        </div>
    );
}
