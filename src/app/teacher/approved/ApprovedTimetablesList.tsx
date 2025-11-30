"use client";

import { useState, useEffect, Fragment } from "react";
import { timetablesAPI } from "@/lib/api";
import { ChevronRight, ChevronDown, Calendar, Clock, MapPin, User, BookOpen, Loader2, Download } from "lucide-react";

interface Timetable {
    id: number;
    title: string;
    status: string;
    batch_program: string;
    batch_year: number;
    batch_code: string;
    semester: number;
    created_at: string;
    week?: string;
}

interface TimetableCell {
    id: number;
    day: string;
    period: number;
    subject_name: string;
    room_code: string;
    faculty_name: string;
    is_special_class: boolean;
}

export default function ApprovedTimetablesList() {
    const [loading, setLoading] = useState(true);
    const [timetables, setTimetables] = useState<Timetable[]>([]);
    const [selectedTimetableId, setSelectedTimetableId] = useState<number | null>(null);
    const [selectedTimetableCells, setSelectedTimetableCells] = useState<TimetableCell[]>([]);
    const [loadingDetails, setLoadingDetails] = useState(false);

    // Grouping state
    const [expandedGroups, setExpandedGroups] = useState<Record<string, boolean>>({});

    const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    const periods = [1, 2, 3, 4, 5, 6, 7];

    useEffect(() => {
        loadTimetables();
    }, []);

    useEffect(() => {
        if (selectedTimetableId) {
            loadTimetableDetails(selectedTimetableId);
        }
    }, [selectedTimetableId]);

    const loadTimetables = async () => {
        try {
            setLoading(true);
            const data = await timetablesAPI.getAll({ status: 'APPROVED' });
            setTimetables(data);

            // Auto-expand all groups initially
            const groups: Record<string, boolean> = {};
            data.forEach(t => {
                const key = `${t.batch_program} - Year ${t.batch_year}`;
                groups[key] = true;
            });
            setExpandedGroups(groups);

        } catch (error) {
            console.error("Failed to load timetables:", error);
        } finally {
            setLoading(false);
        }
    };

    const loadTimetableDetails = async (id: number) => {
        try {
            setLoadingDetails(true);
            const data = await timetablesAPI.getById(id);
            if (data && data.cells) {
                setSelectedTimetableCells(data.cells);
            }
        } catch (error) {
            console.error("Failed to load timetable details:", error);
        } finally {
            setLoadingDetails(false);
        }
    };

    const toggleGroup = (groupKey: string) => {
        setExpandedGroups(prev => ({
            ...prev,
            [groupKey]: !prev[groupKey]
        }));
    };

    const handleDownload = async (id: number) => {
        try {
            await timetablesAPI.exportSingle(id, 'pdf');
        } catch (error) {
            console.error("Download failed:", error);
            alert("Failed to download timetable");
        }
    };

    // Group timetables
    const groupedTimetables = timetables.reduce((acc, t) => {
        const program = t.batch_program || 'Unknown Program';
        const year = t.batch_year || 'N/A';
        const key = `${program} - Year ${year}`;
        if (!acc[key]) acc[key] = [];
        acc[key].push(t);
        return acc;
    }, {} as Record<string, Timetable[]>);

    const selectedTimetable = timetables.find(t => t.id === selectedTimetableId);

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <Loader2 className="h-8 w-8 animate-spin text-primary" />
            </div>
        );
    }

    return (
        <div className="flex flex-col lg:flex-row gap-6 h-[calc(100vh-12rem)]">
            {/* Sidebar List */}
            <div className="w-full lg:w-80 flex-shrink-0 bg-white rounded-xl border border-gray-200 overflow-hidden flex flex-col">
                <div className="p-4 border-b border-gray-200 bg-gray-50">
                    <h3 className="font-semibold text-gray-900">Course Timetables</h3>
                    <p className="text-xs text-gray-500 mt-1">Select a timetable to view details</p>
                </div>

                <div className="flex-1 overflow-y-auto p-2 space-y-2">
                    {Object.entries(groupedTimetables).map(([groupKey, items]) => (
                        <div key={groupKey} className="border border-gray-100 rounded-lg overflow-hidden">
                            <button
                                onClick={() => toggleGroup(groupKey)}
                                className="w-full flex items-center justify-between p-3 bg-gray-50 hover:bg-gray-100 transition-colors text-left"
                            >
                                <span className="font-medium text-sm text-gray-700">{groupKey}</span>
                                {expandedGroups[groupKey] ? (
                                    <ChevronDown className="h-4 w-4 text-gray-400" />
                                ) : (
                                    <ChevronRight className="h-4 w-4 text-gray-400" />
                                )}
                            </button>

                            {expandedGroups[groupKey] && (
                                <div className="bg-white p-2 space-y-1">
                                    {items.map(t => (
                                        <button
                                            key={t.id}
                                            onClick={() => setSelectedTimetableId(t.id)}
                                            className={`w-full text-left p-3 rounded-lg text-sm transition-all ${selectedTimetableId === t.id
                                                ? 'bg-primary/5 text-primary ring-1 ring-primary/20'
                                                : 'hover:bg-gray-50 text-gray-600'
                                                }`}
                                        >
                                            <div className="font-medium">{t.batch_code}</div>
                                            <div className="text-xs opacity-70 mt-0.5 flex items-center gap-2">
                                                <span>Sem {t.semester}</span>
                                                <span>•</span>
                                                <span>{t.week || 'General'}</span>
                                            </div>
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>
                    ))}

                    {timetables.length === 0 && (
                        <div className="p-8 text-center text-gray-500 text-sm">
                            No approved timetables found.
                        </div>
                    )}
                </div>
            </div>

            {/* Main View */}
            <div className="flex-1 bg-white rounded-xl border border-gray-200 overflow-hidden flex flex-col">
                {selectedTimetable ? (
                    <>
                        <div className="p-4 border-b border-gray-200 flex items-center justify-between bg-gray-50">
                            <div>
                                <h2 className="text-lg font-bold text-gray-900">{selectedTimetable.title}</h2>
                                <div className="flex items-center gap-3 text-sm text-gray-500 mt-1">
                                    <span className="flex items-center gap-1"><BookOpen className="h-3 w-3" /> {selectedTimetable.batch_code}</span>
                                    <span className="flex items-center gap-1"><Calendar className="h-3 w-3" /> Semester {selectedTimetable.semester}</span>
                                </div>
                            </div>
                            <button
                                onClick={() => handleDownload(selectedTimetable.id)}
                                className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
                            >
                                <Download className="h-4 w-4" />
                                Download PDF
                            </button>
                        </div>

                        <div className="flex-1 overflow-auto p-6">
                            {loadingDetails ? (
                                <div className="h-full flex items-center justify-center">
                                    <Loader2 className="h-8 w-8 animate-spin text-primary" />
                                </div>
                            ) : (
                                <div className="min-w-[800px]">
                                    <div className="grid grid-cols-[100px_repeat(7,1fr)] border border-gray-200 rounded-lg overflow-hidden">
                                        {/* Header Row */}
                                        <div className="bg-gray-50 p-3 border-b border-r border-gray-200 font-semibold text-gray-500 text-sm flex items-center justify-center">
                                            Day / Period
                                        </div>
                                        {periods.map(p => (
                                            <div key={p} className="bg-gray-50 p-3 border-b border-r border-gray-200 font-semibold text-gray-700 text-sm text-center last:border-r-0">
                                                P{p}
                                            </div>
                                        ))}

                                        {/* Data Rows */}
                                        {days.map(day => (
                                            <Fragment key={day}>
                                                <div key={`${day}-header`} className="bg-white p-3 border-b border-r border-gray-200 font-medium text-gray-900 text-sm flex items-center justify-center">
                                                    {day}
                                                </div>
                                                {periods.map(period => {
                                                    const cell = selectedTimetableCells.find(c => c.day === day && c.period === period);
                                                    return (
                                                        <div key={`${day}-${period}`} className="bg-white p-2 border-b border-r border-gray-200 min-h-[100px] last:border-r-0 relative group hover:bg-gray-50 transition-colors">
                                                            {cell ? (
                                                                <div className={`h-full w-full rounded p-2 flex flex-col gap-1 ${cell.is_special_class
                                                                    ? 'bg-amber-50 border border-amber-100'
                                                                    : 'bg-blue-50 border border-blue-100'
                                                                    }`}>
                                                                    <div className="font-semibold text-xs text-gray-900 line-clamp-2" title={cell.subject_name}>
                                                                        {cell.subject_name}
                                                                    </div>
                                                                    <div className="mt-auto space-y-1">
                                                                        <div className="flex items-center gap-1.5 text-[10px] text-gray-600">
                                                                            <User className="h-3 w-3" />
                                                                            <span className="truncate" title={cell.faculty_name}>{cell.faculty_name}</span>
                                                                        </div>
                                                                        <div className="flex items-center gap-1.5 text-[10px] text-gray-600">
                                                                            <MapPin className="h-3 w-3" />
                                                                            <span>{cell.room_code}</span>
                                                                        </div>
                                                                    </div>
                                                                </div>
                                                            ) : (
                                                                <div className="h-full w-full flex items-center justify-center text-gray-300 text-xs">
                                                                    -
                                                                </div>
                                                            )}
                                                        </div>
                                                    );
                                                })}
                                            </Fragment>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>
                    </>
                ) : (
                    <div className="flex-1 flex flex-col items-center justify-center text-gray-400 p-8">
                        <Calendar className="h-16 w-16 mb-4 opacity-20" />
                        <p className="text-lg font-medium text-gray-500">Select a timetable to view details</p>
                        <p className="text-sm mt-2 max-w-xs text-center">Choose a course from the sidebar to see its full weekly schedule.</p>
                    </div>
                )}
            </div>
        </div>
    );
}
