"use client";

import { useState, useEffect } from "react";
import { useAuth } from "@/lib/hooks/useAuth";
import LoadingSpinner from "@/components/LoadingSpinner";

interface WorkloadStats {
  faculty_name: string;
  total_classes_per_week: number;
  lab_classes: number;
  theory_classes: number;
  unique_subjects: number;
  unique_batches: number;
  classes_per_day: Record<string, number>;
  average_per_day: number;
}

interface ClassSchedule {
  day: string;
  period: number;
  subject: string;
  batch: string;
  room: string;
  is_lab: boolean;
}

export default function TeacherDashboard() {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState<WorkloadStats | null>(null);
  const [weeklySchedule, setWeeklySchedule] = useState<Record<string, Record<number, ClassSchedule[]>>>({});
  const [error, setError] = useState<string | null>(null);

  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const periods = [1, 2, 3, 4, 5, 6, 7];

  useEffect(() => {
    if (user?.role === 'teacher') {
      loadTeacherData();
    }
  }, [user]);

  const loadTeacherData = async () => {
    setLoading(true);
    setError(null);

    try {
      const token = localStorage.getItem('access_token');
      if (!token) {
        setError('Not authenticated');
        return;
      }

      // Load workload stats
      const statsResponse = await fetch('http://localhost:8000/api/v1/timetables/teacher/workload-stats/', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        credentials: 'include'
      });

      if (statsResponse.ok) {
        const statsData = await statsResponse.json();
        setStats(statsData);
      } else {
        const errorData = await statsResponse.json();
        setError(errorData.error || 'Failed to load statistics');
      }

      // Load weekly schedule
      const scheduleResponse = await fetch('http://localhost:8000/api/v1/timetables/teacher/weekly-schedule/', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        credentials: 'include'
      });

      if (scheduleResponse.ok) {
        const scheduleData = await scheduleResponse.json();
        setWeeklySchedule(scheduleData.weekly_schedule || {});
      }

    } catch (error) {
      console.error('Error loading teacher data:', error);
      setError('Failed to load your schedule');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <LoadingSpinner size="large" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6">
        <div className="card bg-red-50 border-red-200">
          <div className="card-content">
            <h3 className="text-red-700 font-semibold mb-2">Error Loading Dashboard</h3>
            <p className="text-red-600">{error}</p>
            <button
              onClick={loadTeacherData}
              className="mt-4 btn-primary"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  const todayIndex = new Date().getDay();
  const todayKey = days[todayIndex === 0 ? 0 : todayIndex - 1];
  const classesToday = stats?.classes_per_day[todayKey] || 0;

  return (
    <div className="space-y-6">
      {/* Welcome Header with gradient */}
      <div className="card bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 text-white border-0">
        <div className="card-content p-6">
          <h2 className="text-3xl font-bold mb-2">
            Welcome back, {stats?.faculty_name || user?.email?.split('@')[0]}! 👋
          </h2>
          <p className="text-blue-50">Here's your teaching schedule at a glance</p>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-3">
        <div className="card hover:shadow-lg transition-shadow">
          <div className="card-header text-sm font-medium text-gray-600">Classes Today</div>
          <div className="card-content">
            <div className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              {classesToday}
            </div>
            <div className="text-sm text-muted mt-1">
              {todayKey} • {new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
            </div>
          </div>
        </div>

        <div className="card hover:shadow-lg transition-shadow">
          <div className="card-header text-sm font-medium text-gray-600">Total Classes/Week</div>
          <div className="card-content">
            <div className="text-4xl font-bold bg-gradient-to-r from-green-600 to-teal-600 bg-clip-text text-transparent">
              {stats?.total_classes_per_week || 0}
            </div>
            <div className="text-sm text-muted mt-1">
              {stats?.theory_classes || 0} Theory • {stats?.lab_classes || 0} Labs
            </div>
          </div>
        </div>

        <div className="card hover:shadow-lg transition-shadow">
          <div className="card-header text-sm font-medium text-gray-600">Teaching Load</div>
          <div className="card-content">
            <div className="text-2xl font-semibold">
              {stats?.unique_subjects || 0} Subjects
            </div>
            <div className="text-sm text-muted mt-1">
              Across {stats?.unique_batches || 0} batches
            </div>
            <div className="text-xs text-muted mt-1">
              Avg: {stats?.average_per_day || 0} classes/day
            </div>
          </div>
        </div>
      </div>

      {/* Daily Distribution Chart */}
      {stats && (
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold">Weekly Distribution</h3>
          </div>
          <div className="card-content">
            <div className="grid grid-cols-6 gap-2">
              {days.map(day => {
                const count = stats.classes_per_day[day] || 0;
                const isHeavy = count > stats.average_per_day;

                return (
                  <div key={day} className="text-center">
                    <p className="text-xs text-gray-600 mb-1">{day}</p>
                    <div className={`p-3 rounded-lg font-bold text-lg ${isHeavy ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
                      }`}>
                      {count}
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {isHeavy ? 'Heavy' : 'Light'}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* Timetable Section */}
      <div className="card">
        <div className="card-header flex items-center justify-between">
          <div>
            <h3 className="text-xl font-semibold">Your Weekly Schedule</h3>
            <p className="text-sm text-muted mt-1">All your assigned classes</p>
          </div>
          <div className="flex gap-2">
            <button className="btn-secondary text-sm">Download PDF</button>
            <button className="btn-primary text-sm">View Full Schedule</button>
          </div>
        </div>
        <div className="card-content">
          <div className="overflow-x-auto">
            <table className="w-full text-sm border border-border rounded-xl overflow-hidden">
              <thead>
                <tr className="bg-gradient-to-r from-blue-50 to-purple-50">
                  <th className="p-3 text-left font-semibold border-b border-border">Day / Period</th>
                  {periods.map((p) => (
                    <th key={p} className="p-3 text-center font-semibold border-b border-l border-border">
                      P{p}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {days.map((d, idx) => (
                  <tr key={d} className={idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                    <td className="p-3 border-b border-border font-semibold text-gray-700">{d}</td>
                    {periods.map((p) => {
                      const classes = weeklySchedule[d]?.[p] || [];

                      return (
                        <td
                          key={p}
                          className="p-2 border-b border-l border-border align-top"
                        >
                          {classes.length > 0 ? (
                            <div className="space-y-1">
                              {classes.map((cls, idx) => (
                                <div
                                  key={idx}
                                  className={`p-2 rounded ${cls.is_lab ? 'bg-purple-100 border border-purple-300' : 'bg-blue-100 border border-blue-300'
                                    }`}
                                >
                                  <div className="font-semibold text-blue-700 text-xs">
                                    {cls.subject}
                                  </div>
                                  <div className="text-xs text-gray-600">
                                    👥 {cls.batch}
                                  </div>
                                  <div className="text-xs text-gray-600">
                                    📍 {cls.room}
                                  </div>
                                  {cls.is_lab && (
                                    <span className="inline-block bg-purple-600 text-white text-xs px-2 py-0.5 rounded mt-1">
                                      LAB
                                    </span>
                                  )}
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div className="text-xs text-gray-400 text-center py-2">—</div>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {Object.keys(weeklySchedule).length === 0 && (
            <div className="text-center py-8">
              <p className="text-gray-500">No classes assigned yet</p>
              <p className="text-sm text-gray-400 mt-2">
                Classes will appear here once the HOD creates and approves timetables
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-semibold">Quick Actions</h3>
        </div>
        <div className="card-content">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <button className="p-4 border-2 border-blue-200 rounded-xl hover:bg-blue-50 hover:border-blue-400 transition-all group">
              <div className="text-3xl mb-2 group-hover:scale-110 transition-transform">📄</div>
              <div className="font-semibold text-sm">Download Schedule</div>
            </button>

            <button className="p-4 border-2 border-green-200 rounded-xl hover:bg-green-50 hover:border-green-400 transition-all group">
              <div className="text-3xl mb-2 group-hover:scale-110 transition-transform">📊</div>
              <div className="font-semibold text-sm">View Analytics</div>
            </button>

            <button className="p-4 border-2 border-purple-200 rounded-xl hover:bg-purple-50 hover:border-purple-400 transition-all group">
              <div className="text-3xl mb-2 group-hover:scale-110 transition-transform">🔔</div>
              <div className="font-semibold text-sm">Notifications</div>
            </button>

            <button
              onClick={loadTeacherData}
              className="p-4 border-2 border-orange-200 rounded-xl hover:bg-orange-50 hover:border-orange-400 transition-all group"
            >
              <div className="text-3xl mb-2 group-hover:scale-110 transition-transform">🔄</div>
              <div className="font-semibold text-sm">Refresh Data</div>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
