"use client";

import { useState } from "react";
import DataImport from "@/components/DataImport";
import SmartImport from "@/components/SmartImport";
import { Upload, Users, BookOpen, GraduationCap, Building2, FileSpreadsheet, Info } from "lucide-react";

export default function HoDImportDataPage() {
    const [activeType, setActiveType] = useState<"faculty" | "batches" | "rooms" | "subjects" | "faculty_subjects" | "master" | null>(null);

    const importOptions = [
        { id: "master", label: "Master Data Import", icon: FileSpreadsheet, description: "Import all data (Faculty, Subjects, Rooms, Batches) in one Excel file." },
        { id: "faculty", label: "Faculty", icon: Users, description: "Import faculty members details" },
        { id: "batches", label: "Batches", icon: GraduationCap, description: "Import student batches and sections" },
        { id: "rooms", label: "Rooms", icon: Building2, description: "Import classrooms and labs" },
        { id: "subjects", label: "Subjects", icon: BookOpen, description: "Import course subjects and curriculum" },
        { id: "faculty_subjects", label: "Faculty Subjects", icon: Users, description: "Map faculty to multiple subjects" },
    ];

    return (
        <div className="space-y-6">
            <div>
                <h2 className="text-2xl font-semibold">Import Data</h2>
                <p className="text-muted">Bulk upload data using CSV or Excel files.</p>
            </div>

            {!activeType ? (
                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {importOptions.map((option) => (
                        <button
                            key={option.id}
                            onClick={() => setActiveType(option.id as any)}
                            className={`card p-6 flex flex-col items-center text-center gap-4 hover:border-primary transition-colors group ${option.id === 'master' ? 'border-blue-200 bg-blue-50/30' : ''}`}
                        >
                            <div className={`w-12 h-12 rounded-full flex items-center justify-center transition-colors ${option.id === 'master' ? 'bg-blue-100 text-blue-600 group-hover:bg-blue-600 group-hover:text-white' : 'bg-primary/10 text-primary group-hover:bg-primary group-hover:text-white'}`}>
                                <option.icon size={24} />
                            </div>
                            <div>
                                <h3 className="font-semibold">{option.label}</h3>
                                <p className="text-xs text-muted mt-1">{option.description}</p>
                            </div>
                        </button>
                    ))}
                </div>
            ) : (
                <div className="grid lg:grid-cols-3 gap-6">
                    <div className="lg:col-span-2 space-y-4">
                        <button
                            onClick={() => setActiveType(null)}
                            className="text-sm text-muted hover:text-black flex items-center gap-1"
                        >
                            ← Back to options
                        </button>

                        <div className="card">
                            <div className="card-header capitalize flex items-center gap-2">
                                {activeType === 'master' ? <FileSpreadsheet className="w-5 h-5 text-blue-600" /> : <Upload className="w-5 h-5" />}
                                Import {activeType === 'master' ? 'Master Data' : activeType}
                            </div>
                            <div className="card-content">
                                {activeType === 'master' ? (
                                    <SmartImport onSuccess={() => {
                                        // Optional: redirect to generated timetables or show success
                                        alert("Master data import successful!");
                                    }} />
                                ) : (
                                    <DataImport
                                        type={activeType}
                                        onSuccess={() => {
                                            // Optional: show success toast
                                        }}
                                    />
                                )}
                            </div>
                        </div>
                    </div>

                    <div className="lg:col-span-1">
                        <ImportGuidelines type={activeType} />
                    </div>
                </div>
            )}
        </div>
    );
}

