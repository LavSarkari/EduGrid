"use client";

import { useState, useEffect } from "react";
import { timetablesAPI, batchesAPI } from "@/lib/api";
import { Download, FileText, FileSpreadsheet, History, Clock, CheckCircle, AlertCircle, Archive, Building2, Users, FlaskConical } from "lucide-react";

// ... (rest of imports and component code)




interface ExportHistoryItem {
    id: string;
    timestamp: string;
    batchName: string;
    semester: string;
    status: 'completed' | 'failed';
}

export default function ExportPage() {
    const [batches, setBatches] = useState<any[]>([]);
    const [selectedBatch, setSelectedBatch] = useState<string>("");
    const [selectedSemester, setSelectedSemester] = useState<string>("");
    const [loading, setLoading] = useState(false);
    const [exporting, setExporting] = useState(false);
    const [progress, setProgress] = useState(0);
    const [history, setHistory] = useState<ExportHistoryItem[]>([]);

    useEffect(() => {
        loadBatches();
        loadHistory();
    }, []);

    const loadBatches = async () => {
        try {
            const data = await batchesAPI.getAll();
            setBatches(data);
        } catch (err) {
            console.error("Failed to load batches", err);
        }
    };

    const loadHistory = () => {
        const saved = localStorage.getItem('export_history');
        if (saved) {
            setHistory(JSON.parse(saved));
        }
    };

    const saveHistory = (item: ExportHistoryItem) => {
        const newHistory = [item, ...history].slice(0, 10); // Keep last 10
        setHistory(newHistory);
        localStorage.setItem('export_history', JSON.stringify(newHistory));
    };

    const simulateProgress = () => {
        setProgress(0);
        const interval = setInterval(() => {
            setProgress(prev => {
                if (prev >= 90) {
                    clearInterval(interval);
                    return 90;
                }
                return prev + Math.random() * 15;
            });
        }, 500);
        return interval;
    };

    const handleExport = async () => {
        setExporting(true);
        const interval = simulateProgress();

        try {
            await timetablesAPI.exportBulk({
                batch_id: selectedBatch ? parseInt(selectedBatch) : undefined,
                semester: selectedSemester ? parseInt(selectedSemester) : undefined,
            });

            setProgress(100);

            // Add to history
            const batchName = selectedBatch
                ? batches.find(b => b.id.toString() === selectedBatch)?.code
                : "All Batches";

            saveHistory({
                id: Date.now().toString(),
                timestamp: new Date().toISOString(),
                batchName: batchName || "Unknown Batch",
                semester: selectedSemester ? `Semester ${selectedSemester}` : "All Semesters",
                status: 'completed'
            });

            setTimeout(() => alert("Export downloaded successfully!"), 500);
        } catch (err) {
            console.error("Export failed", err);
            alert("Failed to start export. Please try again.");
        } finally {
            clearInterval(interval);
            setTimeout(() => {
                setExporting(false);
                setProgress(0);
            }, 1000);
        }
    };

    return (
        <div className="p-6 max-w-6xl mx-auto space-y-8">
            {/* Header Section */}
            <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-600 to-indigo-600 p-8 text-white shadow-xl">
                <div className="relative z-10">
                    <h1 className="text-3xl font-bold mb-2 flex items-center gap-3">
                        <Archive className="h-8 w-8" />
                        Export Center
                    </h1>
                    <p className="text-blue-100 max-w-2xl text-lg">
                        Generate comprehensive timetable packages including PDF and Excel formats for batches, teachers, and labs.
                    </p>
                </div>
                <div className="absolute right-0 top-0 h-full w-1/3 bg-white/5 skew-x-12 transform" />
                <div className="absolute right-20 bottom-0 h-full w-1/3 bg-white/5 skew-x-12 transform" />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Main Configuration Card */}
                <div className="lg:col-span-2 space-y-6">
                    <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                        <div className="p-6 border-b border-gray-100 bg-gray-50/50">
                            <h2 className="text-lg font-semibold text-gray-800 flex items-center gap-2">
                                <Download className="h-5 w-5 text-blue-600" />
                                Export Configuration
                            </h2>
                        </div>

                        <div className="p-6 space-y-6">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="space-y-2">
                                    <label className="text-sm font-medium text-gray-700">Select Batch</label>
                                    <div className="relative">
                                        <select
                                            className="w-full p-3 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all outline-none appearance-none"
                                            value={selectedBatch}
                                            onChange={(e) => setSelectedBatch(e.target.value)}
                                        >
                                            <option value="">All Batches (Complete Dump)</option>
                                            {batches.map((b) => (
                                                <option key={b.id} value={b.id}>
                                                    {b.code} - {b.program} (Year {b.year})
                                                </option>
                                            ))}
                                        </select>
                                        <div className="absolute right-3 top-3.5 pointer-events-none text-gray-400">
                                            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                                            </svg>
                                        </div>
                                    </div>
                                </div>

                                <div className="space-y-2">
                                    <label className="text-sm font-medium text-gray-700">Select Semester</label>
                                    <div className="relative">
                                        <select
                                            className="w-full p-3 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all outline-none appearance-none"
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
                                        <div className="absolute right-3 top-3.5 pointer-events-none text-gray-400">
                                            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                                            </svg>
                                        </div>
                                    </div>
                                </div>
                            </div>

                            {/* Progress Bar */}
                            {exporting && (
                                <div className="space-y-2 animate-in fade-in slide-in-from-top-4 duration-300">
                                    <div className="flex justify-between text-sm font-medium text-gray-600">
                                        <span>Generating files...</span>
                                        <span>{Math.round(progress)}%</span>
                                    </div>
                                    <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-blue-600 transition-all duration-300 ease-out"
                                            style={{ width: `${progress}%` }}
                                        />
                                    </div>
                                </div>
                            )}

                            <div className="pt-4 flex items-center justify-between border-t border-gray-100">
                                <div className="flex gap-4 text-sm text-gray-500">
                                    <span className="flex items-center gap-1.5">
                                        <FileText className="h-4 w-4 text-red-500" /> PDF Included
                                    </span>
                                    <span className="flex items-center gap-1.5">
                                        <FileSpreadsheet className="h-4 w-4 text-green-600" /> Excel Included
                                    </span>
                                </div>

                                <button
                                    onClick={handleExport}
                                    disabled={exporting}
                                    className={`px-8 py-3 rounded-xl font-semibold text-white shadow-lg transition-all transform hover:-translate-y-0.5 active:translate-y-0 flex items-center gap-2 ${exporting
                                        ? "bg-gray-400 cursor-not-allowed shadow-none"
                                        : "bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 shadow-blue-200"
                                        }`}
                                >
                                    {exporting ? (
                                        <>
                                            <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                            </svg>
                                            Processing...
                                        </>
                                    ) : (
                                        <>
                                            <Download className="h-5 w-5" />
                                            Start Bulk Export
                                        </>
                                    )}
                                </button>
                            </div>
                        </div>
                    </div>

                    {/* Features Grid */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {[
                            { title: "Batch Timetables", desc: "Organized by Year & Section", icon: Building2 },
                            { title: "Teacher Schedules", desc: "Individual faculty views", icon: Users },
                            { title: "Lab Schedules", desc: "Room utilization charts", icon: FlaskConical },
                        ].map((feature, i) => (
                            <div key={i} className="bg-white p-4 rounded-xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
                                <div className="text-blue-600 mb-3 bg-blue-50 w-10 h-10 rounded-lg flex items-center justify-center">
                                    <feature.icon className="h-6 w-6" />
                                </div>
                                <h3 className="font-semibold text-gray-900">{feature.title}</h3>
                                <p className="text-xs text-gray-500">{feature.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>

                {/* History Sidebar */}
                <div className="space-y-6">
                    <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden h-full">
                        <div className="p-6 border-b border-gray-100 bg-gray-50/50">
                            <h2 className="text-lg font-semibold text-gray-800 flex items-center gap-2">
                                <History className="h-5 w-5 text-amber-600" />
                                Recent Exports
                            </h2>
                        </div>
                        <div className="p-4">
                            {history.length === 0 ? (
                                <div className="text-center py-8 text-gray-400">
                                    <Clock className="h-12 w-12 mx-auto mb-3 opacity-20" />
                                    <p className="text-sm">No export history found</p>
                                </div>
                            ) : (
                                <div className="space-y-4">
                                    {history.map((item) => (
                                        <div key={item.id} className="flex items-start gap-3 p-3 rounded-lg hover:bg-gray-50 transition-colors border border-transparent hover:border-gray-100">
                                            <div className="mt-1">
                                                {item.status === 'completed' ? (
                                                    <CheckCircle className="h-5 w-5 text-green-500" />
                                                ) : (
                                                    <AlertCircle className="h-5 w-5 text-red-500" />
                                                )}
                                            </div>
                                            <div className="flex-1 min-w-0">
                                                <p className="text-sm font-medium text-gray-900 truncate">
                                                    {item.batchName}
                                                </p>
                                                <p className="text-xs text-gray-500">
                                                    {item.semester}
                                                </p>
                                                <p className="text-[10px] text-gray-400 mt-1">
                                                    {new Date(item.timestamp).toLocaleString()}
                                                </p>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
