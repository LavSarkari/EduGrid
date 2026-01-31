"use client";

import { useMemo } from "react";
import Link from "next/link";
import { getUserData } from "@/lib/api";
import Hero from "@/components/Hero";

export default function StudentDashboard() {
    const user = getUserData();

    return (
        <div className="space-y-6">
            <Hero
                badge="STUDENT PORTAL"
                title={`Welcome, ${user?.first_name || 'Student'}!`}
                subtitle="Manage your academic journey, select electives, and view your schedule."
                primaryAction={{ href: "/student/electives", label: "Select Electives" }}
            />

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {/* Elective Card */}
                <div className="card p-6 flex flex-col justify-between">
                    <div>
                        <div className="w-12 h-12 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center text-2xl mb-4">
                            🎓
                        </div>
                        <h3 className="text-lg font-semibold mb-2">Elective Selection</h3>
                        <p className="text-sm text-muted">
                            Choose your elective subjects for the upcoming semester.
                        </p>
                    </div>
                    <Link href="/student/electives" className="btn-primary w-full mt-4 text-center">
                        Go to Selection
                    </Link>
                </div>

                {/* Timetable Card */}
                <div className="card p-6 flex flex-col justify-between opacity-70">
                    <div>
                        <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center text-2xl mb-4">
                            📅
                        </div>
                        <h3 className="text-lg font-semibold mb-2">My Timetable</h3>
                        <p className="text-sm text-muted">
                            View your personalized weekly schedule.
                        </p>
                    </div>
                    <button disabled className="btn-secondary w-full mt-4 cursor-not-allowed">
                        Coming Soon
                    </button>
                </div>
            </div>
        </div>
    );
}

