"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { timetablesAPI, batchesAPI, curriculumAPI } from "@/lib/api";

export default function HoDCreateTimetablePage() {
    const router = useRouter();
    const [batches, setBatches] = useState<any[]>([]);
    const [selectedBatch, setSelectedBatch] = useState<number | null>(null);
    const [semester, setSemester] = useState<number>(1);
    const [loading, setLoading] = useState(false);

    // Configuration State
    const [workingDays, setWorkingDays] = useState<string[]>(['Mon', 'Tue', 'Wed', 'Thu', 'Fri']);
    const [lecturesPerDay, setLecturesPerDay] = useState<number>(6);

    // Special Classes State
    const [specialClasses, setSpecialClasses] = useState<Array<{
        teacher_name: string;
        subject_name: string;
        day: string;
        period: number;
        temp_id: number; // For UI key
    }>>([]);

    // New Special Class Form State
    const [newSpecialClass, setNewSpecialClass] = useState({
        teacher_name: "",
        subject_name: "",
        day: "Mon",
        period: 1
    });

    // Elective Selection State
    const [availableElectives, setAvailableElectives] = useState<any[]>([]);
    const [selectedElectives, setSelectedElectives] = useState<number[]>([]);
    const [fetchingElectives, setFetchingElectives] = useState(false);

    useEffect(() => {
        loadBatches();
    }, []);

    const loadBatches = async () => {
        try {
            const data = await batchesAPI.getAll();
            setBatches(Array.isArray(data) ? data : []);
        } catch (err) {
            console.error("Failed to load batches:", err);
        }
    };

    // Fetch electives when Batch/Semester changes
    useEffect(() => {
        if (!selectedBatch || !semester) {
            setAvailableElectives([]);
            setSelectedElectives([]);
            return;
        }

        const fetchElectives = async () => {
            setFetchingElectives(true);
            try {
                const batch = batches.find(b => b.id === selectedBatch);
                if (batch && batch.course_id) {
                    const curriculum = await curriculumAPI.getAll(batch.course_id, undefined); // Fetch all for now, or filter by course
                    // Filter by semester and is_elective
                    // Note: curriculumAPI.getAll returns Curriculum entries. access entry.subject
                    // We need to filter backend-side or client-side.
                    // Let's filter client side for now.

                    const electives = curriculum
                        .filter((c: any) => c.semester === semester && c.subject.is_elective)
                        .map((c: any) => c.subject);

                    // Remove duplicates
                    const uniqueElectives = Array.from(new Map(electives.map((s: any) => [s.id, s])).values());

                    setAvailableElectives(uniqueElectives as any[]);
                    // Default check all
                    setSelectedElectives(uniqueElectives.map((s: any) => s.id));
                }
            } catch (err) {
                console.error("Failed to fetch electives", err);
            } finally {
                setFetchingElectives(false);
            }
        };

        fetchElectives();

    }, [selectedBatch, semester, batches]);

    const toggleElective = (id: number) => {
        if (selectedElectives.includes(id)) {
            setSelectedElectives(selectedElectives.filter(eid => eid !== id));
        } else {
            setSelectedElectives([...selectedElectives, id]);
        }
    };

    const handleDayToggle = (day: string) => {
        if (workingDays.includes(day)) {
            setWorkingDays(workingDays.filter(d => d !== day));
        } else {
            setWorkingDays([...workingDays, day]);
        }
    };

    const addSpecialClass = () => {
        if (!newSpecialClass.teacher_name.trim() || !newSpecialClass.subject_name.trim()) {
            alert("Please enter both teacher and subject names");
            return;
        }

        setSpecialClasses([
            ...specialClasses,
            {
                teacher_name: newSpecialClass.teacher_name,
                subject_name: newSpecialClass.subject_name,
                day: newSpecialClass.day,
                period: Number(newSpecialClass.period),
                temp_id: Date.now()
            }
        ]);

        // Reset form
        setNewSpecialClass({
            ...newSpecialClass,
            teacher_name: "",
            subject_name: ""
        });
    };

    const removeSpecialClass = (id: number) => {
        setSpecialClasses(specialClasses.filter(sc => sc.temp_id !== id));
    };

    const handleGenerate = async () => {
        if (!selectedBatch) {
            alert("Please select a batch");
            return;
        }
        if (workingDays.length === 0) {
            alert("Please select at least one working day");
            return;
        }

        setLoading(true);
        try {
            // Prepare special classes payload (remove temp_id)
            const specialClassesPayload = specialClasses.map(({ temp_id, ...rest }) => rest);

            // Use new V2 Generator (Priority Queue based)
            const result = await timetablesAPI.generatePriorityQueue({
                batch_ids: [selectedBatch!],
                semester: semester,
                working_days: workingDays,
                lectures_per_day: lecturesPerDay,
                working_days: workingDays,
                lectures_per_day: lecturesPerDay,
                special_classes: specialClassesPayload,
                selected_electives: selectedElectives // Pass selection
            });

            if (result.success && result.candidates) {
                // Collect all timetable IDs from all candidates
                const allIds: number[] = [];
                result.candidates.forEach((c: any) => {
                    c.timetables.forEach((t: any) => allIds.push(t.id));
                });

                if (allIds.length > 0) {
                    // Redirect directly to the generated timetable view for the first option
                    router.push(`/hod/generated-timetable?id=${allIds[0]}`);
                } else {
                    alert('No timetables generated');
                }
            } else {
                alert(result.message || 'Generation failed');
            }
        } catch (err: any) {
            console.error(err);
            alert(err.message || "Failed to generate timetable");
        } finally {
            setLoading(false);
        }
    };



    return (
        <div className="space-y-6 max-w-4xl mx-auto pb-20">
            <h2 className="text-2xl font-semibold mb-6">Create Timetable</h2>

            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 space-y-8">
                {/* Section 1: Batch & Semester */}
                <div>
                    <h3 className="text-lg font-medium mb-4 text-gray-900 border-b pb-2">1. Batch & Semester</h3>
                    <div className="grid md:grid-cols-2 gap-6">
                        <div>
                            <label className="text-sm font-medium mb-2 block text-gray-700">Select Batch</label>
                            <select
                                className="w-full p-2.5 bg-white border border-gray-300 rounded-lg text-gray-900 text-sm focus:ring-primary focus:border-primary"
                                value={selectedBatch || ""}
                                onChange={(e) => {
                                    const batchId = parseInt(e.target.value) || null;
                                    setSelectedBatch(batchId);

                                    if (batchId) {
                                        const batch = batches.find(b => b.id === batchId);
                                        if (batch) {
                                            // Set default semester to the first semester of the year
                                            // Year 1 -> 1, Year 2 -> 3, etc.
                                            setSemester((batch.year * 2) - 1);
                                        }
                                    } else {
                                        setSemester(1);
                                    }
                                }}
                            >
                                <option value="">Select a batch</option>
                                {batches.map((b) => (
                                    <option key={b.id} value={b.id}>
                                        {b.code} - {b.program} (Year {b.year}, Section {b.section})
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div>
                            <label className="text-sm font-medium mb-2 block text-gray-700">Semester</label>
                            <div className="flex gap-2 flex-wrap">
                                {(() => {
                                    const batch = batches.find(b => b.id === selectedBatch);
                                    if (!batch) return (
                                        <div className="text-sm text-gray-500 italic">Select a batch to see semesters</div>
                                    );

                                    // Calculate valid semesters for the year
                                    // Year 1: 1, 2
                                    // Year 2: 3, 4
                                    // Year 3: 5, 6
                                    // Year 4: 7, 8
                                    const startSem = (batch.year * 2) - 1;
                                    const endSem = batch.year * 2;
                                    const validSemesters = [startSem, endSem];

                                    return validSemesters.map((sem) => (
                                        <button
                                            key={sem}
                                            onClick={() => setSemester(sem)}
                                            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors border ${semester === sem
                                                ? 'bg-primary text-white border-primary'
                                                : 'bg-white hover:bg-gray-50 text-gray-700 border-gray-200'
                                                }`}
                                        >
                                            Semester {sem}
                                        </button>
                                    ));
                                })()}
                            </div>
                            <p className="text-xs text-muted mt-2">
                                {selectedBatch && batches.find(b => b.id === selectedBatch)
                                    ? `Year ${batches.find(b => b.id === selectedBatch)!.year} students`
                                    : 'Select a batch first'
                                }
                            </p>
                        </div>
                    </div>
                </div>

                {/* Section 2: Schedule Configuration */}
                <div>
                    <h3 className="text-lg font-medium mb-4 text-gray-900 border-b pb-2">2. Schedule Configuration</h3>
                    <div className="space-y-6">
                        <div>
                            <label className="text-sm font-medium mb-2 block text-gray-700">Working Days</label>
                            <div className="flex flex-wrap gap-2">
                                {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
                                    <button
                                        key={day}
                                        type="button"
                                        onClick={() => handleDayToggle(day)}
                                        className={`px-3 py-1.5 rounded-lg text-sm font-medium border transition-colors ${workingDays.includes(day)
                                            ? "bg-primary text-white border-primary"
                                            : "bg-white border-gray-200 text-gray-600 hover:bg-gray-50"
                                            }`}
                                    >
                                        {day}
                                    </button>
                                ))}
                            </div>
                            <p className="text-xs text-muted mt-1">{workingDays.length} days selected</p>
                        </div>

                        {/* Lectures Per Day */}
                        <div>
                            <label className="text-sm font-medium mb-2 block text-gray-700">
                                Lectures Per Day: <span className="font-bold text-primary">{lecturesPerDay}</span>
                            </label>
                            <div className="flex items-center gap-4">
                                <span className="text-xs text-gray-500">4</span>
                                <input
                                    type="range"
                                    min={4}
                                    max={10}
                                    value={lecturesPerDay}
                                    onChange={(e) => setLecturesPerDay(parseInt(e.target.value))}
                                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-primary"
                                />
                                <span className="text-xs text-gray-500">10</span>
                            </div>
                            <div className="mt-3 p-3 bg-blue-50 text-blue-700 text-xs rounded-lg border border-blue-100 flex items-start gap-2">
                                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" className="w-4 h-4 mt-0.5 flex-shrink-0">
                                    <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                                </svg>
                                <span>
                                    Total slots: {workingDays.length} days × {lecturesPerDay} lectures = <strong>{workingDays.length * lecturesPerDay} slots</strong>.
                                    Lunch break will be automatically scheduled at period {
                                        lecturesPerDay % 2 !== 0 ? (lecturesPerDay + 1) / 2 : lecturesPerDay / 2
                                    }.
                                </span>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Section 3: Special Classes (Priority 1) */}
                <div>
                    <h3 className="text-lg font-medium mb-4 text-gray-900 border-b pb-2 flex items-center justify-between">
                        <span>3. Special Classes (Optional)</span>
                        <span className="text-xs font-normal bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full">High Priority</span>
                    </h3>

                    <div className="space-y-4">
                        <div className="grid grid-cols-1 md:grid-cols-5 gap-3 items-end bg-gray-50 p-4 rounded-lg border border-gray-200">
                            <div className="md:col-span-2">
                                <label className="text-xs font-medium mb-1 block text-gray-600">Teacher Name</label>
                                <input
                                    type="text"
                                    className="w-full p-2 text-sm border border-gray-300 rounded-md"
                                    placeholder="e.g. Guest Lecturer A"
                                    value={newSpecialClass.teacher_name}
                                    onChange={(e) => setNewSpecialClass({ ...newSpecialClass, teacher_name: e.target.value })}
                                />
                            </div>
                            <div className="md:col-span-1">
                                <label className="text-xs font-medium mb-1 block text-gray-600">Subject Name</label>
                                <input
                                    type="text"
                                    className="w-full p-2 text-sm border border-gray-300 rounded-md"
                                    placeholder="e.g. Special Topic"
                                    value={newSpecialClass.subject_name}
                                    onChange={(e) => setNewSpecialClass({ ...newSpecialClass, subject_name: e.target.value })}
                                />
                            </div>
                            <div className="md:col-span-1 flex gap-2">
                                <div className="w-1/2">
                                    <label className="text-xs font-medium mb-1 block text-gray-600">Day</label>
                                    <select
                                        className="w-full p-2 text-sm border border-gray-300 rounded-md"
                                        value={newSpecialClass.day}
                                        onChange={(e) => setNewSpecialClass({ ...newSpecialClass, day: e.target.value })}
                                    >
                                        {workingDays.map(d => (
                                            <option key={d} value={d}>{d}</option>
                                        ))}
                                    </select>
                                </div>
                                <div className="w-1/2">
                                    <label className="text-xs font-medium mb-1 block text-gray-600">Period</label>
                                    <select
                                        className="w-full p-2 text-sm border border-gray-300 rounded-md"
                                        value={newSpecialClass.period}
                                        onChange={(e) => setNewSpecialClass({ ...newSpecialClass, period: parseInt(e.target.value) })}
                                    >
                                        {Array.from({ length: lecturesPerDay }, (_, i) => i + 1).map(p => (
                                            <option key={p} value={p}>{p}</option>
                                        ))}
                                    </select>
                                </div>
                            </div>
                            <div className="md:col-span-1">
                                <button
                                    onClick={addSpecialClass}
                                    className="w-full py-2 bg-indigo-600 text-white text-sm font-medium rounded-md hover:bg-indigo-700 transition-colors"
                                >
                                    Add Class
                                </button>
                            </div>
                        </div>

                        {/* List of added special classes */}
                        {specialClasses.length > 0 && (
                            <div className="border rounded-lg overflow-hidden">
                                <table className="min-w-full divide-y divide-gray-200">
                                    <thead className="bg-gray-50">
                                        <tr>
                                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Teacher</th>
                                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Subject</th>
                                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Slot</th>
                                            <th className="px-4 py-2 text-right text-xs font-medium text-gray-500 uppercase">Action</th>
                                        </tr>
                                    </thead>
                                    <tbody className="bg-white divide-y divide-gray-200">
                                        {specialClasses.map((sc) => {
                                            return (
                                                <tr key={sc.temp_id}>
                                                    <td className="px-4 py-2 text-sm text-gray-900">{sc.teacher_name}</td>
                                                    <td className="px-4 py-2 text-sm text-gray-500">{sc.subject_name}</td>
                                                    <td className="px-4 py-2 text-sm text-gray-500">
                                                        <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                                                            {sc.day} - P{sc.period}
                                                        </span>
                                                    </td>
                                                    <td className="px-4 py-2 text-right text-sm font-medium">
                                                        <button
                                                            onClick={() => removeSpecialClass(sc.temp_id)}
                                                            className="text-red-600 hover:text-red-900"
                                                        >
                                                            Remove
                                                        </button>
                                                    </td>
                                                </tr>
                                            );
                                        })}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </div>
                </div>

                {/* Section 4: Elective Selection */}
                <div>
                    <h3 className="text-lg font-medium mb-4 text-gray-900 border-b pb-2">4. Elective Selection</h3>
                    <p className="text-sm text-gray-500 mb-3">Select which elective subjects to include in the schedule for this semester.</p>

                    {fetchingElectives ? (
                        <div className="text-sm text-gray-500 italic">Loading electives...</div>
                    ) : availableElectives.length === 0 ? (
                        <div className="text-sm text-gray-500 italic p-3 bg-gray-50 rounded-lg border border-dashed border-gray-300">
                            No elective subjects found for this semester.
                        </div>
                    ) : (
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                            {availableElectives.map((sub) => (
                                <label
                                    key={sub.id}
                                    className={`flex items-start gap-3 p-3 rounded-lg border cursor-pointer transition-all ${selectedElectives.includes(sub.id)
                                            ? 'bg-blue-50 border-blue-200 shadow-sm'
                                            : 'bg-white border-gray-200 hover:bg-gray-50'
                                        }`}
                                >
                                    <input
                                        type="checkbox"
                                        checked={selectedElectives.includes(sub.id)}
                                        onChange={() => toggleElective(sub.id)}
                                        className="mt-1 h-4 w-4 text-primary border-gray-300 rounded focus:ring-primary"
                                    />
                                    <div>
                                        <div className="font-medium text-sm text-gray-900">{sub.name}</div>
                                        <div className="text-xs text-gray-500">{sub.code || 'No Code'} • Basket {sub.basket_id || 'N/A'}</div>
                                    </div>
                                </label>
                            ))}
                        </div>
                    )}
                </div>



                {/* Action Button */}
                <div className="pt-4 border-t flex justify-end">
                    <button
                        onClick={handleGenerate}
                        disabled={loading || !selectedBatch}
                        className={`px-6 py-2.5 rounded-lg font-medium text-white shadow-sm transition-all ${loading || !selectedBatch
                            ? 'bg-gray-400 cursor-not-allowed'
                            : 'bg-green-600 hover:bg-green-700 active:bg-green-800 hover:shadow'
                            }`}
                    >
                        {loading ? (
                            <div className="flex items-center gap-2">
                                <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
                                <span>Generating...</span>
                            </div>
                        ) : (
                            "Generate Timetable"
                        )}
                    </button>
                </div>
            </div>
        </div>
    );
}
