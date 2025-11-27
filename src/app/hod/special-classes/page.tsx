"use client";

import { useState, useEffect } from "react";
import { batchesAPI, subjectsAPI } from "@/lib/api";

interface SpecialClass {
    id: number;
    batch: number;
    batch_name: string;
    subject: number;
    subject_name: string;
    teacher: number;
    teacher_name: string;
    day: string;
    lecture_number: number;
    room?: number;
    room_code?: string;
    is_lab: boolean;
    semester: number;
    notes: string;
    is_active: boolean;
}

export default function SpecialClassesPage() {
    const [specialClasses, setSpecialClasses] = useState<SpecialClass[]>([]);
    const [batches, setBatches] = useState<any[]>([]);
    const [subjects, setSubjects] = useState<any[]>([]);
    const [teachers, setTeachers] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [editingId, setEditingId] = useState<number | null>(null);

    const [formData, setFormData] = useState({
        batch: "",
        subject: "",
        teacher: "",
        day: "Mon",
        lecture_number: 1,
        room: "",
        is_lab: false,
        semester: 1,
        notes: ""
    });

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        try {
            const [specialClassesData, batchesData, subjectsData] = await Promise.all([
                fetchSpecialClasses(),
                batchesAPI.getAll(),
                subjectsAPI.getAll()
            ]);

            setBatches(Array.isArray(batchesData) ? batchesData : []);
            setSubjects(Array.isArray(subjectsData) ? subjectsData : []);

            // Load teachers
            const token = localStorage.getItem('token');
            const teachersRes = await fetch('/api/v1/teachers/', {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if (teachersRes.ok) {
                const teachersData = await teachersRes.json();
                setTeachers(Array.isArray(teachersData) ? teachersData : []);
            }
        } catch (err) {
            console.error("Failed to load data:", err);
        } finally {
            setLoading(false);
        }
    };

    const fetchSpecialClasses = async () => {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/v1/timetables/special-classes/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            const data = await response.json();
            setSpecialClasses(Array.isArray(data) ? data : []);
            return data;
        }
        return [];
    };

    const handleCreate = async () => {
        const token = localStorage.getItem('token');
        const response = await fetch('/api/v1/timetables/special-classes/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                batch: parseInt(formData.batch),
                subject: parseInt(formData.subject),
                teacher: parseInt(formData.teacher),
                day: formData.day,
                lecture_number: formData.lecture_number,
                room: formData.room ? parseInt(formData.room) : null,
                is_lab: formData.is_lab,
                semester: formData.semester,
                notes: formData.notes
            })
        });

        if (response.ok) {
            alert('Special class created successfully!');
            setShowModal(false);
            resetForm();
            fetchSpecialClasses();
        } else {
            const error = await response.json();
            alert(error.detail || 'Failed to create special class');
        }
    };

    const handleUpdate = async () => {
        if (!editingId) return;

        const token = localStorage.getItem('token');
        const response = await fetch(`/api/v1/timetables/special-classes/${editingId}/`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                batch: parseInt(formData.batch),
                subject: parseInt(formData.subject),
                teacher: parseInt(formData.teacher),
                day: formData.day,
                lecture_number: formData.lecture_number,
                room: formData.room ? parseInt(formData.room) : null,
                is_lab: formData.is_lab,
                semester: formData.semester,
                notes: formData.notes
            })
        });

        if (response.ok) {
            alert('Special class updated successfully!');
            setShowModal(false);
            setEditingId(null);
            resetForm();
            fetchSpecialClasses();
        } else {
            alert('Failed to update special class');
        }
    };

    const handleDelete = async (id: number) => {
        if (!confirm('Are you sure you want to delete this special class?')) return;

        const token = localStorage.getItem('token');
        const response = await fetch(`/api/v1/timetables/special-classes/${id}/`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            alert('Special class deleted successfully!');
            fetchSpecialClasses();
        } else {
            alert('Failed to delete special class');
        }
    };

    const openEditModal = (specialClass: SpecialClass) => {
        setEditingId(specialClass.id);
        setFormData({
            batch: specialClass.batch.toString(),
            subject: specialClass.subject.toString(),
            teacher: specialClass.teacher.toString(),
            day: specialClass.day,
            lecture_number: specialClass.lecture_number,
            room: specialClass.room?.toString() || "",
            is_lab: specialClass.is_lab,
            semester: specialClass.semester,
            notes: specialClass.notes
        });
        setShowModal(true);
    };

    const resetForm = () => {
        setFormData({
            batch: "",
            subject: "",
            teacher: "",
            day: "Mon",
            lecture_number: 1,
            room: "",
            is_lab: false,
            semester: 1,
            notes: ""
        });
    };

    if (loading) {
        return <div className="text-center py-8">Loading...</div>;
    }

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <h2 className="text-2xl font-semibold">Special Class Assignments</h2>
                <button
                    onClick={() => {
                        resetForm();
                        setEditingId(null);
                        setShowModal(true);
                    }}
                    className="btn-primary"
                >
                    + Add Special Class
                </button>
            </div>

            <div className="card">
                <div className="card-header">Priority 1: Pre-Assigned Classes</div>
                <div className="card-content">
                    <p className="text-sm text-muted mb-4">
                        These classes will be scheduled first with highest priority during timetable generation.
                    </p>

                    {specialClasses.length === 0 ? (
                        <div className="text-center py-8 text-muted">
                            No special classes defined. Click "Add Special Class" to create one.
                        </div>
                    ) : (
                        <div className="overflow-x-auto">
                            <table className="w-full">
                                <thead className="bg-gray-50 border-b">
                                    <tr>
                                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Batch</th>
                                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Subject</th>
                                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Teacher</th>
                                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Day</th>
                                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Lecture #</th>
                                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Semester</th>
                                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                                        <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y">
                                    {specialClasses.map((sc) => (
                                        <tr key={sc.id} className="hover:bg-gray-50">
                                            <td className="px-4 py-3 text-sm font-medium">{sc.batch_name}</td>
                                            <td className="px-4 py-3 text-sm">{sc.subject_name}</td>
                                            <td className="px-4 py-3 text-sm">{sc.teacher_name}</td>
                                            <td className="px-4 py-3 text-sm">{sc.day}</td>
                                            <td className="px-4 py-3 text-sm">{sc.lecture_number}</td>
                                            <td className="px-4 py-3 text-sm">Sem {sc.semester}</td>
                                            <td className="px-4 py-3 text-sm">
                                                {sc.is_lab ? (
                                                    <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs">Lab</span>
                                                ) : (
                                                    <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">Lecture</span>
                                                )}
                                            </td>
                                            <td className="px-4 py-3 text-sm text-right space-x-2">
                                                <button
                                                    onClick={() => openEditModal(sc)}
                                                    className="text-blue-600 hover:text-blue-800"
                                                >
                                                    Edit
                                                </button>
                                                <button
                                                    onClick={() => handleDelete(sc.id)}
                                                    className="text-red-600 hover:text-red-800"
                                                >
                                                    Delete
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            </div>

            {/* Add/Edit Modal */}
            {showModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 max-w-md w-full max-h-[90vh] overflow-y-auto">
                        <h3 className="text-lg font-semibold mb-4">
                            {editingId ? 'Edit Special Class' : 'Add Special Class'}
                        </h3>

                        <div className="space-y-4">
                            <div>
                                <label className="text-sm font-medium block mb-1">Batch</label>
                                <select
                                    className="input w-full"
                                    value={formData.batch}
                                    onChange={(e) => setFormData({ ...formData, batch: e.target.value })}
                                >
                                    <option value="">Select Batch</option>
                                    {batches.map(b => (
                                        <option key={b.id} value={b.id}>{b.code}</option>
                                    ))}
                                </select>
                            </div>

                            <div>
                                <label className="text-sm font-medium block mb-1">Subject</label>
                                <select
                                    className="input w-full"
                                    value={formData.subject}
                                    onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                                >
                                    <option value="">Select Subject</option>
                                    {subjects.map(s => (
                                        <option key={s.id} value={s.id}>{s.name}</option>
                                    ))}
                                </select>
                            </div>

                            <div>
                                <label className="text-sm font-medium block mb-1">Teacher</label>
                                <select
                                    className="input w-full"
                                    value={formData.teacher}
                                    onChange={(e) => setFormData({ ...formData, teacher: e.target.value })}
                                >
                                    <option value="">Select Teacher</option>
                                    {teachers.map(t => (
                                        <option key={t.id} value={t.id}>{t.name}</option>
                                    ))}
                                </select>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="text-sm font-medium block mb-1">Day</label>
                                    <select
                                        className="input w-full"
                                        value={formData.day}
                                        onChange={(e) => setFormData({ ...formData, day: e.target.value })}
                                    >
                                        {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
                                            <option key={day} value={day}>{day}</option>
                                        ))}
                                    </select>
                                </div>

                                <div>
                                    <label className="text-sm font-medium block mb-1">Lecture #</label>
                                    <input
                                        type="number"
                                        className="input w-full"
                                        value={formData.lecture_number}
                                        onChange={(e) => setFormData({ ...formData, lecture_number: parseInt(e.target.value) })}
                                        min={1}
                                        max={10}
                                    />
                                </div>
                            </div>

                            <div>
                                <label className="text-sm font-medium block mb-1">Semester</label>
                                <input
                                    type="number"
                                    className="input w-full"
                                    value={formData.semester}
                                    onChange={(e) => setFormData({ ...formData, semester: parseInt(e.target.value) })}
                                    min={1}
                                    max={8}
                                />
                            </div>

                            <div>
                                <label className="flex items-center space-x-2">
                                    <input
                                        type="checkbox"
                                        checked={formData.is_lab}
                                        onChange={(e) => setFormData({ ...formData, is_lab: e.target.checked })}
                                    />
                                    <span className="text-sm">This is a lab session</span>
                                </label>
                            </div>

                            <div>
                                <label className="text-sm font-medium block mb-1">Notes (Optional)</label>
                                <textarea
                                    className="input w-full"
                                    rows={2}
                                    value={formData.notes}
                                    onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                                    placeholder="Any special instructions..."
                                />
                            </div>
                        </div>

                        <div className="flex gap-2 mt-6">
                            <button
                                onClick={() => {
                                    setShowModal(false);
                                    setEditingId(null);
                                    resetForm();
                                }}
                                className="btn-secondary flex-1"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={editingId ? handleUpdate : handleCreate}
                                className="btn-primary flex-1"
                                disabled={!formData.batch || !formData.subject || !formData.teacher}
                            >
                                {editingId ? 'Update' : 'Create'}
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
