"use client";

import { useState, useEffect } from "react";
import { coursesAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";

export default function CoursesManagementPage() {
  const { user } = useAuth();
  const [courses, setCourses] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [formError, setFormError] = useState<string>("");
  const [formData, setFormData] = useState({
    name: "",
    code: "",
    duration_years: 4,
    description: "",
  });

  useEffect(() => {
    if (user?.role === 'university_admin' && user.university_id) {
      loadData();
    }
  }, [user]);

  const loadData = async () => {
    try {
      const data = await coursesAPI.getAll(user?.university_id || undefined).catch(() => []);
      // Ensure array is always an array
      setCourses(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error(err);
      setCourses([]);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError("");
    try {
      await coursesAPI.create({
        university_id: user?.university_id!,
        ...formData,
        duration_years: parseInt(formData.duration_years.toString()),
      });
      setShowCreateModal(false);
      setFormData({ name: "", code: "", duration_years: 4, description: "" });
      setFormError("");
      loadData();
    } catch (err: any) {
      // Parse backend error response
      let errorMessage = "Failed to create course";
      if (err.message) {
        errorMessage = err.message;
      }
      // Try to extract more specific error from response
      if (typeof err === 'object' && err !== null) {
        // Handle DRF error format: {field: ["error message"]}
        const errorObj = err as Record<string, any>;
        const firstError = Object.values(errorObj).find(v => Array.isArray(v) && v.length > 0);
        if (firstError && Array.isArray(firstError)) {
          errorMessage = firstError[0];
        } else if (errorObj.detail) {
          errorMessage = errorObj.detail;
        } else if (errorObj.error) {
          errorMessage = errorObj.error;
        }
      }
      setFormError(errorMessage);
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
            onClick={() => setShowCreateModal(true)}
          >
            + Add Course
          </button>
        </div>
        <div className="card-content">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {Array.isArray(courses) && courses.length > 0 ? (
              courses.map((course) => (
                <div key={course.id} className="card p-4">
                  <h3 className="font-semibold text-lg">{course.name}</h3>
                  <p className="text-sm text-muted mt-1">Code: {course.code}</p>
                  <p className="text-sm text-muted">Duration: {course.duration_years} years</p>
                  {course.description && (
                    <p className="text-sm text-muted mt-2">{course.description}</p>
                  )}
                </div>
              ))
            ) : (
              <div className="col-span-full text-center text-muted py-8">
                No courses found. Create one to get started.
              </div>
            )}
          </div>
        </div>
      </div>

      {showCreateModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-2xl p-6 max-w-md w-full mx-4">
            <h2 className="text-xl font-semibold mb-4">Create New Course</h2>
            {formError && (
              <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
                {formError}
              </div>
            )}
            <form onSubmit={handleCreate} className="space-y-4">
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
                <label className="text-sm font-medium">Duration (Years) *</label>
                <input
                  type="number"
                  className="input w-full mt-1"
                  value={formData.duration_years}
                  onChange={(e) => setFormData({ ...formData, duration_years: parseInt(e.target.value) || 4 })}
                  min="1"
                  max="10"
                  required
                />
              </div>
              <div>
                <label className="text-sm font-medium">Description</label>
                <textarea
                  className="input w-full mt-1"
                  rows={3}
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                />
              </div>
              <div className="flex gap-3 pt-4">
                <button
                  type="button"
                  className="btn-secondary flex-1"
                  onClick={() => {
                    setShowCreateModal(false);
                    setFormError("");
                  }}
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary flex-1">
                  Create
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