function ImportGuidelines({ type }: { type: string }) {
    const guidelines = {
        master: {
            title: "Master Data Guidelines",
            content: (
                <div className="space-y-3 text-sm">
                    <p>The Master Data Import allows you to upload a single Excel file to create all your foundational data at once.</p>
                    <div className="space-y-2">
                        <h4 className="font-medium text-blue-700">Required Sheets:</h4>
                        <ul className="list-disc pl-4 space-y-1 text-muted-foreground">
                            <li><strong>Faculty:</strong> Name, Email, Rank, ID.</li>
                            <li><strong>Subjects:</strong> Name, Code, Credits, Type.</li>
                            <li><strong>Rooms:</strong> Code, Capacity, Type.</li>
                            <li><strong>Batches:</strong> Code, Year, Section, Count.</li>
                        </ul>
                    </div>
                    <div className="bg-blue-50 p-3 rounded border border-blue-100 text-blue-800 text-xs">
                        <strong>Tip:</strong> Use the "Download Master Data Template" button to get the correct format.
                    </div>
                </div>
            )
        },
        faculty: {
            title: "Faculty Import Guidelines",
            content: (
                <div className="space-y-3 text-sm">
                    <p>Upload a CSV or Excel file with the following columns:</p>
                    <ul className="list-disc pl-4 space-y-1 text-muted-foreground">
                        <li><strong>name:</strong> Full name of the faculty member.</li>
                        <li><strong>email:</strong> Official email address (Required).</li>
                        <li><strong>faculty_id:</strong> Unique ID (Optional).</li>
                        <li><strong>rank:</strong> e.g., Professor, Assistant Professor.</li>
                    </ul>
                </div>
            )
        },
        batches: {
            title: "Batches Import Guidelines",
            content: (
                <div className="space-y-3 text-sm">
                    <p>Define student batches/sections. Columns:</p>
                    <ul className="list-disc pl-4 space-y-1 text-muted-foreground">
                        <li><strong>code:</strong> Unique batch code (e.g., CSE-2024-A).</li>
                        <li><strong>year:</strong> Academic year (1, 2, 3, 4).</li>
                        <li><strong>section:</strong> Section name (A, B, C).</li>
                        <li><strong>student_count:</strong> Number of students.</li>
                    </ul>
                </div>
            )
        },
        rooms: {
            title: "Rooms Import Guidelines",
            content: (
                <div className="space-y-3 text-sm">
                    <p>Define classrooms and labs. Columns:</p>
                    <ul className="list-disc pl-4 space-y-1 text-muted-foreground">
                        <li><strong>code:</strong> Room number/name (e.g., R-101).</li>
                        <li><strong>capacity:</strong> Seating capacity.</li>
                        <li><strong>room_type:</strong> Lecture, Lab, Seminar.</li>
                    </ul>
                </div>
            )
        },
        subjects: {
            title: "Subjects Import Guidelines",
            content: (
                <div className="space-y-3 text-sm">
                    <p>Define course curriculum. Columns:</p>
                    <ul className="list-disc pl-4 space-y-1 text-muted-foreground">
                        <li><strong>name:</strong> Subject name.</li>
                        <li><strong>code:</strong> Subject code (e.g., CS101).</li>
                        <li><strong>credits:</strong> Number of credits.</li>
                        <li><strong>type:</strong> Lecture or Lab.</li>
                    </ul>
                </div>
            )
        },
        faculty_subjects: {
            title: "Faculty-Subject Mapping Guidelines",
            content: (
                <div className="space-y-3 text-sm">
                    <p>Link faculty members to the subjects they teach. Columns:</p>
                    <ul className="list-disc pl-4 space-y-1 text-muted-foreground">
                        <li><strong>faculty_email:</strong> Faculty's official email.</li>
                        <li><strong>subject_name:</strong> Exact name of the subject.</li>
                        <li><strong>is_primary:</strong> True/False (Optional).</li>
                    </ul>
                </div>
            )
        }
    };

    const info = guidelines[type as keyof typeof guidelines];

    if (!info) return null;

    return (
        <div className="card bg-gray-50 border-gray-200">
            <div className="card-header border-b border-gray-200 pb-3">
                <h3 className="font-semibold flex items-center gap-2 text-gray-700">
                    <Info className="w-4 h-4" />
                    {info.title}
                </h3>
            </div>
            <div className="card-content pt-4">
                {info.content}
            </div>
        </div>
    );
}
