"use client";

import { useState, useEffect } from "react";
import { coursesAPI, departmentsAPI, hodManagementAPI, universitiesAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import Link from "next/link";
import Hero from "@/components/Hero";

export default function UniversityAdminDashboard() {
  const { user } = useAuth();
  const [courses, setCourses] = useState<any[]>([]);
  const [departments, setDepartments] = useState<any[]>([]);
  const [hods, setHods] = useState<any[]>([]);
  const [university, setUniversity] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user?.role === 'university_admin' && user.university_id) {
      loadData();
    }
  }, [user]);

  const loadData = async () => {
    if (!user?.university_id) return;

    try {
      const [coursesData, deptsData, hodsData, uniData] = await Promise.all([
        coursesAPI.getAll(user.university_id).catch(() => []),
        departmentsAPI.getAll(user.university_id).catch(() => []),
        hodManagementAPI.getAll().catch(() => []),
        universitiesAPI.getById(user.university_id).catch(() => null),
      ]);
      // Ensure arrays are always arrays
      setCourses(Array.isArray(coursesData) ? coursesData : []);
      setDepartments(Array.isArray(deptsData) ? deptsData : []);
      setHods(Array.isArray(hodsData) ? hodsData : []);
      setUniversity(uniData);
    } catch (err) {
      console.error(err);
      // Set empty arrays on error
      setCourses([]);
      setDepartments([]);
      setHods([]);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="p-6">Loading...</div>;

  return (
    <div className="space-y-6">
      <Hero
        badge="UNIVERSITY ADMIN"
        title={`Welcome to ${university?.name || 'Your University'}!`}
        subtitle="Manage courses, departments, HoDs, and university-wide settings."
        primaryAction={{ href: "/university-admin/courses", label: "Manage Courses" }}
        secondaryAction={{ href: "/university-admin/hods", label: "Manage HoDs" }}
      />

      <div className="grid gap-6 md:grid-cols-3">
        <div className="card p-4">
          <h3 className="text-lg font-semibold">Total Courses</h3>
          <p className="text-3xl font-bold mt-2">{Array.isArray(courses) ? courses.length : 0}</p>
          <Link href="/university-admin/courses" className="text-sm text-primary mt-2 inline-block">
            Manage Courses →
          </Link>
        </div>
        <div className="card p-4">
          <h3 className="text-lg font-semibold">Departments</h3>
          <p className="text-3xl font-bold mt-2">{Array.isArray(departments) ? departments.length : 0}</p>
          <p className="text-sm text-muted mt-2">Across all courses</p>
        </div>
        <div className="card p-4">
          <h3 className="text-lg font-semibold">Active HoDs</h3>
          <p className="text-3xl font-bold mt-2">{Array.isArray(hods) ? hods.filter(h => h.is_active).length : 0}</p>
          <Link href="/university-admin/hods" className="text-sm text-primary mt-2 inline-block">
            Manage HoDs →
          </Link>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="card">
          <div className="card-header flex justify-between items-center">
            <h2 className="text-lg font-semibold">University Information</h2>
            <Link href="/university-admin/settings" className="text-sm text-primary">
              Edit →
            </Link>
          </div>
          <div className="card-content">
            {university ? (
              <div className="space-y-2 text-sm">
                <p><strong>Name:</strong> {university.name}</p>
                <p><strong>Code:</strong> {university.code}</p>
                {university.address && (
                  <p><strong>Address:</strong> {university.address}</p>
                )}
                {university.contact_email && (
                  <p><strong>Contact Email:</strong> {university.contact_email}</p>
                )}
                {university.contact_phone && (
                  <p><strong>Contact Phone:</strong> {university.contact_phone}</p>
                )}
              </div>
            ) : (
              <p className="text-muted">Loading university information...</p>
            )}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold">Quick Actions</h2>
          </div>
          <div className="card-content space-y-2">
            <Link href="/university-admin/courses" className="btn-primary w-full block text-center">
              + Add New Course
            </Link>
            <Link href="/university-admin/hods" className="btn-secondary w-full block text-center">
              + Add New HoD
            </Link>
            <Link href="/university-admin/settings" className="btn-secondary w-full block text-center">
              University Settings
            </Link>
          </div>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold">Recent Courses</h2>
          </div>
          <div className="card-content">
            <div className="space-y-2">
              {Array.isArray(courses) && courses.length > 0 ? (
                courses.slice(0, 5).map((course) => (
                  <div key={course.id} className="p-3 border border-border rounded-lg">
                    <h3 className="font-semibold">{course.name}</h3>
                    <p className="text-sm text-muted">Code: {course.code} | Duration: {course.duration_years} years</p>
                  </div>
                ))
              ) : (
                <p className="text-muted text-center py-4">No courses yet. <Link href="/university-admin/courses" className="text-primary">Create one</Link></p>
              )}
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold">Recent HoDs</h2>
          </div>
          <div className="card-content">
            <div className="space-y-2">
              {Array.isArray(hods) && hods.length > 0 ? (
                hods.slice(0, 5).map((hod) => (
                  <div key={hod.id} className="p-3 border border-border rounded-lg">
                    <h3 className="font-semibold">{hod.full_name}</h3>
                    <p className="text-sm text-muted">{hod.email}</p>
                    {hod.department_name && (
                      <p className="text-sm text-muted">Dept: {hod.department_name}</p>
                    )}
                    {hod.course_name && (
                      <p className="text-sm text-muted">Course: {hod.course_name}</p>
                    )}
                  </div>
                ))
              ) : (
                <p className="text-muted text-center py-4">No HoDs yet. <Link href="/university-admin/hods" className="text-primary">Create one</Link></p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

