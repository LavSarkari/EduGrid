"use client";

import { useState, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { timetablesAPI } from "@/lib/api";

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

export default function TimetableComparisonPage() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const [alternatives, setAlternatives] = useState<Alternative[]>([]);
    const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [selectedId, setSelectedId] = useState<number | null>(null);
    const [approving, setApproving] = useState(false);

    useEffect(() => {
        loadComparisonData();
    }, []);

    const loadComparisonData = async () => {
        const batchId = searchParams.get("batch_id");
        const semester = searchParams.get("semester");
        const configStr = searchParams.get("config");

        if (!batchId || !semester) {
            setError("Missing batch or semester information");
            setLoading(false);
            return;
        }

        try {
            let config = {};
            if (configStr) {
                try {
                    config = JSON.parse(decodeURIComponent(configStr));
                } catch (e) {
                    console.error("Failed to parse config", e);
                }
            }

            const result = await timetablesAPI.generateAlternatives({
                batch_id: parseInt(batchId),
                semester: parseInt(semester),
                num_alternatives: 4,
                config: {
                    ...config,
                    break_periods: [3], // Default break if not in config
                    max_iterations: 1000,
                },
            });

            setAlternatives(result.alternatives);
            setRecommendations(result.comparison_data.recommendations);

            // Auto-select best alternative
            const bestRec = result.comparison_data.recommendations.find(r => r.type === 'best_overall');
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

    if (loading) {
        return (
            <div className="card max-w-2xl mx-auto">
                <div className="card-content text-center py-12">
                    <div className="text-4xl mb-4">⏳</div>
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
                    <div className="text-5xl mb-4">❌</div>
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
                                <span>{rec.type === 'best_overall' ? '⭐' : rec.type === 'zero_conflicts' ? '✨' : '⚖️'}</span>
                                <div>
                                    <strong>{rec.type.replace('_', ' ').toUpperCase()}</strong>: Alternative {rec.alternative}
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
                                {isSelected && <span className="text-primary">✓</span>}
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
                                    <div>{alt.conflict_count === 0 ? "✓" : "⚠️"} {alt.conflict_count} Conflicts</div>
                                    <div>⚖️ Balance: {alt.workload_balance.toFixed(1)}</div>
                                    <div>📊 {alt.constraint_satisfaction_rate.toFixed(0)}% Satisfied</div>
                                    <div>🏫 {alt.room_utilization_percentage.toFixed(0)}% Rooms</div>
                                </div>

                                <div className="text-xs text-muted border-t pt-2">
                                    {alt.avg_gaps_per_day.toFixed(1)} gaps/day avg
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
        </div>
    );
}
