"use client";

import { useState, useEffect } from "react";
import { onboardingAPI } from "@/lib/api";

export default function HoDSettingsPage() {
  const [departmentInfo, setDepartmentInfo] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDepartmentInfo();
  }, []);

  const loadDepartmentInfo = async () => {
    try {
      const info = await onboardingAPI.getDepartmentInfo();
      setDepartmentInfo(info);
    } catch (err) {
      console.error("Failed to load department info:", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Settings</h2>

      <div className="card">
        <div className="card-header">Department Information</div>
        <div className="card-content">
          {departmentInfo ? (
            <div className="space-y-3 text-sm">
              <div>
                <strong>Department Name:</strong> {departmentInfo.name}
              </div>
              <div>
                <strong>Department Code:</strong> {departmentInfo.code}
              </div>
              <div>
                <strong>University:</strong> {departmentInfo.university_name}
              </div>
              {departmentInfo.course_name && (
                <div>
                  <strong>Course:</strong> {departmentInfo.course_name}
                </div>
              )}
              {departmentInfo.hod_name && (
                <div>
                  <strong>Head of Department:</strong> {departmentInfo.hod_name}
                </div>
              )}
              {departmentInfo.hod_email && (
                <div>
                  <strong>HoD Email:</strong> {departmentInfo.hod_email}
                </div>
              )}
            </div>
          ) : (
            <p className="text-muted">No department information available</p>
          )}
        </div>
      </div>

      <div className="card">
        <div className="card-header">Account Settings</div>
        <div className="card-content text-sm text-muted">
          Account settings and preferences will be available here.
        </div>
      </div>
    </div>
  );
}

