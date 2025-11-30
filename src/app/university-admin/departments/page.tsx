"use client";

import { useState, useEffect } from "react";
import { departmentsAPI, coursesAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { motion, AnimatePresence } from "motion/react";
import { Pencil, Trash2, X } from "lucide-react";

export default function DepartmentsManagementPage() {
    const { user } = useAuth();
    const [departments, setDepartments] = useState<any[]>([]);
    const [courses, setCourses] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    // Modal State
    const [showModal, setShowModal] = useState(false);
    const [isEditing, setIsEditing] = useState(false);
    const [selectedDeptId, setSelectedDeptId] = useState<number | null>(null);

    // Form State
    const [formError, setFormError] = useState<string>("");
    const [formData, setFormData] = useState({
        name: "",
        code: "",
        course_id: "",
    });

    useEffect(() => {
        if (user?.role === 'university_admin' && user.university_id) {
            loadData();
        }
    }, [user]);

    const loadData = async () => {
        try {
            const [deptsData, coursesData] = await Promise.all([
                departmentsAPI.getAll(user?.university_id || undefined).catch(() => []),
                coursesAPI.getAll(user?.university_id || undefined).catch(() => []),
            ]);
            setDepartments(Array.isArray(deptsData) ? deptsData : []);
            setCourses(Array.isArray(coursesData) ? coursesData : []);
        } catch (err) {
            console.error(err);
            setDepartments([]);
            setCourses([]);
        } finally {
            setLoading(false);
        }
    };

    const openCreateModal = () => {
        setIsEditing(false);
        setSelectedDeptId(null);
        setFormData({ name: "", code: "", course_id: "" });
        setFormError("");
        setShowModal(true);
    };

    const openEditModal = (dept: any) => {
        setIsEditing(true);
        setSelectedDeptId(dept.id);
        setFormData({
            name: dept.name,
            code: dept.code,
            course_id: dept.course ? dept.course.toString() : "",
        });
        setFormError("");
        setShowModal(true);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setFormError("");
        try {
            const payload = {
                university_id: user?.university_id!,
                name: formData.name,
                code: formData.code,
                course_id: formData.course_id ? parseInt(formData.course_id) : undefined,
            };

            if (isEditing && selectedDeptId) {
                await departmentsAPI.update(selectedDeptId, payload);
            } else {
                await departmentsAPI.create(payload);
            }

            setShowModal(false);
            loadData();
        } catch (err: any) {
            let errorMessage = isEditing ? "Failed to update department" : "Failed to create department";
            if (err.message) errorMessage = err.message;
            if (typeof err === 'object' && err !== null) {
                const errorObj = err as Record<string, any>;
                const firstError = Object.values(errorObj).find(v => Array.isArray(v) && v.length > 0);
                if (firstError && Array.isArray(firstError)) {
                    errorMessage = firstError[0];
                } else if (errorObj.detail) {
                    errorMessage = errorObj.detail;
                }
            }
            setFormError(errorMessage);
        }
    };

    const handleDelete = async (id: number) => {
        if (!confirm("Are you sure you want to delete this department? This action cannot be undone.")) return;
        try {
            await departmentsAPI.delete(id);
            loadData();
        } catch (err: any) {
            console.error("Failed to delete department", err);
            // If 404, it's already deleted, so just refresh
            if (err.message && err.message.includes("404")) {
                loadData();
                return;
            }
            alert("Failed to delete department. It may have associated data.");
        }
    };

    if (loading) return <div className="p-6">Loading...</div>;

    return (
        <div className="space-y-6">
            {/* Dismissible Info Note */}
            <AnimatePresence>
                <motion.div
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, height: 0 }}
                    className="bg-blue-50 border border-blue-200 rounded-xl p-4 flex gap-3 items-start relative"
                >
                    <div className="text-blue-500 mt-0.5">ℹ️</div>
                    <div className="flex-1">
                        <h4 className="font-semibold text-blue-900 text-sm">Understanding Hierarchy</h4>
                        <p className="text-sm text-blue-800 mt-1">
                            Departments (like CSE, IT) come under a Course (like B.Tech).
                            To assign an HoD, you must first create the Department here and link it to its Course.
                        </p>
                    </div>
                    <button
                        className="text-blue-400 hover:text-blue-600"
                        onClick={(e) => e.currentTarget.parentElement?.remove()}
                    >
                        <X size={18} />
                    </button>
                </motion.div>
            </AnimatePresence>

            <div className="card">
                <div className="card-header flex justify-between items-center">
                    <div>
                        <h1 className="text-2xl font-semibold">Department Management</h1>
                        <p className="text-sm text-muted">Manage departments within your university</p>
                    </div>
                    <button
                        className="btn-primary"
                        onClick={openCreateModal}
                    >
                        + Add Department
                    </button>
                </div>
                <div className="card-content">
                    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                        {Array.isArray(departments) && departments.length > 0 ? (
                            departments.map((dept) => (
                                <motion.div
                                    key={dept.id}
                                    className="card p-4 relative group"
                                    initial="idle"
                                    whileHover="hover"
                                    variants={{
                                        idle: { y: 0 },
                                        hover: { y: -2 }
                                    }}
                                    transition={{ type: "spring", stiffness: 300 }}
                                >
                                    <div className="flex justify-between items-start">
                                        <div>
                                            <h3 className="font-semibold text-lg">{dept.name}</h3>
                                            <p className="text-sm text-muted mt-1">Code: {dept.code}</p>
                                            {dept.course_name && (
                                                <p className="text-sm text-muted">Course: {dept.course_name}</p>
                                            )}
                                        </div>

                                        <div className="flex gap-2">
                                            {/* Edit Button */}
                                            <button
                                                onClick={() => openEditModal(dept)}
                                                className="p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                                                title="Edit Department"
                                            >
                                                <Pencil size={16} />
                                            </button>
                                        </div>
                                    </div>

                                    {/* Delete Button - Appears on Hover with Animation */}
                                    <motion.button
                                        variants={{
                                            idle: { opacity: 0, scale: 0.8 },
                                            hover: { opacity: 1, scale: 1 }
                                        }}
                                        transition={{ duration: 0.2 }}
                                        className="absolute -top-2 -right-2 bg-red-100 text-red-600 p-1.5 rounded-full shadow-sm"
                                        onClick={() => handleDelete(dept.id)}
                                        title="Delete Department"
                                    >
                                        <Trash2 size={16} />
                                    </motion.button>
                                </motion.div>
                            ))
                        ) : (
                            <div className="col-span-full text-center text-muted py-8">
                                No departments found. Create one to get started.
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {showModal && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="bg-white rounded-2xl p-6 max-w-md w-full mx-4"
                    >
                        <h2 className="text-xl font-semibold mb-4">
                            {isEditing ? "Edit Department" : "Create New Department"}
                        </h2>
                        {formError && (
                            <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
                                {formError}
                            </div>
                        )}
                        <form onSubmit={handleSubmit} className="space-y-4">
                            <div>
                                <label className="text-sm font-medium">Department Name *</label>
                                <input
                                    type="text"
                                    className="input w-full mt-1"
                                    value={formData.name}
                                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                                    required
                                />
                            </div>
                            <div>
                                <label className="text-sm font-medium">Department Code *</label>
                                <input
                                    type="text"
                                    className="input w-full mt-1"
                                    value={formData.code}
                                    onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                                    required
                                />
                            </div>
                            <div>
                                <label className="text-sm font-medium">Associated Course (Optional)</label>
                                <select
                                    className="input w-full mt-1"
                                    value={formData.course_id}
                                    onChange={(e) => setFormData({ ...formData, course_id: e.target.value })}
                                >
                                    <option value="">Select a course...</option>
                                    {courses.map((c) => (
                                        <option key={c.id} value={c.id}>{c.name} ({c.code})</option>
                                    ))}
                                </select>
                                <p className="text-xs text-muted mt-1">Link this department to a specific course</p>
                            </div>
                            <div className="flex gap-3 pt-4">
                                <button
                                    type="button"
                                    className="btn-secondary flex-1"
                                    onClick={() => {
                                        setShowModal(false);
                                        setFormError("");
                                    }}
                                >
                                    Cancel
                                </button>
                                <button type="submit" className="btn-primary flex-1">
                                    {isEditing ? "Update" : "Create"}
                                </button>
                            </div>
                        </form>
                    </motion.div>
                </div>
            )}
        </div>
    );
}
