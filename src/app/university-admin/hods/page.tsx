"use client";

import { useState, useEffect } from "react";
import { hodManagementAPI, coursesAPI, departmentsAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";

export default function HoDManagementPage() {
  const { user } = useAuth();
  const [hods, setHods] = useState<any[]>([]);
  const [courses, setCourses] = useState<any[]>([]);
  const [departments, setDepartments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [editingHod, setEditingHod] = useState<any>(null);
  const [formData, setFormData] = useState({
    email: "",
    username: "",
    password: "",
    password2: "",
    first_name: "",
    last_name: "",
    department_id: "",
  });
  const [assignDept, setAssignDept] = useState<Record<number, string>>({});

  useEffect(() => {
    if (user?.role === 'university_admin' && user.university_id) {
      loadData();
    }
  }, [user]);

  const loadData = async () => {
    try {
      const [hodsData, coursesData, deptsData] = await Promise.all([
        hodManagementAPI.getAll().catch(() => []),
        coursesAPI.getAll(user?.university_id || undefined).catch(() => []),
        departmentsAPI.getAll(user?.university_id || undefined).catch(() => []),
      ]);
      // Ensure arrays are always arrays
      setHods(Array.isArray(hodsData) ? hodsData : []);
      // initialize assignDept mapping from loaded hods
      const mapping: Record<number, string> = {};
      (Array.isArray(hodsData) ? hodsData : []).forEach((h: any) => {
        mapping[h.id] = h.department_id ? String(h.department_id) : "";
      });
      setAssignDept(mapping);
      setCourses(Array.isArray(coursesData) ? coursesData : []);
      setDepartments(Array.isArray(deptsData) ? deptsData : []);
    } catch (err) {
      console.error(err);
      // Set empty arrays on error
      setHods([]);
      setCourses([]);
      setDepartments([]);
    } finally {
      setLoading(false);
    }
  };

  const [formError, setFormError] = useState<string>("");

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError("");

    // Validate password fields
    if (!formData.password || !formData.password2) {
      setFormError("Password and confirmation are required");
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
      const payload: any = {
        email: formData.email,
        username: formData.username,
        password: formData.password,
        password2: formData.password2,
        first_name: formData.first_name,
        last_name: formData.last_name,
      };

      // Only include department_id if it's provided and not empty
      if (formData.department_id && formData.department_id !== "" && formData.department_id !== "null") {
        payload.department_id = parseInt(formData.department_id);
      }

      const resp = await hodManagementAPI.create(payload);
      // If backend generated an initial password, show it to the admin so they can share it
      if (resp && (resp as any).initial_password) {
        const pwd = (resp as any).initial_password;
        alert(`HoD created successfully. Initial password: ${pwd}\nPlease share this with the user and advise them to change it on first login.`);
      } else {
        alert(`HoD created successfully!\n\nLogin Credentials:\nEmail: ${formData.email}\nPassword: ${formData.password}\n\nPlease share these credentials with the HOD.`);
      }
      setShowCreateModal(false);
      resetForm();
      loadData();
    } catch (err: any) {
      // Try to parse structured backend validation errors
      let message = '';
      try {
        // If err.message is JSON string
        const parsed = JSON.parse(err.message);
        if (typeof parsed === 'object') {
          // Handle Django Rest Framework error format: { field: [error1, error2] }
          const firstKey = Object.keys(parsed)[0];
          const errorContent = parsed[firstKey];
          message = `${firstKey}: ${Array.isArray(errorContent) ? errorContent[0] : String(errorContent)}`;
        } else {
          message = String(parsed);
        }
      } catch (_e) {
        message = err.message || err.detail || (typeof err === 'string' ? err : JSON.stringify(err));
      }
      setFormError(message);
      console.error("HoD creation error:", err);
    }
  };

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingHod) return;
    try {
      await hodManagementAPI.update(editingHod.id, {
        email: formData.email,
        first_name: formData.first_name,
        last_name: formData.last_name,
        // Explicitly pass undefined to clear course/department assignment
        department_id: formData.department_id ? parseInt(formData.department_id) : undefined,
      });
      setEditingHod(null);
      resetForm();
      loadData();
    } catch (err: any) {
      let message = '';
      try {
        const parsed = JSON.parse(err.message);
        const firstKey = Object.keys(parsed)[0];
        message = Array.isArray(parsed[firstKey]) ? parsed[firstKey][0] : String(parsed[firstKey]);
      } catch (_e) {
        message = err.message || "Failed to update HoD";
      }
      alert(message);
    }
  };

  const handleDelete = async (hodId: number) => {
    if (!confirm("Are you sure you want to deactivate this HoD?")) return;
    try {
      await hodManagementAPI.delete(hodId);
      loadData();
    } catch (err: any) {
      alert(err.message || "Failed to delete HoD");
    }
  };

  const handleAssignToDepartment = async (hodId: number, deptId: number) => {
    try {
      await hodManagementAPI.assignToDepartment(hodId, deptId);
      loadData();
    } catch (err: any) {
      alert(err.message || "Failed to assign HoD to department");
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
      department_id: "",
    });
  };

  const openEditModal = (hod: any) => {
    setEditingHod(hod);
    setFormData({
      email: hod.email,
      username: hod.username,
      password: "",
      password2: "",
      first_name: hod.first_name || "",
      last_name: hod.last_name || "",
      department_id: hod.department_id?.toString() || "",
    });
  };

  if (loading) return <div className="p-6">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-header flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-semibold">HoD Management</h1>
            <p className="text-sm text-muted">Manage Head of Departments for your university</p>
          </div>
          <button
            className="btn-primary"
            onClick={() => {
              resetForm();
              setEditingHod(null);
              setShowCreateModal(true);
            }}
          >
            + Add HoD
          </button>
        </div>
        <div className="card-content">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left p-3">Name</th>
                  <th className="text-left p-3">Email</th>
                  <th className="text-left p-3">Course</th>
                  <th className="text-left p-3">Department</th>
                  <th className="text-left p-3">Status</th>
                  <th className="text-left p-3">Actions</th>
                </tr>
              </thead>
              <tbody>
                {Array.isArray(hods) && hods.length > 0 ? (
                  hods.map((hod) => (
                    <tr key={hod.id} className="border-b border-border hover:bg-gray-50">
                      <td className="p-3">{hod.full_name || `${hod.first_name} ${hod.last_name}`}</td>
                      <td className="p-3">{hod.email}</td>
                      <td className="p-3">{hod.course_name || "Not assigned"}</td>
                      <td className="p-3">{hod.department_name || "Not assigned"}</td>
                      <td className="p-3">
                        <span className={`px-2 py-1 rounded text-xs ${hod.is_active ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"
                          }`}>
                          {hod.is_active ? "Active" : "Inactive"}
                        </span>
                      </td>
                      <td className="p-3">
                        <div className="flex gap-2 items-center">
                          <div className="flex gap-2">
                            <button
                              className="text-sm text-primary hover:underline"
                              onClick={() => openEditModal(hod)}
                            >
                              Edit
                            </button>
                            <button
                              className="text-sm text-red-600 hover:underline"
                              onClick={() => handleDelete(hod.id)}
                            >
                              Deactivate
                            </button>
                          </div>
                          <div className="flex items-center gap-2">
                            <select
                              value={assignDept[hod.id] ?? (hod.department_id ? String(hod.department_id) : "")}
                              onChange={(e) => setAssignDept({ ...assignDept, [hod.id]: e.target.value })}
                              className="input text-sm"
                            >
                              <option value="">Select department</option>
                              {departments.map((d) => (
                                <option key={d.id} value={String(d.id)}>{d.name}</option>
                              ))}
                            </select>
                            <button
                              className="text-sm btn-secondary"
                              onClick={() => {
                                const deptIdStr = assignDept[hod.id] ?? (hod.department_id ? String(hod.department_id) : "");
                                const deptId = deptIdStr ? parseInt(deptIdStr) : undefined;
                                if (!deptId) { alert('Select a department to assign'); return; }
                                handleAssignToDepartment(hod.id, deptId);
                              }}
                            >
                              Assign
                            </button>
                          </div>
                        </div>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={6} className="p-6 text-center text-muted">
                      No HoDs found. Create one to get started.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Create/Edit Modal */}
      {(showCreateModal || editingHod) && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-2xl p-6 max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-semibold mb-4">
              {editingHod ? "Edit HoD" : "Create New HoD"}
            </h2>
            <form onSubmit={editingHod ? handleUpdate : handleCreate} className="space-y-4">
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
              </div>
              {!editingHod && (
                <>
                  <div>
                    <label className="text-sm font-medium">Username *</label>
                    <input
                      type="text"
                      className="input w-full mt-1"
                      value={formData.username}
                      onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                      required
                    />
                    <p className="text-xs text-gray-500 mt-1">Username for login</p>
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
                      ℹ️ <strong>University:</strong> Automatically assigned from your university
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
              <div>
                <label className="text-sm font-medium">Department (Optional)</label>
                <select
                  className="input w-full mt-1"
                  value={formData.department_id}
                  onChange={(e) => setFormData({ ...formData, department_id: e.target.value })}
                >
                  <option value="">Select department...</option>
                  {departments.map((dept) => (
                    <option key={dept.id} value={dept.id}>
                      {dept.name} ({dept.code})
                    </option>
                  ))}
                </select>
                <p className="text-xs text-gray-500 mt-1">Assigning a department will make this user its HOD</p>
              </div>
              <div className="flex gap-3 pt-4">
                <button
                  type="button"
                  className="btn-secondary flex-1"
                  onClick={() => {
                    setShowCreateModal(false);
                    setEditingHod(null);
                    setFormError("");
                    resetForm();
                  }}
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary flex-1">
                  {editingHod ? "Update" : "Create"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

