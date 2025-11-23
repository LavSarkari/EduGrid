"use client";

import { useState, useEffect } from "react";
import { useAuth } from "@/lib/hooks/useAuth";

interface Teacher {
    id: number;
    email: string;
    username: string;
    first_name: string;
    last_name: string;
    full_name: string;
    is_active: boolean;
    faculty_id: number;
    departments: string[];
    department_count: number;
}

export default function TeacherManagementPage() {
    const { user } = useAuth();
    const [teachers, setTeachers] = useState<Teacher[]>([]);
    const [loading, setLoading] = useState(true);
    const [showCreateModal, setShowCreateModal] = useState(false);
    const [editingTeacher, setEditingTeacher] = useState<Teacher | null>(null);
    const [formData, setFormData] = useState({
        email: "",
        username: "",
        password: "",
        password2: "",
        first_name: "",
        last_name: "",
    });
    const [formError, setFormError] = useState("");
    const [successMessage, setSuccessMessage] = useState("");

    useEffect(() => {
        if (user?.role === 'hod') {
            loadTeachers();
        }
    }, [user]);

    const loadTeachers = async () => {
        setLoading(true);
        try {
            const token = localStorage.getItem('access_token');
            const response = await fetch('http://localhost:8000/api/v1/accounts/teachers/', {
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                credentials: 'include'
            });

            if (response.ok) {
                const data = await response.json();
                setTeachers(Array.isArray(data) ? data : []);
            } else {
                const error = await response.json();
                alert(error.detail || 'Failed to load teachers');
            }
        } catch (err) {
            console.error('Error loading teachers:', err);
            alert('Failed to load teachers');
        } finally {
            setLoading(false);
        }
    };

    const handleCreate = async (e: React.FormEvent) => {
        e.preventDefault();
        setFormError("");
        setSuccessMessage("");

        // Validation
        if (!formData.email || !formData.password || !formData.password2) {
            setFormError("Email, password, and confirmation are required");
            return;
        }

        if (formData.password !== formData.password2) {
            setFormError("Passwords do not match");
            return;
        }

        if (formData.password.length < 8) {
            setFormError("Password must be at least 8 characters long");
            return;
        }

        try {
            const token = localStorage.getItem('access_token');
            const response = await fetch('http://localhost:8000/api/v1/accounts/teachers/create/', {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify(formData)
            });

            const data = await response.json();

            if (response.ok) {
                if (data.existing_teacher) {
                    setSuccessMessage(`✅ Teacher "${formData.email}" added to your department!\n(Already existed in other departments)`);
                } else {
                    setSuccessMessage(`✅ Teacher created successfully!\n\n📧 Login Credentials:\nEmail: ${formData.email}\nPassword: ${formData.password}\n\n⚠️ Please share these credentials with the teacher.`);
                }
                setShowCreateModal(false);
                resetForm();
                loadTeachers();

                // Show success for 5 seconds
                setTimeout(() => setSuccessMessage(""), 5000);
            } else {
                setFormError(data.detail || 'Failed to create teacher');
            }
        } catch (err: any) {
            setFormError(err.message || 'An error occurred');
            console.error('Error creating teacher:', err);
        }
    };

    const handleUpdate = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!editingTeacher) return;

        setFormError("");

        try {
            const token = localStorage.getItem('access_token');
            const response = await fetch(`http://localhost:8000/api/v1/accounts/teachers/${editingTeacher.faculty_id}/`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify({
                    email: formData.email,
                    first_name: formData.first_name,
                    last_name: formData.last_name,
                })
            });

            if (response.ok) {
                alert('Teacher updated successfully');
                setEditingTeacher(null);
                resetForm();
                loadTeachers();
            } else {
                const data = await response.json();
                setFormError(data.detail || 'Failed to update teacher');
            }
        } catch (err: any) {
            setFormError(err.message || 'An error occurred');
        }
    };

    const handleRemove = async (faculty_id: number, teacher_name: string, dept_count: number) => {
        const message = dept_count > 1
            ? `Remove "${teacher_name}" from your department?\n\nNote: They will still be active in ${dept_count - 1} other department(s).`
            : `Remove "${teacher_name}" from your department?\n\nNote: This will deactivate their account as this is their only department.`;

        if (!confirm(message)) return;

        try {
            const token = localStorage.getItem('access_token');
            const response = await fetch(`http://localhost:8000/api/v1/accounts/teachers/${faculty_id}/remove/`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${token}`
                },
                credentials: 'include'
            });

            if (response.ok) {
                const data = await response.json();
                alert(data.detail);
                loadTeachers();
            } else {
                const data = await response.json();
                alert(data.detail || 'Failed to remove teacher');
            }
        } catch (err) {
            console.error('Error removing teacher:', err);
            alert('An error occurred');
        }
    };

    const resetForm = () => {
        setFormData({
            email: "",
            username: "",
            password: "",
            password2: "",
            first_name: "",
            last_name: "",
        });
        setFormError("");
    };

    const openEditModal = (teacher: Teacher) => {
        setEditingTeacher(teacher);
        setFormData({
            email: teacher.email,
            username: teacher.username,
            password: "",
            password2: "",
            first_name: teacher.first_name || "",
            last_name: teacher.last_name || "",
        });
    };

    if (loading) return <div className="p-6">Loading...</div>;

    return (
        <div className="space-y-6">
            {/* Success Message */}
            {successMessage && (
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <pre className="text-green-700 text-sm whitespace-pre-wrap font-mono">
                        {successMessage}
                    </pre>
                </div>
            )}

            <div className="card">
                <div className="card-header flex justify-between items-center">
                    <div>
                        <h1 className="text-2xl font-semibold">Teacher Management</h1>
                        <p className="text-sm text-muted">Manage teachers in your department</p>
                    </div>
                    <button
                        className="btn-primary"
                        onClick={() => {
                            resetForm();
                            setEditingTeacher(null);
                            setShowCreateModal(true);
                        }}
                    >
                        + Add Teacher
                    </button>
                </div>

                <div className="card-content">
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-border">
                                    <th className="text-left p-3">Name</th>
                                    <th className="text-left p-3">Email</th>
                                    <th className="text-left p-3">Username</th>
                                    <th className="text-left p-3">Departments</th>
                                    <th className="text-left p-3">Status</th>
                                    <th className="text-left p-3">Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {teachers.length > 0 ? (
                                    teachers.map((teacher) => (
                                        <tr key={teacher.faculty_id} className="border-b border-border hover:bg-gray-50">
                                            <td className="p-3">{teacher.full_name || `${teacher.first_name} ${teacher.last_name}`}</td>
                                            <td className="p-3">{teacher.email}</td>
                                            <td className="p-3 text-sm text-gray-600">{teacher.username}</td>
                                            <td className="p-3">
                                                <div className="flex items-center gap-2">
                                                    <span className="text-sm">{teacher.department_count} dept(s)</span>
                                                    {teacher.department_count > 1 && (
                                                        <span className="px-2 py-0.5 bg-purple-100 text-purple-700 text-xs rounded">
                                                            Multi-Dept
                                                        </span>
                                                    )}
                                                </div>
                                                <div className="text-xs text-gray-500 mt-1">
                                                    {teacher.departments.join(', ')}
                                                </div>
                                            </td>
                                            <td className="p-3">
                                                <span className={`px-2 py-1 rounded text-xs ${teacher.is_active ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"
                                                    }`}>
                                                    {teacher.is_active ? "Active" : "Inactive"}
                                                </span>
                                            </td>
                                            <td className="p-3">
                                                <div className="flex gap-2">
                                                    <button
                                                        className="text-sm text-primary hover:underline"
                                                        onClick={() => openEditModal(teacher)}
                                                    >
                                                        Edit
                                                    </button>
                                                    <button
                                                        className="text-sm text-red-600 hover:underline"
                                                        onClick={() => handleRemove(teacher.faculty_id, teacher.full_name, teacher.department_count)}
                                                    >
                                                        Remove
                                                    </button>
                                                </div>
                                            </td>
                                        </tr>
                                    ))
                                ) : (
                                    <tr>
                                        <td colSpan={6} className="p-6 text-center text-muted">
                                            No teachers found. Add one to get started.
                                        </td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            {/* Create/Edit Modal */}
            {(showCreateModal || editingTeacher) && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-2xl p-6 max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto">
                        <h2 className="text-xl font-semibold mb-4">
                            {editingTeacher ? "Edit Teacher" : "Add New Teacher"}
                        </h2>

                        <form onSubmit={editingTeacher ? handleUpdate : handleCreate} className="space-y-4">
                            {formError && (
                                <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm">
                                    {formError}
                                </div>
                            )}

                            <div>
                                <label className="text-sm font-medium">Email *</label>
                                <input
                                    type="email"
                                    className="input w-full mt-1"
                                    value={formData.email}
                                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                                    required
                                />
                                <p className="text-xs text-gray-500 mt-1">
                                    {!editingTeacher && "If teacher exists, they'll be added to your department"}
                                </p>
                            </div>

                            {!editingTeacher && (
                                <>
                                    <div>
                                        <label className="text-sm font-medium">Username</label>
                                        <input
                                            type="text"
                                            className="input w-full mt-1"
                                            value={formData.username}
                                            onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                                            placeholder="Auto-generated from email if empty"
                                        />
                                    </div>

                                    <div>
                                        <label className="text-sm font-medium">Password *</label>
                                        <input
                                            type="password"
                                            className="input w-full mt-1"
                                            value={formData.password}
                                            onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                                            required
                                            minLength={8}
                                        />
                                        <p className="text-xs text-gray-500 mt-1">Minimum 8 characters</p>
                                    </div>

                                    <div>
                                        <label className="text-sm font-medium">Confirm Password *</label>
                                        <input
                                            type="password"
                                            className="input w-full mt-1"
                                            value={formData.password2}
                                            onChange={(e) => setFormData({ ...formData, password2: e.target.value })}
                                            required
                                            minLength={8}
                                        />
                                    </div>

                                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                                        <p className="text-sm text-blue-700">
                                            ℹ️ <strong>Auto-Assigned:</strong> University and Department from your profile
                                        </p>
                                    </div>
                                </>
                            )}

                            <div>
                                <label className="text-sm font-medium">First Name</label>
                                <input
                                    type="text"
                                    className="input w-full mt-1"
                                    value={formData.first_name}
                                    onChange={(e) => setFormData({ ...formData, first_name: e.target.value })}
                                />
                            </div>

                            <div>
                                <label className="text-sm font-medium">Last Name</label>
                                <input
                                    type="text"
                                    className="input w-full mt-1"
                                    value={formData.last_name}
                                    onChange={(e) => setFormData({ ...formData, last_name: e.target.value })}
                                />
                            </div>

                            <div className="flex gap-3 pt-4">
                                <button
                                    type="button"
                                    className="btn-secondary flex-1"
                                    onClick={() => {
                                        setShowCreateModal(false);
                                        setEditingTeacher(null);
                                        setFormError("");
                                        resetForm();
                                    }}
                                >
                                    Cancel
                                </button>
                                <button type="submit" className="btn-primary flex-1">
                                    {editingTeacher ? "Update" : "Create"}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
