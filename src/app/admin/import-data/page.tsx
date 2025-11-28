"use client";

import { useState } from "react";
import DataImport from "@/components/DataImport";
import { Upload, Users, BookOpen, GraduationCap, Building2 } from "lucide-react";

export default function AdminImportDataPage() {
    const [activeType, setActiveType] = useState<"faculty" | "batches" | "rooms" | "subjects" | null>(null);

    const importOptions = [
        { id: "faculty", label: "Faculty", icon: Users, description: "Import faculty members details" },
        { id: "batches", label: "Batches", icon: GraduationCap, description: "Import student batches and sections" },
        { id: "rooms", label: "Rooms", icon: Building2, description: "Import classrooms and labs" },
        { id: "subjects", label: "Subjects", icon: BookOpen, description: "Import course subjects and curriculum" },
    ];

    return (
        <div className="space-y-6">
            <div>
                <h2 className="text-2xl font-semibold">Import Data</h2>
                <p className="text-muted">Bulk upload data using CSV or Excel files.</p>
            </div>

            {!activeType ? (
                <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                    {importOptions.map((option) => (
                        <button
                            key={option.id}
                            onClick={() => setActiveType(option.id as any)}
                            className="card p-6 flex flex-col items-center text-center gap-4 hover:border-primary transition-colors group"
                        >
                            <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center text-primary group-hover:bg-primary group-hover:text-white transition-colors">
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
                <div className="space-y-4">
                    <button
                        onClick={() => setActiveType(null)}
                        className="text-sm text-muted hover:text-black flex items-center gap-1"
                    >
                        ← Back to options
                    </button>

                    <div className="card">
                        <div className="card-header capitalize">Import {activeType}</div>
                        <div className="card-content">
                            <DataImport
                                type={activeType}
                                onSuccess={() => {
                                    // Optional: show success toast or redirect
                                }}
                            />
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
