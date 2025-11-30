"use client";

import { useState, useEffect } from "react";
import { coursesAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { motion, AnimatePresence } from "motion/react";
import { Pencil, Trash2, X } from "lucide-react";

export default function CoursesManagementPage() {
  const { user } = useAuth();
  const [courses, setCourses] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Modal State
  const [showModal, setShowModal] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [selectedCourseId, setSelectedCourseId] = useState<number | null>(null);

  // Form State
  const [formError, setFormError] = useState<string>("");
  const [formData, setFormData] = useState({
    name: "",
    code: "",
    duration_years: "",
    description: "",
  });

  useEffect(() => {
    if (user?.role === 'university_admin' && user.university_id) {
      loadData();
    }
  }, [user]);

  const loadData = async () => {
    try {
      const data = await coursesAPI.getAll(user?.university_id || undefined);
      setCourses(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error(err);
      setCourses([]);
    } finally {
      setLoading(false);
    }
  };

  const openCreateModal = () => {
    setIsEditing(false);
    setSelectedCourseId(null);
    setFormData({ name: "", code: "", duration_years: "", description: "" });
    setFormError("");
    setShowModal(true);
  };

  const openEditModal = (course: any) => {
    setIsEditing(true);
    setSelectedCourseId(course.id);
    setFormData({
      name: course.name,
      code: course.code,
      duration_years: course.duration_years ? course.duration_years.toString() : "",
      description: course.description || "",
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
        duration_years: formData.duration_years ? parseInt(formData.duration_years) : undefined,
        description: formData.description,
      };

      if (isEditing && selectedCourseId) {
        await coursesAPI.update(selectedCourseId, payload);
      } else {
        await coursesAPI.create(payload);
      }

      setShowModal(false);
      loadData();
    } catch (err: any) {
      let errorMessage = isEditing ? "Failed to update course" : "Failed to create course";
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
    if (!confirm("Are you sure you want to delete this course? This action cannot be undone.")) return;
    try {
      await coursesAPI.delete(id);
      loadData();
    } catch (err: any) {
      console.error("Failed to delete course", err);
      // If 404, it's already deleted, so just refresh
      if (err.message && err.message.includes("404")) {
        loadData();
        return;
      }
      alert("Failed to delete course. It may have associated data.");
    }
  };

  if (loading) return <div className="p-6">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-header flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-semibold">Course Management</h1>
            <p className="text-sm text-muted">Manage courses offered by your university</p>
          </div>
          <button
            className="btn-primary"
            onClick={openCreateModal}
          >
            + Add Course
          </button>
        </div>
        <div className="card-content">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {Array.isArray(courses) && courses.length > 0 ? (
              courses.map((course) => (
                <motion.div
                  key={course.id}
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
                      <h3 className="font-semibold text-lg">{course.name}</h3>
                      <p className="text-sm text-muted mt-1">Code: {course.code}</p>
                      {course.description && (
                        <p className="text-sm text-muted mt-2">{course.description}</p>
                      )}
                      {course.duration_years && (
                        <p className="text-sm text-muted">Duration: {course.duration_years} Years</p>
                      )}
                    </div>

                    <div className="flex gap-2">
                      {/* Edit Button */}
                      <button
                        onClick={() => openEditModal(course)}
                        className="p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                        title="Edit Course"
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
                    onClick={() => handleDelete(course.id)}
                    title="Delete Course"
                  >
                    <Trash2 size={16} />
                  </motion.button>
                </motion.div>
              ))
            ) : (
              <div className="col-span-full text-center text-muted py-8">
                No courses found. Create one to get started.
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
              {isEditing ? "Edit Course" : "Create New Course"}
            </h2>
            {formError && (
              <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
                {formError}
              </div>
            )}
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="text-sm font-medium">Course Name *</label>
                <input
                  type="text"
                  className="input w-full mt-1"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium">Course Code *</label>
                  <input
                    type="text"
                    className="input w-full mt-1"
                    value={formData.code}
                    onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Duration (Years)</label>
                  <input
                    type="number"
                    className="input w-full mt-1"
                    value={formData.duration_years}
                    onChange={(e) => setFormData({ ...formData, duration_years: e.target.value })}
                    min="1"
                    max="10"
                  />
                </div>
              </div>
              <div>
                <label className="text-sm font-medium">Description</label>
                <textarea
                  className="input w-full mt-1 min-h-[80px]"
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                />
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
