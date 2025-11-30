"use client";

import { useState, useEffect } from "react";
import { facultyAPI, batchesAPI, roomsAPI, subjectsAPI, onboardingAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import SubjectAutocomplete from "@/components/SubjectAutocomplete";

export default function HoDEditDataPage() {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState<"faculty" | "batches" | "rooms" | "subjects">("faculty");
  const [faculty, setFaculty] = useState<any[]>([]);
  const [batches, setBatches] = useState<any[]>([]);
  const [rooms, setRooms] = useState<any[]>([]);
  const [subjects, setSubjects] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [departmentInfo, setDepartmentInfo] = useState<any>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingItem, setEditingItem] = useState<any>(null);
  const [formData, setFormData] = useState<any>({});

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [facultyData, batchesData, roomsData, subjectsData] = await Promise.all([
        facultyAPI.getAll().catch(() => []),
        batchesAPI.getAll().catch(() => []),
        roomsAPI.getAll().catch(() => []),
        subjectsAPI.getAll().catch(() => []),
      ]);
      setFaculty(Array.isArray(facultyData) ? facultyData : []);
      setBatches(Array.isArray(batchesData) ? batchesData : []);
      setRooms(Array.isArray(roomsData) ? roomsData : []);
      setSubjects(Array.isArray(subjectsData) ? subjectsData : []);
      // fetch department info for HoD to lock program/course
      if (user && user.role === 'hod') {
        onboardingAPI.getDepartmentInfo()
          .then((info) => setDepartmentInfo(info))
          .catch(() => setDepartmentInfo(null));
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = () => {
    setEditingItem(null);
    // Prefill program from department if available
    const defaults = getDefaultFormData();
    if (departmentInfo?.course_name && activeTab === 'batches') {
      defaults.program = departmentInfo.course_name;
    }
    setFormData(defaults);
    setShowAddModal(true);
  };

  const handleEdit = (item: any) => {
    setEditingItem(item);
    setFormData(item);
    setShowAddModal(true);
  };

  const handleDelete = async (id: number, type: string) => {
    if (!confirm(`Are you sure you want to delete this ${type}?`)) return;

    try {
      if (type === "faculty") {
        await facultyAPI.delete(id);
      } else if (type === "batch") {
        await batchesAPI.delete(id);
      } else if (type === "room") {
        await roomsAPI.delete(id);
      } else if (type === "subject") {
        await subjectsAPI.delete(id);
      }
      await loadData();
    } catch (err: any) {
      alert(err.message || `Failed to delete ${type}`);
    }
  };

  const handleResetPassword = async (id: number, name: string) => {
    const newPassword = prompt(`Enter new password for ${name} (leave empty for default 'TeacherPassword123!'):`);
    if (newPassword === null) return; // Cancelled

    try {
      const result = await facultyAPI.resetPassword(id, newPassword || undefined);
      alert(`Password reset successfully!\nUsername: ${result.username}\nPassword: ${result.password}`);
    } catch (err: any) {
      alert(err.message || "Failed to reset password");
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (activeTab === "faculty") {
        // Validation: Check if subject exists
        if (formData.subject) {
          const subjectExists = subjects.some(s => s.name.toLowerCase() === formData.subject.trim().toLowerCase());
          if (!subjectExists) {
            alert(`The subject "${formData.subject}" does not exist in the database.\n\nPlease go to the 'Subjects' tab and add it first.`);
            return;
          }
        }

        if (editingItem) {
          await facultyAPI.update(editingItem.id, formData);
        } else {
          await facultyAPI.create(formData);
        }
      } else if (activeTab === "batches") {
        if (editingItem) {
          await batchesAPI.update(editingItem.id, formData);
        } else {
          await batchesAPI.create(formData);
        }
      } else if (activeTab === "rooms") {
        if (editingItem) {
          await roomsAPI.update(editingItem.id, formData);
        } else {
          await roomsAPI.create(formData);
        }
      } else if (activeTab === "subjects") {
        if (editingItem) {
          await subjectsAPI.update(editingItem.id, formData);
        } else {
          await subjectsAPI.create(formData);
        }
      }
      setShowAddModal(false);
      setEditingItem(null);
      await loadData();
    } catch (err: any) {
      alert(err.message || "Failed to save");
    }
  };

  const getDefaultFormData = () => {
    if (activeTab === "faculty") {
      return { faculty_id: "", name: "", email: "", subject: "", rank: "lecturer" };
    } else if (activeTab === "batches") {
      return { code: "", program: departmentInfo?.course_name || "", year: 1, section: "", student_count: 0 };
    } else if (activeTab === "rooms") {
      return { code: "", capacity: 50, room_type: "Lecture", is_shared: false };
    } else if (activeTab === "subjects") {
      return { name: "", code: "" };
    }
    return {};
  };

  const renderModal = () => {
    if (!showAddModal) return null;

    return (
      <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
        <div className="bg-white rounded-2xl p-6 max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto">
          <h2 className="text-xl font-semibold mb-4">
            {editingItem ? `Edit ${activeTab.slice(0, -1)}` : `Add New ${activeTab.slice(0, -1)}`}
          </h2>
          <form onSubmit={handleSave} className="space-y-4">
            {activeTab === "faculty" && (
              <>
                <div>
                  <label className="text-sm font-medium">Faculty ID *</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.faculty_id || ""}
                    onChange={(e) => setFormData({ ...formData, faculty_id: e.target.value })}
                    required
                    disabled={!!editingItem}
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Name *</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.name || ""}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Email *</label>
                  <input
                    type="email"
                    className="input w-full mt-1"
                    value={formData.email || ""}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Subject *</label>
                  <SubjectAutocomplete
                    value={formData.subject || ""}
                    onChange={(value) => setFormData({ ...formData, subject: value })}
                    placeholder="Type to search subjects..."
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Rank</label>
                  <select
                    className="input w-full mt-1"
                    value={formData.rank || "lecturer"}
                    onChange={(e) => setFormData({ ...formData, rank: e.target.value })}
                  >
                    <option value="lecturer">Lecturer</option>
                    <option value="assistant_professor">Assistant Professor</option>
                    <option value="associate_professor">Associate Professor</option>
                    <option value="professor">Professor</option>
                    <option value="hod">Head of Department</option>
                  </select>
                </div>
              </>
            )}

            {activeTab === "batches" && (
              <>
                <div>
                  <label className="text-sm font-medium">Batch Code *</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.code || ""}
                    onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                    required
                    disabled={!!editingItem}
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Program *</label>
                  <input
                    type="text"
                    className="input w-full mt-1 bg-gray-100"
                    value={departmentInfo?.course_name || formData.program || ""}
                    onChange={(e) => setFormData({ ...formData, program: e.target.value })}
                    required
                    disabled
                    readOnly
                  />
                  {!departmentInfo && (
                    <p className="text-xs text-red-600 mt-1">Department info not available — you may not be assigned to a department.</p>
                  )}
                </div>
                <div>
                  <label className="text-sm font-medium">Year *</label>
                  <input
                    type="number"
                    min="1"
                    className="input w-full mt-1"
                    value={formData.year || 1}
                    onChange={(e) => setFormData({ ...formData, year: parseInt(e.target.value) || 1 })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Section *</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.section || ""}
                    onChange={(e) => setFormData({ ...formData, section: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Student Count</label>
                  <input
                    type="number"
                    min="0"
                    className="input w-full mt-1"
                    value={formData.student_count || 0}
                    onChange={(e) => setFormData({ ...formData, student_count: parseInt(e.target.value) || 0 })}
                  />
                </div>
              </>
            )}

            {activeTab === "rooms" && (
              <>
                <div>
                  <label className="text-sm font-medium">Room Code *</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.code || ""}
                    onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                    required
                    disabled={!!editingItem}
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Capacity *</label>
                  <input
                    type="number"
                    min="1"
                    className="input w-full mt-1"
                    value={formData.capacity || 50}
                    onChange={(e) => setFormData({ ...formData, capacity: parseInt(e.target.value) || 50 })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Room Type</label>
                  <select
                    className="input w-full mt-1"
                    value={formData.room_type || "Lecture"}
                    onChange={(e) => setFormData({ ...formData, room_type: e.target.value })}
                  >
                    <option value="Lecture">Lecture Hall</option>
                    <option value="Lab">Laboratory</option>
                    <option value="Seminar">Seminar Room</option>
                    <option value="Tutorial">Tutorial Room</option>
                  </select>
                </div>
                <div className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={formData.is_shared || false}
                    onChange={(e) => setFormData({ ...formData, is_shared: e.target.checked })}
                  />
                  <label className="text-sm font-medium">Shared (University-wide)</label>
                </div>
              </>
            )}

            {activeTab === "subjects" && (
              <>
                <div>
                  <label className="text-sm font-medium">Subject Name *</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.name || ""}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Subject Code</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.code || ""}
                    onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                  />
                </div>
              </>
            )}

            <div className="flex gap-2 pt-4">
              <button type="submit" className="btn-primary flex-1">
                {editingItem ? "Update" : "Add"}
              </button>
              <button
                type="button"
                className="btn-secondary flex-1"
                onClick={() => {
                  setShowAddModal(false);
                  setEditingItem(null);
                }}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-semibold">Edit Data</h2>
        <button className="btn-primary" onClick={handleAdd}>
          + Add {activeTab === "faculty" ? "Faculty" : activeTab === "batches" ? "Batch" : activeTab === "rooms" ? "Room" : "Subject"}
        </button>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b border-border">
        {(["faculty", "batches", "rooms", "subjects"] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors capitalize ${activeTab === tab
              ? "border-primary text-primary"
              : "border-transparent text-muted hover:text-black"
              }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* Content */}
      {loading ? (
        <div className="text-center py-8 text-muted">Loading...</div>
      ) : (
        <>
          {activeTab === "faculty" && (
            <div className="card">
              <div className="card-header">Faculty</div>
              <div className="card-content">
                {faculty.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="text-left text-muted">
                        <tr className="border-b border-border">
                          <th className="py-2 pr-4">ID</th>
                          <th className="py-2 pr-4">Name</th>
                          <th className="py-2 pr-4">Email</th>
                          <th className="py-2 pr-4">Subject</th>
                          <th className="py-2 pr-4">Rank</th>
                          <th className="py-2 pr-4">Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {faculty.map((f) => (
                          <tr key={f.id} className="border-b border-border last:border-0">
                            <td className="py-2 pr-4">{f.faculty_id}</td>
                            <td className="py-2 pr-4">{f.name}</td>
                            <td className="py-2 pr-4">{f.email || "—"}</td>
                            <td className="py-2 pr-4">
                              {f.subjects && f.subjects.length > 0
                                ? f.subjects.map((s: any) => s.code).join(', ')
                                : (f.subject || "—")}
                            </td>
                            <td className="py-2 pr-4">{f.rank || "lecturer"}</td>
                            <td className="py-2 pr-4">
                              <div className="flex gap-2">
                                <button
                                  className="text-sm text-primary hover:underline"
                                  onClick={() => handleEdit(f)}
                                >
                                  Edit
                                </button>
                                <button
                                  className="text-sm text-red-600 hover:underline"
                                  onClick={() => handleDelete(f.id, "faculty")}
                                >
                                  Delete
                                </button>
                                <button
                                  className="text-sm text-blue-600 hover:underline"
                                  onClick={() => handleResetPassword(f.id, f.name)}
                                >
                                  Reset Pass
                                </button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="text-muted text-center py-8">No faculty found. Add some to get started.</p>
                )}
              </div>
            </div>
          )}

          {activeTab === "batches" && (
            <div className="card">
              <div className="card-header">Batches (Sections)</div>
              <div className="card-content">
                {batches.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="text-left text-muted">
                        <tr className="border-b border-border">
                          <th className="py-2 pr-4">Code</th>
                          <th className="py-2 pr-4">Program</th>
                          <th className="py-2 pr-4">Year</th>
                          <th className="py-2 pr-4">Section</th>
                          <th className="py-2 pr-4">Students</th>
                          <th className="py-2 pr-4">Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {batches.map((b) => (
                          <tr key={b.id} className="border-b border-border last:border-0">
                            <td className="py-2 pr-4">{b.code}</td>
                            <td className="py-2 pr-4">{b.program}</td>
                            <td className="py-2 pr-4">Year {b.year}</td>
                            <td className="py-2 pr-4">{b.section}</td>
                            <td className="py-2 pr-4">{b.student_count || 0}</td>
                            <td className="py-2 pr-4">
                              <div className="flex gap-2">
                                <button
                                  className="text-sm text-primary hover:underline"
                                  onClick={() => handleEdit(b)}
                                >
                                  Edit
                                </button>
                                <button
                                  className="text-sm text-red-600 hover:underline"
                                  onClick={() => handleDelete(b.id, "batch")}
                                >
                                  Delete
                                </button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="text-muted text-center py-8">No batches found. Add some to get started.</p>
                )}
              </div>
            </div>
          )}

          {activeTab === "rooms" && (
            <div className="card">
              <div className="card-header">Rooms</div>
              <div className="card-content">
                {rooms.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="text-left text-muted">
                        <tr className="border-b border-border">
                          <th className="py-2 pr-4">Code</th>
                          <th className="py-2 pr-4">Capacity</th>
                          <th className="py-2 pr-4">Type</th>
                          <th className="py-2 pr-4">Shared</th>
                          <th className="py-2 pr-4">Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {rooms.map((r) => (
                          <tr key={r.id} className="border-b border-border last:border-0">
                            <td className="py-2 pr-4">{r.code}</td>
                            <td className="py-2 pr-4">{r.capacity}</td>
                            <td className="py-2 pr-4">{r.room_type || "Lecture"}</td>
                            <td className="py-2 pr-4">{r.is_shared ? "Yes" : "No"}</td>
                            <td className="py-2 pr-4">
                              <div className="flex gap-2">
                                <button
                                  className="text-sm text-primary hover:underline"
                                  onClick={() => handleEdit(r)}
                                >
                                  Edit
                                </button>
                                <button
                                  className="text-sm text-red-600 hover:underline"
                                  onClick={() => handleDelete(r.id, "room")}
                                >
                                  Delete
                                </button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="text-muted text-center py-8">No rooms found. Add some to get started.</p>
                )}
              </div>
            </div>
          )}

          {activeTab === "subjects" && (
            <div className="card">
              <div className="card-header">Subjects</div>
              <div className="card-content">
                {subjects.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="text-left text-muted">
                        <tr className="border-b border-border">
                          <th className="py-2 pr-4">Name</th>
                          <th className="py-2 pr-4">Code</th>
                          <th className="py-2 pr-4">Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {subjects.map((s) => (
                          <tr key={s.id} className="border-b border-border last:border-0">
                            <td className="py-2 pr-4">{s.name}</td>
                            <td className="py-2 pr-4">{s.code || "—"}</td>
                            <td className="py-2 pr-4">
                              <div className="flex gap-2">
                                <button
                                  className="text-sm text-primary hover:underline"
                                  onClick={() => handleEdit(s)}
                                >
                                  Edit
                                </button>
                                <button
                                  className="text-sm text-red-600 hover:underline"
                                  onClick={() => handleDelete(s.id, "subject")}
                                >
                                  Delete
                                </button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="text-muted text-center py-8">No subjects found. Add some to get started.</p>
                )}
              </div>
            </div>
          )}
        </>
      )}

      {renderModal()}
    </div>
  );
}

