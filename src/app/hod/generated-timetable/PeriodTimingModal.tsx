
import React, { useState, useEffect } from "react";
import { X, Clock, Save } from "lucide-react";

interface PeriodTimingModalProps {
    isOpen: boolean;
    onClose: () => void;
    periods: number[];
    initialTimings: Record<number, string>;
    onSave: (timings: Record<number, string>) => Promise<void>;
}

export default function PeriodTimingModal({
    isOpen,
    onClose,
    periods,
    initialTimings,
    onSave,
}: PeriodTimingModalProps) {
    const [timings, setTimings] = useState<Record<number, string>>({});
    const [saving, setSaving] = useState(false);

    useEffect(() => {
        if (isOpen) {
            setTimings(initialTimings || {});
        }
    }, [isOpen, initialTimings]);

    const handleChange = (period: number, value: string) => {
        setTimings((prev) => ({
            ...prev,
            [period]: value,
        }));
    };

    const handleSave = async () => {
        setSaving(true);
        try {
            await onSave(timings);
            onClose();
        } catch (error) {
            console.error("Failed to save timings:", error);
            alert("Failed to save timings");
        } finally {
            setSaving(false);
        }
    };

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
            <div className="bg-white rounded-xl shadow-xl max-w-lg w-full max-h-[90vh] flex flex-col">
                <div className="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50 rounded-t-xl">
                    <h3 className="font-semibold text-lg flex items-center gap-2">
                        <Clock className="h-5 w-5 text-indigo-600" />
                        Configure Class Timings
                    </h3>
                    <button
                        onClick={onClose}
                        className="text-gray-400 hover:text-gray-600 transition-colors p-1"
                    >
                        <X className="h-5 w-5" />
                    </button>
                </div>

                <div className="p-6 overflow-y-auto flex-1">
                    <p className="text-sm text-muted mb-4">
                        Set the start and end times for each period. These will be displayed
                        in the timetable view and exported files.
                        <br />
                        <span className="text-xs opacity-70">
                            Format example: "09:00 - 10:00" or "9:00 AM - 10:00 AM"
                        </span>
                    </p>

                    <div className="space-y-3">
                        {periods.map((p) => (
                            <div key={p} className="flex items-center gap-4">
                                <div className="w-20 font-medium text-gray-700 text-sm">
                                    Period {p}
                                </div>
                                <input
                                    type="text"
                                    placeholder="e.g. 09:00 - 10:00"
                                    className="input flex-1 text-sm py-1.5"
                                    value={timings[p] || ""}
                                    onChange={(e) => handleChange(p, e.target.value)}
                                />
                            </div>
                        ))}
                    </div>
                </div>

                <div className="p-4 border-t border-gray-100 bg-gray-50 rounded-b-xl flex justify-end gap-2">
                    <button
                        onClick={onClose}
                        className="px-4 py-2 text-sm font-medium text-gray-600 hover:text-gray-800 transition-colors"
                        disabled={saving}
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleSave}
                        disabled={saving}
                        className="px-4 py-2 text-sm font-medium bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors flex items-center gap-2 disabled:opacity-50"
                    >
                        {saving ? (
                            "Saving..."
                        ) : (
                            <>
                                <Save className="h-4 w-4" /> Save Timings
                            </>
                        )}
                    </button>
                </div>
            </div>
        </div>
    );
}
