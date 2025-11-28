"use client";

import { useState, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { timetablesAPI } from "@/lib/api";
import { Loader2, XCircle, Star, Sparkles, Scale, Check, AlertTriangle, BarChart, Building, Coffee } from "lucide-react";

interface Alternative {
    timetable_id: number;
    alternative_number: number;
    title: string;
    status: string;
    quality_score: number;
    conflict_count: number;
    workload_balance: number;
    constraint_satisfaction_rate: number;
    room_utilization_percentage: number;
    avg_gaps_per_day: number;
}

interface Recommendation {
    type: string;
    alternative: number;
    reason: string;
    timetable_id: number;
}

interface TimetableCell {
    day: string;
    lecture_number: number;
    subject?: string;
    subject_name?: string;
    faculty?: string;
    faculty_name?: string;
    room?: string;
    room_code?: string;
    is_lab?: boolean;
    is_break?: boolean;
}

export default function TimetableComparisonPage() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const [alternatives, setAlternatives] = useState<Alternative[]>([]);
    const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [selectedId, setSelectedId] = useState<number | null>(null);
    const [approving, setApproving] = useState(false);
    const [viewModalOpen, setViewModalOpen] = useState(false);
    const [viewingTimetable, setViewingTimetable] = useState<Alternative | null>(null);
    const [timetableCells, setTimetableCells] = useState<TimetableCell[]>([]);
    const [loadingTimetable, setLoadingTimetable] = useState(false);

    // Dynamic config from generation (NEW)
    const [config, setConfig] = useState<any>({ working_days: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], lectures_per_day: 6 });

    useEffect(() => {
        loadComparisonData();
    }, []);

    const loadComparisonData = async () => {
        const idsStr = searchParams.get("ids");
        const batchId = searchParams.get("batch_id");
        const semester = searchParams.get("semester");
        const configStr = searchParams.get("config");

        if (idsStr) {
            // Load specific timetables (New Flow)
            try {
                const ids = idsStr.split(',').map(id => parseInt(id));
                const promises = ids.map(id => timetablesAPI.getById(id));
                const results = await Promise.all(promises);

                // Map to Alternative interface
                const mappedAlternatives: Alternative[] = results.map((t: any, index: number) => ({
                    timetable_id: t.id,
                    alternative_number: index + 1,
                    title: t.title,
                    status: t.status,
                    quality_score: t.quality_score || 0,
                    conflict_count: t.total_conflicts || 0,
                    workload_balance: t.workload_balance_score || 0,
                    constraint_satisfaction_rate: t.constraint_satisfaction_rate || 0,
                    room_utilization_percentage: t.room_utilization_percentage || 0,
                    avg_gaps_per_day: t.avg_gaps_per_day || 0
                }));

                setAlternatives(mappedAlternatives);

                // Generate simple recommendations locally if not provided by backend
                // (Or we could fetch them from a new endpoint)
                const best = mappedAlternatives.reduce((prev, current) =>
                    (prev.quality_score > current.quality_score) ? prev : current
                );

                setRecommendations([{
                    type: 'best_overall',
                    alternative: best.alternative_number,
                    reason: 'Highest quality score based on configured constraints.',
                    timetable_id: best.timetable_id
                }]);

                setSelectedId(best.timetable_id);
                setLoading(false);

            } catch (err: any) {
                console.error(err);
                setError("Failed to load generated timetables");
                setLoading(false);
            }
            return;
        }

        // Legacy Flow (Generate on load)
        if (!batchId || !semester) {
            setError("Missing batch or semester information");
            setLoading(false);
            return;
        }

        try {
            let parsedConfig = { working_days: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], lectures_per_day: 6 };
            if (configStr) {
                try {
                    parsedConfig = JSON.parse(decodeURIComponent(configStr));
                    setConfig(parsedConfig); // Store config for grid rendering
                } catch (e) {
                    console.error("Failed to parse config", e);
                }
            }

            const result = await timetablesAPI.generateAlternatives({
                batch_id: parseInt(batchId),
                semester: parseInt(semester),
                num_alternatives: 4,
                config: {
                    ...parsedConfig,
                    break_periods: [3], // Default break if not in config
                    max_iterations: 1000,
                },
            });

            setAlternatives(result.alternatives);
            setRecommendations(result.comparison_data.recommendations);

            // Auto-select best alternative
            const bestRec = result.comparison_data.recommendations.find((r: any) => r.type === 'best_overall');
            if (bestRec) {
                setSelectedId(bestRec.timetable_id);
            }

            setLoading(false);
        } catch (err: any) {
            setError(err.message || "Failed to generate timetables");
            setLoading(false);
        }
    };

    const handleApprove = async () => {
        if (!selectedId) return;

        setApproving(true);
        try {
            const idsToDelete = alternatives
                .filter(a => a.timetable_id !== selectedId)
                .map(a => a.timetable_id);

            await timetablesAPI.approveAlternative(selectedId, idsToDelete);
            router.push(`/hod/generated-timetable?id=${selectedId}`);
        } catch (err: any) {
            alert(err.message || "Failed to approve timetable");
            setApproving(false);
        }
    };

    const handleViewTimetable = async (alt: Alternative) => {
        setViewingTimetable(alt);
        setViewModalOpen(true);
        setLoadingTimetable(true);
        try {
            const cells = await timetablesAPI.getTimetableCells(alt.timetable_id);
            setTimetableCells(cells);
        } catch (err: any) {
            alert(err.message || "Failed to load timetable");
        } finally {
            setLoadingTimetable(false);
        }
    };

    if (loading) {
        return (
            <div className="card max-w-2xl mx-auto">
                <div className="card-content text-center py-12">
                    <div className="flex justify-center mb-4">
                        <Loader2 className="h-10 w-10 animate-spin text-primary" />
                    </div>
                    <p className="text-lg font-medium">Generating 4 Alternative Timetables...</p>
                    <p className="text-sm text-muted mt-2">This may take 30-60 seconds</p>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="card max-w-2xl mx-auto">
                <div className="card-content text-center py-8">
                    <div className="flex justify-center mb-4">
                        <XCircle className="h-12 w-12 text-red-500" />
                    </div>
                    <h3 className="text-lg font-semibold mb-2">Generation Failed</h3>
                    <p className="text-muted mb-4">{error}</p>
                    <button onClick={() => router.back()} className="btn-secondary">
                        Go Back
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h2 className="text-2xl font-semibold">Compare Alternatives</h2>
                <button
                    onClick={handleApprove}
                    disabled={!selectedId || approving}
                    className="btn-primary"
                >
                    {approving ? "Approving..." : "Approve Selected"}
                </button>
            </div>

            {/* Recommendations */}
            {recommendations.length > 0 && (
                <div className="card bg-gradient-hero border-primary/20">
                    <div className="card-header border-primary/20">
                        <h3 className="font-semibold">🏆 Recommendations</h3>
                    </div>
                    <div className="card-content space-y-2 text-sm">
                        {recommendations.map((rec, idx) => (
                            <div key={idx} className="flex items-start gap-2">
                                <span className="mt-0.5">
                                    {rec.type === 'best_overall' ? <Star className="h-4 w-4 text-yellow-500" /> :
                                        rec.type === 'zero_conflicts' ? <Sparkles className="h-4 w-4 text-blue-500" /> :
                                            <Scale className="h-4 w-4 text-purple-500" />}
                                </span>
                                <div>
                                    <strong>{(rec.type ?? '').replace('_', ' ').toUpperCase()}</strong>: Alternative {rec.alternative}
                                    <p className="text-muted">{rec.reason}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Alternatives Grid */}
            <div className="grid gap-4 md:grid-cols-2">
                {alternatives.map((alt) => {
                    const isSelected = selectedId === alt.timetable_id;
                    const isBest = recommendations.find(r => r.type === 'best_overall')?.timetable_id === alt.timetable_id;

                    return (
                        <div
                            key={alt.timetable_id}
                            onClick={() => setSelectedId(alt.timetable_id)}
                            className={`card cursor-pointer transition-all ${isSelected ? "ring-2 ring-primary border-primary" : "hover:border-primary/50"
                                }`}
                        >
                            <div className="card-header flex items-center justify-between">
                                <div className="flex items-center gap-2">
                                    <h3 className="font-semibold">Alternative {alt.alternative_number}</h3>
                                    {isBest && <span className="badge">BEST</span>}
                                    <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded border">
                                        {alt.status || 'DRAFT'}
                                    </span>
                                </div>
                                {isSelected && <Check className="h-5 w-5 text-primary" />}
                            </div>

                            <div className="card-content space-y-3">
                                <div>
                                    <div className="flex items-center justify-between mb-1">
                                        <span className="text-sm font-medium">Quality Score</span>
                                        <span className="text-lg font-bold text-primary">{alt.quality_score.toFixed(1)}/100</span>
                                    </div>
                                    <div className="h-2 bg-muted rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-gradient-hero"
                                            style={{ width: `${alt.quality_score}%` }}
                                        />
                                    </div>
                                </div>

                                <div className="grid grid-cols-2 gap-2 text-sm">
                                    <div className="flex items-center gap-1.5">
                                        {alt.conflict_count === 0 ? <Check className="h-3.5 w-3.5 text-green-500" /> : <AlertTriangle className="h-3.5 w-3.5 text-amber-500" />}
                                        {alt.conflict_count} Conflicts
                                    </div>
                                    <div className="flex items-center gap-1.5"><Scale className="h-3.5 w-3.5" /> Balance: {(alt.workload_balance ?? 0).toFixed(1)}</div>
                                    <div className="flex items-center gap-1.5"><BarChart className="h-3.5 w-3.5" /> {(alt.constraint_satisfaction_rate ?? 0).toFixed(0)}% Satisfied</div>
                                    <div className="flex items-center gap-1.5"><Building className="h-3.5 w-3.5" /> {(alt.room_utilization_percentage ?? 0).toFixed(0)}% Rooms</div>
                                </div>

                                <div className="text-xs text-muted border-t pt-2">
                                    {(alt.avg_gaps_per_day ?? 0).toFixed(1)} gaps/day avg
                                </div>

                                <div className="flex gap-2 mt-3">
                                    <button
                                        onClick={(e) => {
                                            e.stopPropagation();
                                            handleViewTimetable(alt);
                                        }}
                                        className="btn-secondary flex-1 text-sm py-2"
                                    >
                                        View Timetable
                                    </button>
                                    <button
                                        onClick={async (e) => {
                                            e.stopPropagation();
                                            if (confirm(`Approve Alternative ${alt.alternative_number} and discard others?`)) {
                                                setApproving(true);
                                                try {
                                                    const idsToDelete = alternatives
                                                        .filter(a => a.timetable_id !== alt.timetable_id)
                                                        .map(a => a.timetable_id);
                                                    await timetablesAPI.approveAlternative(alt.timetable_id, idsToDelete);
                                                    router.push(`/hod/generated-timetable?id=${alt.timetable_id}`);
                                                } catch (err: any) {
                                                    alert(err.message || "Failed to approve");
                                                    setApproving(false);
                                                }
                                            }
                                        }}
                                        disabled={approving}
                                        className="btn-primary flex-1 text-sm py-2"
                                    >
                                        {approving ? "..." : "Approve"}
                                    </button>
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Selected Details */}
            {selectedId && (
                <div className="card border-primary/20">
                    <div className="card-header">
                        Selected: Alternative {alternatives.find(a => a.timetable_id === selectedId)?.alternative_number}
                    </div>
                    <div className="card-content">
                        <p className="text-sm text-muted mb-4">
                            Approving will keep this timetable and archive the other 3 alternatives.
                        </p>
                        <button
                            onClick={handleApprove}
                            disabled={approving}
                            className="btn-primary w-full"
                        >
                            {approving ? "Approving..." : "Approve This Alternative"}
                        </button>
                    </div>
                </div>
            )}

            {/* Timetable Modal */}
            {viewModalOpen && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" onClick={() => setViewModalOpen(false)}>
                    <div className="bg-background rounded-lg max-w-6xl w-full max-h-[90vh] overflow-auto" onClick={(e) => e.stopPropagation()}>
                        <div className="sticky top-0 bg-background border-b p-4 flex items-center justify-between">
                            <h3 className="text-xl font-semibold">
                                {viewingTimetable?.title || 'Timetable'}
                            </h3>
                            <button onClick={() => setViewModalOpen(false)} className="text-2xl hover:text-primary">
                                ×
                            </button>
                        </div>

                        <div className="p-6">
                            {loadingTimetable ? (
                                <div className="text-center py-12">
                                    <div className="flex justify-center mb-4">
                                        <Loader2 className="h-10 w-10 animate-spin text-primary" />
                                    </div>
                                    <p>Loading timetable...</p>
                                </div>
                            ) : (
                                <div className="overflow-x-auto">
                                    <table className="w-full border-collapse">
                                        <thead>
                                            <tr className="bg-muted">
                                                <th className="border p-3 text-left">Day</th>
                                                {Array.from({ length: config.lectures_per_day || 6 }, (_, i) => (
                                                    <th key={i} className="border p-3 text-center">
                                                        L{i + 1}
                                                    </th>
                                                ))}
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {(config.working_days || ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']).map((day: string) => (
                                                <tr key={day}>
                                                    <td className="border p-3 font-semibold bg-muted/50">{day}</td>
                                                    {Array.from({ length: config.lectures_per_day || 6 }, (_, lectureNum) => {
                                                        const cell = timetableCells.find(
                                                            (c) => c.day === day && c.lecture_number === lectureNum + 1
                                                        );
                                                        return <td
                                                            key={lectureNum}
                                                            className={`border p-2 text-center text-sm ${cell?.is_break
                                                                ? 'bg-yellow-50'
                                                                : cell?.is_lab
                                                                    ? 'bg-blue-50'
                                                                    : cell
                                                                        ? 'bg-green-50'
                                                                        : ''
                                                                }`}
                                                        >
                                                            {cell?.is_break ? (
                                                                <div className="font-medium flex items-center justify-center gap-1">
                                                                    <Coffee className="h-4 w-4" /> Lunch
                                                                </div>
                                                            ) : cell ? (
                                                                <div>
                                                                    <div className="font-medium">{cell.subject_name || cell.subject}</div>
                                                                    <div className="text-xs text-muted">{cell.faculty_name || cell.faculty}</div>
                                                                    <div className="text-xs text-muted">{cell.room_code || cell.room}</div>
                                                                </div>
                                                            ) : (
                                                                <div className="text-muted">-</div>
                                                            )}
                                                        </td>;
                                                    })}
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
