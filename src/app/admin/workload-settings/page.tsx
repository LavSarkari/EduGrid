"use client";

import { useState, useEffect } from "react";
import { rankWorkloadAPI } from "@/lib/api";

export default function WorkloadSettingsPage() {
    const [workloads, setWorkloads] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [editingId, setEditingId] = useState<number | null>(null);
    const [editForm, setEditForm] = useState<any>({});

    useEffect(() => {
        loadWorkloads();
    }, []);

    const loadWorkloads = async () => {
        try {
            const data = await rankWorkloadAPI.getAll();
            setWorkloads(Array.isArray(data) ? data : []);
        } catch (err) {
            console.error("Failed to load workloads:", err);
        } finally {
            setLoading(false);
        }
    };

    const handleEdit = (item: any) => {
        setEditingId(item.id);
        setEditForm(item);
    };

    const handleCancel = () => {
        setEditingId(null);
        setEditForm({});
    };

    const handleSave = async () => {
        try {
            await rankWorkloadAPI.update(editingId!, editForm);
            setEditingId(null);
            loadWorkloads();
        } catch (err: any) {
            alert(err.message || "Failed to update");
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <h2 className="text-2xl font-semibold">Workload Settings (NEP 2020)</h2>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm text-blue-800">
                <p><strong>Note:</strong> These settings define the default workload limits for faculty based on their rank.
                    1 Workload Unit = 1 Period (Lecture/Lab/Tutorial).</p>
            </div>

            <div className="card">
                <div className="card-header">Rank-wise Workload Limits</div>
                <div className="card-content">
                    {loading ? (
                        <div className="text-center py-8 text-muted">Loading...</div>
                    ) : (
                        <div className="overflow-x-auto">
                            <table className="w-full text-sm">
                                <thead className="text-left text-muted bg-gray-50">
                                    <tr className="border-b border-border">
                                        <th className="py-3 px-4">Rank</th>
                                        <th className="py-3 px-4">Min Hours/Week</th>
                                        <th className="py-3 px-4">Target Hours/Week</th>
                                        <th className="py-3 px-4">Max Hours/Week</th>
                                        <th className="py-3 px-4">Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {workloads.length > 0 ? (
                                        workloads.map((w) => (
                                            <tr key={w.id} className="border-b border-border last:border-0 hover:bg-gray-50">
                                                <td className="py-3 px-4 font-medium">{w.rank}</td>
                                                <td className="py-3 px-4">
                                                    {editingId === w.id ? (
                                                        <input
                                                            type="number"
                                                            className="input w-20"
                                                            value={editForm.min_workload}
                                                            onChange={(e) => setEditForm({ ...editForm, min_workload: parseInt(e.target.value) })}
                                                        />
                                                    ) : (
                                                        w.min_workload
                                                    )}
                                                </td>
                                                <td className="py-3 px-4">
                                                    {editingId === w.id ? (
                                                        <input
                                                            type="number"
                                                            className="input w-20"
                                                            value={editForm.target_workload}
                                                            onChange={(e) => setEditForm({ ...editForm, target_workload: parseInt(e.target.value) })}
                                                        />
                                                    ) : (
                                                        <span className="font-semibold text-primary">{w.target_workload}</span>
                                                    )}
                                                </td>
                                                <td className="py-3 px-4">
                                                    {editingId === w.id ? (
                                                        <input
                                                            type="number"
                                                            className="input w-20"
                                                            value={editForm.max_workload}
                                                            onChange={(e) => setEditForm({ ...editForm, max_workload: parseInt(e.target.value) })}
                                                        />
                                                    ) : (
                                                        w.max_workload
                                                    )}
                                                </td>
                                                <td className="py-3 px-4">
                                                    {editingId === w.id ? (
                                                        <div className="flex gap-2">
                                                            <button className="text-green-600 hover:underline" onClick={handleSave}>Save</button>
                                                            <button className="text-gray-600 hover:underline" onClick={handleCancel}>Cancel</button>
                                                        </div>
                                                    ) : (
                                                        <button className="text-primary hover:underline" onClick={() => handleEdit(w)}>Edit</button>
                                                    )}
                                                </td>
                                            </tr>
                                        ))
                                    ) : (
                                        <tr>
                                            <td colSpan={5} className="text-center py-8 text-muted">
                                                No settings found. Please run the seeding script.
                                            </td>
                                        </tr>
                                    )}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
