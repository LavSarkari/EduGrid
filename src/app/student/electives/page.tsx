"use client";

import { useState, useEffect } from "react";
import { studentAPI } from "@/lib/api";

export default function ElectivePage() {
    const [baskets, setBaskets] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [success, setSuccess] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);

    // State for selections: { [basketId]: subjectId }
    const [selections, setSelections] = useState<Record<number, number>>({});

    useEffect(() => {
        loadElectives();
    }, []);

    const loadElectives = async () => {
        try {
            const data = await studentAPI.getAvailableElectives();
            setBaskets(Array.isArray(data) ? data : []);
        } catch (err) {
            console.error(err);
            setError("Failed to load elective options.");
        } finally {
            setLoading(false);
        }
    };

    const handleSelect = (basketId: number, subjectId: number) => {
        setSelections(prev => ({
            ...prev,
            [basketId]: subjectId
        }));
        // Reset messages on change
        setSuccess(null);
        setError(null);
    };

    const submitPreference = async (basketId: number) => {
        const subjectId = selections[basketId];
        if (!subjectId) return;

        setSubmitting(true);
        setError(null);
        setSuccess(null);

        try {
            // API Call
            await studentAPI.selectElective(basketId, subjectId);
            setSuccess(`Successfully enrolled in Basket ${basketId}!`);
        } catch (err: any) {
            setError(err.message || "Failed to save selection.");
        } finally {
            setSubmitting(false);
        }
    };

    if (loading) {
        return <div className="p-8 text-center text-muted">Loading available electives...</div>;
    }

    return (
        <div className="max-w-4xl mx-auto space-y-8">
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Elective Registration</h1>
                <p className="text-gray-500">Select one subject from each available basket.</p>
            </div>

            {success && (
                <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-xl animate-in fade-in slide-in-from-top-2">
                    ✅ {success}
                </div>
            )}
            {error && (
                <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl animate-in fade-in slide-in-from-top-2">
                    ⚠️ {error}
                </div>
            )}

            {baskets.length === 0 ? (
                <div className="card p-8 text-center text-muted">
                    No elective options available for you at this time.
                </div>
            ) : (
                <div className="space-y-6">
                    {baskets.map((basket) => (
                        <div key={basket.id} className="card overflow-hidden">
                            <div className="bg-gray-50/50 px-6 py-4 border-b border-border flex justify-between items-center">
                                <h2 className="font-semibold text-gray-800">{basket.name}</h2>
                                <span className="text-xs font-mono text-gray-400">ID: {basket.id}</span>
                            </div>

                            <div className="p-6">
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {basket.subjects.map((subject: any) => {
                                        const isFull = subject.seats === 0;
                                        const isSelected = selections[basket.id] === subject.id;

                                        return (
                                            <div
                                                key={subject.id}
                                                onClick={() => !isFull && handleSelect(basket.id, subject.id)}
                                                className={`
                          relative border rounded-xl p-4 cursor-pointer transition-all duration-200
                          ${isFull
                                                        ? "bg-gray-50 border-gray-100 opacity-60 cursor-not-allowed"
                                                        : isSelected
                                                            ? "border-primary bg-primary/5 shadow-md shadow-primary/10 ring-1 ring-primary"
                                                            : "border-gray-200 hover:border-blue-300 hover:shadow-sm"
                                                    }
                        `}
                                            >
                                                <div className="flex justify-between items-start mb-2">
                                                    <div className="font-medium text-gray-900">{subject.name}</div>
                                                    {isSelected && <span className="text-primary text-xl">✓</span>}
                                                </div>

                                                <div className="flex justify-between items-center text-sm">
                                                    <span className="font-mono text-gray-500 text-xs">{subject.code}</span>
                                                    <span className={`px-2 py-0.5 rounded-md text-xs font-medium ${isFull ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"}`}>
                                                        {isFull ? "FULL" : `${subject.seats} seats`}
                                                    </span>
                                                </div>
                                            </div>
                                        );
                                    })}
                                </div>

                                <div className="mt-6 flex justify-end">
                                    <button
                                        onClick={() => submitPreference(basket.id)}
                                        disabled={submitting || !selections[basket.id]}
                                        className="btn-primary"
                                    >
                                        {submitting ? "Saving..." : "Confirm Selection"}
                                    </button>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
