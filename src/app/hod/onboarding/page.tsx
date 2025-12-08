"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { onboardingAPI, getUserData, setUserData } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import SubjectAutocomplete from "@/components/SubjectAutocomplete";
import DataImport from "@/components/DataImport";

interface OnboardingData {
  num_batches: number;
  num_classrooms: number;
  batches: Array<{
    code: string;
    program: string;
    year: number;
    section: string;
    student_count: number;
  }>;
  classrooms: Array<{
    code: string;
    capacity: number;
    room_type: string;
    is_shared: boolean;
  }>;
  faculty: Array<{
    faculty_id: string;
    name: string;
    email: string;
    rank: string;
    subjects_taught: string[];
  }>;
  curriculum: Array<{
    year: number;
    semester?: number;
    subjects: Array<{
      name: string;
      credits: number;
    }>;
    is_core: boolean;
  }>;
}

export default function HoDOnboardingPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>("");
  const [departmentInfo, setDepartmentInfo] = useState<any>(null);
  const [onboardingPrompt, setOnboardingPrompt] = useState<any>(null);
  const [importMode, setImportMode] = useState<string | null>(null);
  const [data, setData] = useState<OnboardingData>({
    num_batches: 0,
    num_classrooms: 0,
    batches: [],
    classrooms: [],
    faculty: [],
    curriculum: [],
  });

  useEffect(() => {
    if (user && user.role !== 'hod') {
      router.push('/');
    } else if (user && user.role === 'hod') {
      // Fetch department info to get course details
      onboardingAPI.getDepartmentInfo()
        .then((info) => setDepartmentInfo(info))
        .catch((err) => console.error('Failed to fetch department info:', err));
    }

    // Check if we were redirected here because some section data was missing
    try {
      const raw = sessionStorage.getItem('onboarding_required');
      if (raw) {
        const parsed = JSON.parse(raw);
        setOnboardingPrompt(parsed);
        sessionStorage.removeItem('onboarding_required');
      }
    } catch (e) {
      // ignore
    }
  }, [user, router]);

  const handleSubmit = async () => {
    setLoading(true);
    setError("");

    try {
      // Clean data before submitting - filter out empty subjects
      const cleanedData = {
        ...data,
        curriculum: data.curriculum.map(curr => ({
          ...curr,
          subjects: curr.subjects.filter((s: any) => s && s.name && s.name.trim())
        }))
      };

      await onboardingAPI.submitOnboarding(cleanedData);

      // Update local user data to prevent redirect loop
      const currentUser = getUserData();
      if (currentUser) {
        setUserData({ ...currentUser, onboarding_completed: true });
      }

      // Force a full-page navigation so the app reloads current user state
      // (use a hard navigation to ensure the backend-updated `onboarding_completed`
      // flag is reflected by `useAuth` in layout). This prevents an immediate
      // client-side redirect back to the onboarding page.
      window.location.href = '/hod/dashboard';
    } catch (err: any) {
      setError(err.message || "Failed to submit onboarding data");
      setLoading(false);
    }
  };

  // Initialize sections when moving to step 2
  // Create section templates (will be replicated for all years when submitting)
  const initializeSections = () => {
    const numSections = data.num_batches;

    if (numSections > 0) {
      const sections = Array.from({ length: numSections }, (_, i) => {
        // Preserve existing section data if available, otherwise create new
        const existing = data.batches[i];
        return existing || {
          code: `SECTION-${String.fromCharCode(65 + i)}`, // SECTION-A, SECTION-B, etc.
          program: departmentInfo?.course_name || '',
          year: 0, // Will be set for each year when submitting
          section: String.fromCharCode(65 + i), // A, B, C, D...
          student_count: 0,
        };
      });

      setData(prev => ({ ...prev, batches: sections.slice(0, numSections) }));
    } else {
      setData(prev => ({ ...prev, batches: [] }));
    }
  };

  // Sync sections when num_batches changes on step 1
  useEffect(() => {
    if (step === 1 && data.num_batches !== data.batches.length) {
      setData(prev => ({ ...prev, batches: [] }));
    }
  }, [data.num_batches, step]);

  // Ensure batches array matches num_batches exactly when on step 2
  useEffect(() => {
    if (step === 2 && data.batches.length !== data.num_batches && data.num_batches > 0) {
      initializeSections();
    }
  }, [step, data.num_batches]); // Removed data.batches.length from deps to prevent infinite loop

  const updateBatch = (index: number, field: string, value: any) => {
    setData(prev => ({
      ...prev,
      batches: prev.batches.map((b, i) => i === index ? { ...b, [field]: value } : b)
    }));
  };

  const addClassroom = () => {
    setData(prev => ({
      ...prev,
      classrooms: [...prev.classrooms, {
        code: `R${prev.classrooms.length + 1}`,
        capacity: 50,
        room_type: 'Lecture',
        is_shared: false,
      }]
    }));
  };

  const updateClassroom = (index: number, field: string, value: any) => {
    setData(prev => ({
      ...prev,
      classrooms: prev.classrooms.map((c, i) => i === index ? { ...c, [field]: value } : c)
    }));
  };


  const addFaculty = () => {
    setData(prev => ({
      ...prev,
      faculty: [...prev.faculty, {
        faculty_id: `FAC${prev.faculty.length + 1}`,
        name: '',
        email: '',
        rank: 'lecturer',
        subjects_taught: [],
      }]
    }));
  };

  const updateFaculty = (index: number, field: string, value: any) => {
    setData(prev => ({
      ...prev,
      faculty: prev.faculty.map((f, i) => i === index ? { ...f, [field]: value } : f)
    }));
  };

  const addCurriculumYear = () => {
    setData(prev => ({
      ...prev,
      curriculum: [...prev.curriculum, {
        year: prev.curriculum.length + 1,
        semester: 1,
        subjects: [], // will hold { name: string; credits: number }
        is_core: true,
      }]
    }));
  };

  const updateCurriculum = (index: number, field: string, value: any) => {
    setData(prev => ({
      ...prev,
      curriculum: prev.curriculum.map((c, i) => i === index ? { ...c, [field]: value } : c)
    }));
  };

  return (
    <div className="min-h-dvh bg-background p-6">
      <div className="max-w-4xl mx-auto space-y-6">
        <div className="card">
          <div className="card-header">
            <h1 className="text-2xl font-semibold">HoD Onboarding</h1>
            <p className="text-sm text-muted mt-1">Please provide the following information to complete setup</p>
          </div>

          {onboardingPrompt && (
            <div className="card-content">
              <div className="text-sm text-yellow-800 bg-yellow-50 p-3 rounded-lg">
                {onboardingPrompt.reason === 'missing_batches' && (
                  <div>
                    Your department does not have any sections configured yet. Please enter section and related data to manage timetables.
                  </div>
                )}
                {onboardingPrompt.reason === 'missing_data_for_section' && (
                  <div>
                    Required data for the selected section is missing. {onboardingPrompt.missing ? (
                      <span>Please provide: {onboardingPrompt.missing.join(', ')}.</span>
                    ) : null}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Progress Steps */}
          <div className="card-content border-b border-border pb-4">
            <div className="flex items-center justify-between">
              {[1, 2, 3, 4, 5].map((s) => (
                <div key={s} className="flex items-center flex-1">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= s ? 'bg-primary text-primary-foreground' : 'bg-gray-200 text-gray-600'
                    }`}>
                    {s}
                  </div>
                  {s < 5 && (
                    <div className={`flex-1 h-1 mx-2 ${step > s ? 'bg-primary' : 'bg-gray-200'
                      }`} />
                  )}
                </div>
              ))}
            </div>
          </div>

          {error && (
            <div className="card-content">
              <div className="text-sm text-red-600 bg-red-50 p-3 rounded-lg">
                {error}
              </div>
            </div>
          )}

          {/* Step 1: Basic Info */}
          {step === 1 && (
            <div className="card-content space-y-4">
              <h2 className="text-xl font-semibold">Step 1: Basic Department Information</h2>

              {departmentInfo?.course && (
                <div className="p-3 bg-blue-50 rounded-lg border border-blue-200">
                  <p className="text-sm text-blue-800">
                    <strong>Course:</strong> {departmentInfo.course_name} ({departmentInfo.course.duration_years} years)
                  </p>
                  <p className="text-xs text-blue-600 mt-1">
                    Enter the number of sections once. These sections will be automatically created for all {departmentInfo.course.duration_years} years
                    (e.g., if you enter 4 sections, you'll get: Year 1 - A, B, C, D; Year 2 - A, B, C, D; and so on).
                  </p>
                </div>
              )}

              <div className="space-y-3">
                <div>
                  <label className="text-sm font-medium">Number of Sections (per year)</label>
                  <input
                    type="number"
                    min="1"
                    className="input w-full"
                    value={data.num_batches}
                    onChange={(e) => {
                      const newNum = parseInt(e.target.value) || 0;
                      setData(prev => ({
                        ...prev,
                        num_batches: newNum,
                        batches: [] // Reset batches when number changes
                      }));
                    }}
                  />
                  {departmentInfo?.course && data.num_batches > 0 && (
                    <p className="text-xs text-muted mt-1">
                      Total sections to be created: {data.num_batches * (departmentInfo.course.duration_years || 4)}
                      ({data.num_batches} sections × {departmentInfo.course.duration_years} years)
                    </p>
                  )}
                </div>

                <div>
                  <label className="text-sm font-medium">Number of Classrooms</label>
                  <input
                    type="number"
                    min="1"
                    className="input w-full"
                    value={data.num_classrooms}
                    onChange={(e) => setData(prev => ({ ...prev, num_classrooms: parseInt(e.target.value) || 0 }))}
                  />
                </div>
              </div>

              <button
                className="btn-primary"
                onClick={() => {
                  if (data.num_batches > 0) {
                    initializeSections();
                    setStep(2);
                  } else {
                    setError("Please enter number of sections");
                  }
                }}
                disabled={data.num_batches <= 0}
              >
                Next: Section Details
              </button>
            </div>
          )}

          {/* Step 2: Section Details */}
          {step === 2 && (
            <div className="card-content space-y-4">
              <div className="flex justify-between items-center">
                <h2 className="text-xl font-semibold">Step 2: Section Details</h2>
                <button
                  onClick={() => setImportMode(importMode === 'batches' ? null : 'batches')}
                  className="text-sm text-primary hover:underline"
                >
                  {importMode === 'batches' ? "Back to Manual Entry" : "Import from CSV"}
                </button>
              </div>

              {importMode === 'batches' ? (
                <DataImport
                  type="batches"
                  onDataImported={(imported) => {
                    const newBatches = imported.map((b: any) => ({
                      code: b.code || b.Code || '',
                      program: b.program || b.Program || departmentInfo?.course_name || '',
                      year: parseInt(b.year || b.Year) || 1,
                      section: b.section || b.Section || '',
                      student_count: parseInt(b.student_count || b.Count || b['Student Count']) || 0
                    }));
                    setData(prev => ({
                      ...prev,
                      batches: [...prev.batches, ...newBatches],
                      num_batches: prev.batches.length + newBatches.length
                    }));
                    setImportMode(null);
                  }}
                />
              ) : (
                <>
                  {departmentInfo?.course && (
                    <div className="p-3 bg-blue-50 rounded-lg border border-blue-200 mb-4">
                      <p className="text-sm text-blue-800">
                        <strong>Note:</strong> Enter section details once. These {data.num_batches} sections will be automatically
                        created for all {departmentInfo.course.duration_years} years when you submit.
                      </p>
                      <p className="text-xs text-blue-600 mt-1">
                        Total sections to be created: {data.num_batches} sections × {departmentInfo.course.duration_years} years = {data.num_batches * departmentInfo.course.duration_years} batches
                      </p>
                    </div>
                  )}

                  {departmentInfo?.course_name && (
                    <div className="p-3 bg-gray-50 rounded-lg">
                      <label className="text-xs text-muted">Course (Auto-filled)</label>
                      <input
                        type="text"
                        className="input w-full bg-white"
                        value={departmentInfo.course_name}
                        disabled
                        readOnly
                      />
                    </div>
                  )}

                  <div className="space-y-3">
                    {data.batches.map((batch, index) => (
                      <div key={index} className="card p-4 space-y-2">
                        <h3 className="text-sm font-semibold text-primary">Section {batch.section}</h3>
                        <div className="grid grid-cols-2 gap-2">
                          <div>
                            <label className="text-xs text-muted">Section Code</label>
                            <input
                              type="text"
                              className="input w-full"
                              value={batch.code}
                              onChange={(e) => updateBatch(index, 'code', e.target.value)}
                              placeholder={`SECTION-${batch.section}`}
                            />
                            <p className="text-xs text-muted mt-1">Will become Y1-{batch.section}, Y2-{batch.section}, etc. for each year</p>
                          </div>
                          <div>
                            <label className="text-xs text-muted">Program/Course</label>
                            <input
                              type="text"
                              className="input w-full bg-gray-100"
                              value={departmentInfo?.course_name || batch.program}
                              disabled
                              readOnly
                              placeholder={departmentInfo?.course_name || 'Program locked to department'}
                            />
                            <p className="text-xs text-muted mt-1">Program is fixed to your department's course</p>
                          </div>
                          <div>
                            <label className="text-xs text-muted">Section Name</label>
                            <input
                              type="text"
                              className="input w-full"
                              value={batch.section}
                              onChange={(e) => updateBatch(index, 'section', e.target.value)}
                            />
                          </div>
                          <div>
                            <label className="text-xs text-muted">Student Count (per section)</label>
                            <input
                              type="number"
                              min="0"
                              className="input w-full"
                              value={batch.student_count}
                              onChange={(e) => updateBatch(index, 'student_count', parseInt(e.target.value) || 0)}
                            />
                            <p className="text-xs text-muted mt-1">Same count will apply to all years</p>
                          </div>
                          <div className="flex items-center justify-end pt-2">
                            {data.batches.length > 1 && (
                              <button
                                className="btn-ghost text-sm text-red-600"
                                onClick={() => {
                                  // Remove this batch
                                  setData(prev => {
                                    const newBatches = prev.batches.filter((_, i) => i !== index);
                                    // Re-index sections after removal
                                    const reindexedBatches = newBatches.map((b, i) => ({
                                      ...b,
                                      section: String.fromCharCode(65 + i), // A, B, C, D...
                                      code: `SECTION-${String.fromCharCode(65 + i)}`,
                                    }));
                                    return {
                                      ...prev,
                                      batches: reindexedBatches,
                                      num_batches: Math.max(1, prev.num_batches - 1),
                                    };
                                  });
                                }}
                              >Remove Section</button>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="flex gap-2">
                    <button className="btn-secondary" onClick={() => {
                      setData(prev => ({ ...prev, batches: [] }));
                      setStep(1);
                    }}>
                      Previous
                    </button>
                    <button
                      className="btn-primary"
                      onClick={() => {
                        // Validate that all sections have required fields
                        const invalidBatches = data.batches.filter(b =>
                          !b.section || !b.section.trim() || !b.code || !b.code.trim()
                        );

                        if (invalidBatches.length > 0) {
                          setError("Please fill in all section details (section name and code) before proceeding.");
                          return;
                        }

                        if (data.batches.length !== data.num_batches) {
                          setError("Number of sections doesn't match. Please add or remove sections to match the count.");
                          return;
                        }

                        setError("");
                        setStep(3);
                      }}
                      disabled={data.batches.length !== data.num_batches || data.batches.length === 0}
                    >
                      Next: Classrooms
                    </button>
                  </div>
                </>
              )}
            </div>
          )}

          {/* Step 3: Classroom Details */}
          {step === 3 && (
            <div className="card-content space-y-4">
              <div className="flex justify-between items-center">
                <h2 className="text-xl font-semibold">Step 3: Classroom Details</h2>
                <button
                  onClick={() => setImportMode(importMode === 'rooms' ? null : 'rooms')}
                  className="text-sm text-primary hover:underline"
                >
                  {importMode === 'rooms' ? "Back to Manual Entry" : "Import from CSV"}
                </button>
              </div>

              {importMode === 'rooms' ? (
                <DataImport
                  type="rooms"
                  onDataImported={(imported) => {
                    const newRooms = imported.map((r: any) => ({
                      code: r.code || r.Code || '',
                      capacity: parseInt(r.capacity || r.Capacity) || 40,
                      room_type: r.room_type || r.Type || r['Room Type'] || 'Lecture',
                      is_shared: (r.is_shared || r.Shared || r['Is Shared']) === true || (r.is_shared || r.Shared || r['Is Shared']) === 'true' || (r.is_shared || r.Shared || r['Is Shared']) === 'Yes'
                    }));
                    setData(prev => ({
                      ...prev,
                      classrooms: [...prev.classrooms, ...newRooms],
                      num_classrooms: prev.classrooms.length + newRooms.length
                    }));
                    setImportMode(null);
                  }}
                />
              ) : (
                <>
                  <button className="btn-secondary" onClick={addClassroom}>
                    + Add Classroom
                  </button>

                  <div className="space-y-3">
                    {data.classrooms.map((room, index) => (
                      <div key={index} className="card p-4 space-y-2">
                        <div className="grid grid-cols-2 gap-2">
                          <div>
                            <label className="text-xs text-muted">Room Code</label>
                            <input
                              type="text"
                              className="input w-full"
                              value={room.code}
                              onChange={(e) => updateClassroom(index, 'code', e.target.value)}
                            />
                          </div>
                          <div>
                            <label className="text-xs text-muted">Capacity</label>
                            <input
                              type="number"
                              className="input w-full"
                              value={room.capacity}
                              onChange={(e) => updateClassroom(index, 'capacity', parseInt(e.target.value) || 0)}
                            />
                          </div>
                          <div>
                            <label className="text-xs text-muted">Room Type</label>
                            <select
                              className="input w-full"
                              value={room.room_type}
                              onChange={(e) => updateClassroom(index, 'room_type', e.target.value)}
                            >
                              <option value="Lecture">Lecture Hall</option>
                              <option value="Lab">Laboratory</option>
                              <option value="Seminar">Seminar Room</option>
                              <option value="Tutorial">Tutorial Room</option>
                            </select>
                          </div>
                          <div className="flex items-center gap-2 pt-6">
                            <input
                              type="checkbox"
                              checked={room.is_shared}
                              onChange={(e) => updateClassroom(index, 'is_shared', e.target.checked)}
                            />
                            <label className="text-xs text-muted">Shared (University-wide)</label>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="flex gap-2">
                    <button className="btn-secondary" onClick={() => setStep(2)}>
                      Previous
                    </button>
                    <button className="btn-primary" onClick={() => setStep(4)}>
                      Next: Faculty
                    </button>
                  </div>
                </>
              )}
            </div>
          )}

          {/* Step 4: Faculty Details */}
          {step === 4 && (
            <div className="card-content space-y-4">
              <div className="flex justify-between items-center">
                <h2 className="text-xl font-semibold">Step 4: Faculty Details</h2>
                <button
                  onClick={() => setImportMode(importMode === 'faculty' ? null : 'faculty')}
                  className="text-sm text-primary hover:underline"
                >
                  {importMode === 'faculty' ? "Back to Manual Entry" : "Import Faculty CSV"}
                </button>
                <button
                  onClick={() => setImportMode(importMode === 'faculty_subjects' ? null : 'faculty_subjects')}
                  className="text-sm text-primary hover:underline ml-4"
                >
                  {importMode === 'faculty_subjects' ? "Back to Manual Entry" : "Import Faculty-Subject Mapping"}
                </button>
              </div>

              {importMode === 'faculty_subjects' ? (
                <DataImport
                  type="faculty_subjects"
                  onDataImported={(imported) => {
                    // Map subjects to faculty
                    setData(prev => {
                      const updatedFaculty = [...prev.faculty];

                      imported.forEach((row: any) => {
                        const email = row.faculty_email || row['Faculty Email'] || row.Email;
                        const subject = row.subject_name || row['Subject Name'] || row.Subject;

                        if (email && subject) {
                          const facultyIndex = updatedFaculty.findIndex(f => f.email.toLowerCase() === email.toLowerCase());
                          if (facultyIndex >= 0) {
                            const currentSubjects = updatedFaculty[facultyIndex].subjects_taught || [];
                            if (!currentSubjects.includes(subject)) {
                              updatedFaculty[facultyIndex] = {
                                ...updatedFaculty[facultyIndex],
                                subjects_taught: [...currentSubjects, subject]
                              };
                            }
                          }
                        }
                      });

                      return { ...prev, faculty: updatedFaculty };
                    });
                    setImportMode(null);
                    alert("Faculty-Subject mappings imported successfully!");
                  }}
                />
              ) : importMode === 'faculty' ? (
                <DataImport
                  type="faculty"
                  onDataImported={(imported) => {
                    const newFaculty = imported.map((f: any) => ({
                      faculty_id: f.faculty_id || f.ID || f.id || '',
                      name: f.name || f.Name || '',
                      email: f.email || f.Email || '',
                      rank: (f.rank || f.Rank || 'assistant_professor').toLowerCase().replace(' ', '_'),
                      subjects_taught: []
                    }));
                    setData(prev => ({
                      ...prev,
                      faculty: [...prev.faculty, ...newFaculty]
                    }));
                    setImportMode(null);
                  }}
                />
              ) : (
                <>
                  <button className="btn-secondary" onClick={addFaculty}>
                    + Add Faculty
                  </button>

                  <div className="space-y-3">
                    {data.faculty.map((faculty, index) => (
                      <div key={index} className="card p-4 space-y-2 relative group">
                        <button
                          className="absolute top-2 right-2 text-gray-400 hover:text-red-600 p-1"
                          onClick={() => {
                            setData(prev => ({
                              ...prev,
                              faculty: prev.faculty.filter((_, i) => i !== index)
                            }));
                          }}
                          title="Remove Faculty"
                        >
                          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M18 6 6 18" /><path d="m6 6 18 18" /></svg>
                        </button>
                        <div className="grid grid-cols-2 gap-2">
                          <div>
                            <label className="text-xs text-muted">Faculty ID</label>
                            <input
                              type="text"
                              className="input w-full"
                              value={faculty.faculty_id}
                              onChange={(e) => updateFaculty(index, 'faculty_id', e.target.value)}
                            />
                          </div>
                          <div>
                            <label className="text-xs text-muted">Name</label>
                            <input
                              type="text"
                              className="input w-full"
                              value={faculty.name}
                              onChange={(e) => updateFaculty(index, 'name', e.target.value)}
                            />
                          </div>
                          <div>
                            <label className="text-xs text-muted">Email *</label>
                            <input
                              type="email"
                              className="input w-full"
                              value={faculty.email}
                              onChange={(e) => updateFaculty(index, 'email', e.target.value)}
                              required
                            />
                          </div>
                          <div>
                            <label className="text-xs text-muted">Rank</label>
                            <select
                              className="input w-full"
                              value={faculty.rank}
                              onChange={(e) => updateFaculty(index, 'rank', e.target.value)}
                            >
                              <option value="professor">Professor</option>
                              <option value="associate_professor">Associate Professor</option>
                              <option value="assistant_professor">Assistant Professor</option>
                              <option value="hod">Head of Department</option>
                              <option value="lecturer">Lecturer</option>
                            </select>
                          </div>
                        </div>
                        <div>
                          <label className="text-xs text-muted">Subjects Taught</label>
                          <div className="text-xs p-2 bg-gray-50 rounded border min-h-[38px]">
                            {faculty.subjects_taught && faculty.subjects_taught.length > 0 ? (
                              <div className="flex flex-wrap gap-1">
                                {faculty.subjects_taught.map((s, i) => (
                                  <span key={i} className="bg-blue-100 text-blue-800 px-1.5 py-0.5 rounded text-[10px]">{s}</span>
                                ))}
                              </div>
                            ) : (
                              <span className="text-gray-400 italic">Import mapping to populate</span>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="flex gap-2">
                    <button className="btn-secondary" onClick={() => setStep(3)}>
                      Previous
                    </button>
                    <button className="btn-primary" onClick={() => setStep(5)}>
                      Next: Curriculum
                    </button>
                  </div>
                </>
              )}
            </div>
          )}

          {/* Step 5: Curriculum */}
          {step === 5 && (
            <div className="card-content space-y-4">
              <div className="flex justify-between items-center">
                <h2 className="text-xl font-semibold">Step 5: Year-wise Curriculum</h2>
                <button
                  onClick={() => setImportMode(importMode === 'subjects' ? null : 'subjects')}
                  className="text-sm text-primary hover:underline"
                >
                  {importMode === 'subjects' ? "Back to Manual Entry" : "Import Subjects CSV"}
                </button>
              </div>

              {importMode === 'subjects' ? (
                <DataImport
                  type="subjects"
                  onDataImported={(imported) => {
                    // Group by Year and Semester
                    const grouped = new Map<string, any>();

                    imported.forEach((row: any) => {
                      const year = parseInt(row.year || row.Year) || 1;
                      const semester = parseInt(row.semester || row.Semester) || 1;
                      const key = `${year}-${semester}`;

                      if (!grouped.has(key)) {
                        grouped.set(key, {
                          year,
                          semester,
                          subjects: [],
                          is_core: true
                        });
                      }

                      const entry = grouped.get(key);
                      // Handle both new 'subjects.csv' format (name) and potential legacy formats
                      const subjectName = row.name || row.Name || row.subject_name || row['Subject Name'] || row.Subject;
                      const credits = parseInt(row.credits || row.Credits) || 3;

                      if (subjectName) {
                        entry.subjects.push({
                          name: subjectName,
                          credits: credits
                        });
                      }
                    });

                    setData(prev => ({
                      ...prev,
                      curriculum: [...prev.curriculum, ...Array.from(grouped.values())]
                    }));
                    setImportMode(null);
                  }}
                />
              ) : (
                <>
                  <p className="text-sm text-muted">
                    Add subjects for each year and semester. Type subject names to see suggestions.
                  </p>

                  <button className="btn-secondary" onClick={addCurriculumYear}>
                    + Add Year/Semester
                  </button>

                  <div className="space-y-3">
                    {data.curriculum.map((curr, index) => (
                      <div key={index} className="card p-4 space-y-2">
                        <div className="grid grid-cols-2 gap-2">
                          <div>
                            <label className="text-xs text-muted">Year</label>
                            <input
                              type="number"
                              min="1"
                              className="input w-full"
                              value={curr.year}
                              onChange={(e) => updateCurriculum(index, 'year', parseInt(e.target.value) || 1)}
                            />
                          </div>
                          <div>
                            <label className="text-xs text-muted">Semester</label>
                            <input
                              type="number"
                              min="1"
                              max="2"
                              className="input w-full"
                              value={curr.semester}
                              onChange={(e) => updateCurriculum(index, 'semester', parseInt(e.target.value) || 1)}
                            />
                          </div>

                        </div>
                        <div>
                          <label className="text-xs text-muted">Subjects</label>
                          <div className="space-y-2">
                            {curr.subjects.length === 0 ? (
                              <button
                                type="button"
                                className="btn-secondary text-sm w-full"
                                onClick={() => {
                                  updateCurriculum(index, 'subjects', [{ name: '', credits: 3 }]);
                                }}
                              >
                                + Add Subject
                              </button>
                            ) : (
                              <>
                                {curr.subjects.map((subject: any, subIndex: number) => (
                                  <div key={subIndex} className="flex gap-2 items-center">
                                    <SubjectAutocomplete
                                      value={subject?.name || ''}
                                      onChange={(newValue) => {
                                        const newSubjects = [...curr.subjects];
                                        newSubjects[subIndex] = { ...(newSubjects[subIndex] || { credits: 3 }), name: newValue };
                                        // Don't filter while user is typing - only update the array
                                        updateCurriculum(index, 'subjects', newSubjects);
                                      }}
                                      placeholder="Type to search subjects..."
                                      className="flex-1"
                                    />
                                    <input
                                      type="number"
                                      min="0"
                                      className="input w-24"
                                      value={subject?.credits ?? 3}
                                      onChange={(e) => {
                                        const newSubjects = [...curr.subjects];
                                        const credits = parseInt(e.target.value) || 0;
                                        newSubjects[subIndex] = { ...(newSubjects[subIndex] || { name: '' }), credits };
                                        updateCurriculum(index, 'subjects', newSubjects);
                                      }}
                                    />
                                    <button
                                      type="button"
                                      className="btn-secondary text-sm px-3"
                                      onClick={() => {
                                        const newSubjects = curr.subjects.filter((_, i) => i !== subIndex);
                                        updateCurriculum(index, 'subjects', newSubjects);
                                      }}
                                    >
                                      Remove
                                    </button>
                                  </div>
                                ))}
                                <button
                                  type="button"
                                  className="btn-secondary text-sm w-full"
                                  onClick={() => {
                                    const newSubjects = [...curr.subjects, { name: '', credits: 3 }];
                                    updateCurriculum(index, 'subjects', newSubjects);
                                  }}
                                >
                                  + Add Subject
                                </button>
                              </>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="flex gap-2">
                    <button className="btn-secondary" onClick={() => setStep(4)}>
                      Previous
                    </button>
                    <button
                      className="btn-primary"
                      onClick={handleSubmit}
                      disabled={loading}
                    >
                      {loading ? "Submitting..." : "Complete Onboarding"}
                    </button>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
