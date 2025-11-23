"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Hero from "@/components/Hero";
import { onboardingAPI, timetablesAPI, subjectsAPI, batchesAPI, facultyAPI, roomsAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";

export default function HoDDashboard() {
  const { user } = useAuth();
  const [departmentInfo, setDepartmentInfo] = useState<any>(null);
  const [batches, setBatches] = useState<any[]>([]);
  const [showSelectBatchModal, setShowSelectBatchModal] = useState(false);
  const [selectedBatchId, setSelectedBatchId] = useState<number | null>(null);
  const [timetables, setTimetables] = useState<any[]>([]);
  const [subjects, setSubjects] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user?.role === 'hod') {
      loadData();
    }
  }, [user]);

  const loadData = async () => {
    try {
      const [deptInfo, timetablesData, subjectsData] = await Promise.all([
        onboardingAPI.getDepartmentInfo().catch(() => null),
        timetablesAPI.getAll().catch(() => []),
        subjectsAPI.getAll().catch(() => []),
      ]);
      
      setDepartmentInfo(deptInfo);
      // fetch batches for HoD (their department)
      const batchesData = await batchesAPI.getAll().catch(() => []);
      setBatches(Array.isArray(batchesData) ? batchesData : []);
      // Filter timetables that are not approved (awaiting approval)
      const awaitingApproval = Array.isArray(timetablesData) 
        ? timetablesData.filter((t: any) => !t.is_approved)
        : [];
      setTimetables(awaitingApproval);
      setSubjects(Array.isArray(subjectsData) ? subjectsData : []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // On initial load, if HoD has no batches, redirect to onboarding with a message
  useEffect(() => {
    if (!loading && user?.role === 'hod') {
      if (batches.length === 0) {
        // mark onboarding requirement and redirect
        const payload = { reason: 'missing_batches' };
        try { sessionStorage.setItem('onboarding_required', JSON.stringify(payload)); } catch {}
        // send user to onboarding to fill department/section data
        window.location.href = '/hod/onboarding';
      } else {
        // show a quick picker asking which section they want to edit
        setShowSelectBatchModal(true);
      }
    }
  }, [loading, user, batches]);

  const handleApprove = async (id: number) => {
    try {
      await timetablesAPI.approve(id);
      await loadData(); // Reload data
    } catch (err: any) {
      alert(err.message || "Failed to approve timetable");
    }
  };

  const formatDate = (dateString: string) => {
    if (!dateString) return "N/A";
    try {
      return new Date(dateString).toLocaleDateString();
    } catch {
      return dateString;
    }
  };

  if (loading) return <div className="p-6">Loading...</div>;

  const handleEditSelected = () => {
    if (!selectedBatchId) {
      alert('Please select a section to edit');
      return;
    }

    // Basic client-side checks: ensure faculty and rooms exist for the department
    Promise.all([facultyAPI.getAll().catch(() => []), roomsAPI.getAll().catch(() => [])])
      .then(([fac, rooms]) => {
        const missing: string[] = [];
        if (!Array.isArray(fac) || fac.length === 0) missing.push('faculty');
        if (!Array.isArray(rooms) || rooms.length === 0) missing.push('classrooms');

        if (missing.length > 0) {
          const payload = { reason: 'missing_data_for_section', section_id: selectedBatchId, missing };
          try { sessionStorage.setItem('onboarding_required', JSON.stringify(payload)); } catch {}
          window.location.href = '/hod/onboarding';
        } else {
          // navigate to create-timetable with batch selected
          window.location.href = `/hod/create-timetable?batch_id=${selectedBatchId}`;
        }
      })
      .catch(() => {
        // If checks fail, redirect to onboarding conservatively
        const payload = { reason: 'missing_data_for_section', section_id: selectedBatchId };
        try { sessionStorage.setItem('onboarding_required', JSON.stringify(payload)); } catch {}
        window.location.href = '/hod/onboarding';
      });
  };

  return (
    <div className="space-y-6">
      {/* Hero */}
      <Hero
        badge="SMARTCLASS"
        title={`Welcome, ${user?.email?.split('@')[0] || 'HoD'}!`}
        subtitle="Plan classes, manage resources, and generate conflict-free timetables effortlessly."
        primaryAction={{ href: "/hod/create-timetable", label: "Generate Timetable" }}
        secondaryAction={{ href: "/hod/generated-timetable", label: "View Timetable" }}
      />

      <div className="grid gap-4 md:grid-cols-3">
        {/* Section selector modal: appears on dashboard load for HoD */}
        {showSelectBatchModal && (
          <div className="fixed inset-0 bg-black/40 z-40 flex items-center justify-center">
            <div className="bg-white rounded-2xl p-6 max-w-lg w-full mx-4">
              <h3 className="text-lg font-semibold mb-3">Which section do you want to manage?</h3>
              <p className="text-sm text-muted mb-3">Select a section to edit its timetable. You can change this later.</p>
              <select className="input w-full mb-4" value={selectedBatchId ?? ''} onChange={(e) => setSelectedBatchId(parseInt(e.target.value) || null)}>
                <option value="">-- Select Section --</option>
                {batches.map(b => (
                  <option key={b.id} value={b.id}>{b.code} (Y{b.year} - {b.section})</option>
                ))}
              </select>
              <div className="flex gap-2 justify-end">
                <button className="btn-secondary" onClick={() => setShowSelectBatchModal(false)}>Close</button>
                <button className="btn-primary" onClick={handleEditSelected}>Edit Timetable</button>
              </div>
            </div>
          </div>
        )}
        {/* Awaiting Approval table */}
        <div className="card md:col-span-2 overflow-hidden">
          <div className="card-header">Awaiting Approval</div>
          <div className="card-content p-0 overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50 text-left">
                  <th className="p-3 border-b border-border">Timetable</th>
                  <th className="p-3 border-b border-border">Owner</th>
                  <th className="p-3 border-b border-border">Updated</th>
                  <th className="p-3 border-b border-border">Actions</th>
                </tr>
              </thead>
              <tbody>
                {timetables.length > 0 ? (
                  timetables.map((t) => (
                    <tr key={t.id} className="border-b border-border last:border-0">
                      <td className="p-3">{t.title || `Timetable #${t.id}`}</td>
                      <td className="p-3">
                        {t.owner?.full_name || t.owner?.email || t.owner_email || t.owner?.username || "N/A"}
                      </td>
                      <td className="p-3">{formatDate(t.updated_at || t.created_at)}</td>
                      <td className="p-3 flex gap-2">
                        <Link 
                          href={`/hod/generated-timetable?id=${t.id}`}
                          className="btn-secondary"
                        >
                          Review
                        </Link>
                        <button 
                          className="btn-primary"
                          onClick={() => handleApprove(t.id)}
                        >
                          Approve
                        </button>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={4} className="p-3 text-center text-muted">
                      No timetables awaiting approval
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Subjects list */}
        <div className="card">
          <div className="card-header">Subjects</div>
          <div className="card-content text-sm">
            {subjects.length > 0 ? (
              <ul className="list-disc pl-5 space-y-1">
                {subjects.slice(0, 10).map((s) => (
                  <li key={s.id}>{s.name}</li>
                ))}
                {subjects.length > 10 && (
                  <li className="text-muted">... and {subjects.length - 10} more</li>
                )}
              </ul>
            ) : (
              <p className="text-muted text-center py-4">No subjects yet</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

