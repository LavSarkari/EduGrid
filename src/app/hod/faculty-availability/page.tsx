"use client";

import { useState, useEffect } from "react";
import { facultyAPI } from "@/lib/api";

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const PERIODS = [1, 2, 3, 4, 5, 6, 7, 8];

export default function FacultyAvailabilityPage() {
    const [faculty, setFaculty] = useState<any[]>([]);
    const [selectedFaculty, setSelectedFaculty] = useState<number | null>(null);
    const [availability, setAvailability] = useState<any[]>([]);
    const [constraints, setConstraints] = useState<any | null>(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);

    useEffect(() => {
        loadFaculty();
    }, []);

    useEffect(() => {
        if (selectedFaculty) {
            loadAvailabilityData();
        }
    }, [selectedFaculty]);

    const loadFaculty = async () => {
        try {
            const data = await facultyAPI.getAll();
            setFaculty(Array.isArray(data) ? data : []);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const loadAvailabilityData = async () => {
        if (!selectedFaculty) return;

        try {
            const [availData, constraintData] = await Promise.all([
                facultyAPI.getAvailability(selectedFaculty),
                facultyAPI.getWorkloadConstraints(selectedFaculty),
            ]);

            setAvailability(Array.isArray(availData) ? availData : []);
            setConstraints(Array.isArray(constraintData) && constraintData.length > 0 ? constraintData[0] : null);
        } catch (err) {
            console.error(err);
        }
    };

    const isSlotUnavailable = (day: string, period: number): boolean => {
        return availability.some(
            (a) => a.day === day && a.period === period && a.status === 'unavailable'
        );
    };

    const toggleSlotAvailability = async (day: string, period: number) => {
        if (!selectedFaculty) return;

        const existing = availability.find(
            (a) => a.day === day && a.period === period && a.status === 'unavailable'
        );

        setSaving(true);
        try {
            if (existing) {
                await facultyAPI.deleteAvailability(existing.id);
            } else {
                await facultyAPI.createAvailability({
                    faculty: selectedFaculty,
                    day,
                    period,
                    status: 'unavailable',
                    reason: 'Set by HOD',
                });
            }
            await loadAvailabilityData();
        } catch (err: any) {
            alert(err.message || 'Failed to update availability');
        } finally {
            setSaving(false);
        }
    };

    const handleConstraintChange = (field: string, value: any) => {
        setConstraints((prev: any) => ({
            ...prev,
            [field]: value,
        }));
    };

    const saveConstraints = async () => {
        if (!selectedFaculty) return;

        setSaving(true);
        try {
            if (constraints?.id) {
                await facultyAPI.updateWorkloadConstraints(constraints.id, constraints);
            } else {
                await facultyAPI.createDefaultConstraints(selectedFaculty);
                await loadAvailabilityData();
            }
            alert('Workload constraints saved successfully!');
        } catch (err: any) {
            alert(err.message || 'Failed to save constraints');
        } finally {
            setSaving(false);
        }
    };

    return (
        <div className="space-y-6">
            <div>
                <h2 className="text-2xl font-semibold">Faculty Availability</h2>
                <p className="text-sm text-muted mt-1">
                    Manage faculty unavailability and workload constraints
                </p>
            </div>

            {/* Faculty Selection */}
            <div className="card">
                <div className="card-header">Select Faculty</div>
                <div className="card-content">
                    {loading ? (
                        <p className="text-muted">Loading faculty...</p>
                    ) : faculty.length > 0 ? (
                        <select
                            className="input w-full"
                            value={selectedFaculty || ''}
                            onChange={(e) => setSelectedFaculty(parseInt(e.target.value) || null)}
                        >
                            <option value="">-- Select Faculty Member --</option>
                            {faculty.map((f) => (
                                <option key={f.id} value={f.id}>
                                    {f.name} ({f.rank || 'Lecturer'})
                                </option>
                            ))}
                        </select>
                    ) : (
                        <p className="text-muted">No faculty found. Add faculty in Edit Data page.</p>
                    )}
                </div>
            </div>

            {selectedFaculty && (
                <>
                    {/* Availability Matrix */}
                    <div className="card">
                        <div className="card-header">
                            Unavailable Slots
                            <span className="text-sm font-normal text-muted ml-2">
                                (Click to toggle)
                            </span>
                        </div>
                        <div className="card-content overflow-x-auto">
                            <table className="w-full text-sm border-collapse">
                                <thead>
                                    <tr>
                                        <th className="border border-border p-2 bg-gray-50">Period</th>
                                        {DAYS.map((day) => (
                                            <th key={day} className="border border-border p-2 bg-gray-50">
                                                {day}
                                            </th>
                                        ))}
                                    </tr>
                                </thead>
                                <tbody>
                                    {PERIODS.map((period) => (
                                        <tr key={period}>
                                            <td className="border border-border p-2 text-center font-medium bg-gray-50">
                                                P{period}
                                            </td>
                                            {DAYS.map((day) => {
                                                const unavailable = isSlotUnavailable(day, period);
                                                return (
                                                    <td
                                                        key={`${day}-${period}`}
                                                        className={`border border-border p-2 text-center cursor-pointer transition-colors ${unavailable
                                                                ? 'bg-red-100 hover:bg-red-200'
                                                                : 'bg-green-50 hover:bg-green-100'
                                                            } ${saving ? 'opacity-50 cursor-wait' : ''}`}
                                                        onClick={() => !saving && toggleSlotAvailability(day, period)}
                                                    >
                                                        {unavailable ? '✗ Unavailable' : '✓ Available'}
                                                    </td>
                                                );
                                            })}
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>

                    {/* Workload Constraints */}
                    <div className="card">
                        <div className="card-header">Workload Constraints</div>
                        <div className="card-content space-y-4">
                            {constraints ? (
                                <>
                                    <div className="grid grid-cols-3 gap-4">
                                        <div>
                                            <label className="text-sm font-medium">Min Hours/Week</label>
                                            <input
                                                type="number"
                                                min="0"
                                                max="40"
                                                className="input w-full mt-1"
                                                value={constraints.min_hours_per_week || 12}
                                                onChange={(e) =>
                                                    handleConstraintChange('min_hours_per_week', parseInt(e.target.value) || 0)
                                                }
                                            />
                                        </div>
                                        <div>
                                            <label className="text-sm font-medium">Max Hours/Week</label>
                                            <input
                                                type="number"
                                                min="0"
                                                max="40"
                                                className="input w-full mt-1"
                                                value={constraints.max_hours_per_week || 18}
                                                onChange={(e) =>
                                                    handleConstraintChange('max_hours_per_week', parseInt(e.target.value) || 0)
                                                }
                                            />
                                        </div>
                                        <div>
                                            <label className="text-sm font-medium">Preferred Hours/Week</label>
                                            <input
                                                type="number"
                                                min="0"
                                                max="40"
                                                className="input w-full mt-1"
                                                value={constraints.preferred_hours_per_week || 15}
                                                onChange={(e) =>
                                                    handleConstraintChange('preferred_hours_per_week', parseInt(e.target.value) || 0)
                                                }
                                            />
                                        </div>
                                    </div>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <label className="text-sm font-medium">Max Hours/Day</label>
                                            <input
                                                type="number"
                                                min="1"
                                                max="8"
                                                className="input w-full mt-1"
                                                value={constraints.max_hours_per_day || 6}
                                                onChange={(e) =>
                                                    handleConstraintChange('max_hours_per_day', parseInt(e.target.value) || 0)
                                                }
                                            />
                                        </div>
                                        <div>
                                            <label className="text-sm font-medium">Max Consecutive Periods</label>
                                            <input
                                                type="number"
                                                min="1"
                                                max="6"
                                                className="input w-full mt-1"
                                                value={constraints.max_consecutive_periods || 3}
                                                onChange={(e) =>
                                                    handleConstraintChange('max_consecutive_periods', parseInt(e.target.value) || 0)
                                                }
                                            />
                                        </div>
                                    </div>

                                    <button
                                        className="btn-primary"
                                        onClick={saveConstraints}
                                        disabled={saving}
                                    >
                                        {saving ? 'Saving...' : 'Save Constraints'}
                                    </button>
                                </>
                            ) : (
                                <div>
                                    <p className="text-muted mb-4">No workload constraints set for this faculty.</p>
                                    <button
                                        className="btn-primary"
                                        onClick={saveConstraints}
                                        disabled={saving}
                                    >
                                        {saving ? 'Creating...' : 'Create Default Constraints'}
                                    </button>
                                </div>
                            )}
                        </div>
                    </div>
                </>
            )}
        </div>
    );
}
