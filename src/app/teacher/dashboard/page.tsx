export const metadata = { title: "Teacher Dashboard • EduGrid" };
import { days, periods, demoTimetable } from "@/data/demo";

export default async function TeacherDashboard({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const sp = await searchParams;
  const user = typeof sp?.user === "string" && sp.user.length > 0 ? sp.user : "teacher@college.edu";
  // Demo mapping: treat the current user as this faculty for counting
  const currentFacultyName = "Dr. A. Sharma";
  // Determine today's key aligned with demo data (Mon-Fri). Fallback to Mon on weekends
  const jsDay = new Date().getDay(); // 0=Sun ... 6=Sat
  const todayIdx = jsDay === 0 ? 0 : jsDay - 1; // 0..6 -> 0..5
  const todayKey = days[Math.min(todayIdx, days.length - 1)];
  const classesTodayCount = Object.values(demoTimetable[todayKey] || {}).filter((cell) => cell && cell.faculty === currentFacultyName).length;

  return (
    <div className="space-y-6">
      {/* Welcome Header with gradient */}
      <div className="card bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 text-white border-0">
        <div className="card-content p-6">
          <h2 className="text-3xl font-bold mb-2">Welcome back, {user.split('@')[0]}! 👋</h2>
          <p className="text-blue-50">Here's your teaching schedule at a glance</p>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-3">
        <div className="card hover:shadow-lg transition-shadow">
          <div className="card-header text-sm font-medium text-gray-600">Classes Today</div>
          <div className="card-content">
            <div className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              {classesTodayCount}
            </div>
            <div className="text-sm text-muted mt-1">
              {todayKey} • Week 12
            </div>
          </div>
        </div>

        <div className="card hover:shadow-lg transition-shadow">
          <div className="card-header text-sm font-medium text-gray-600">Next Class</div>
          <div className="card-content">
            <div className="font-semibold text-lg">Operating Systems</div>
            <div className="text-sm text-muted">Room R203 • 10:30 - 11:20</div>
            <div className="mt-2 text-sm text-muted">Batch: CSE-2</div>
          </div>
        </div>

        <div className="card hover:shadow-lg transition-shadow">
          <div className="card-header text-sm font-medium text-gray-600">This Week</div>
          <div className="card-content">
            <div className="text-4xl font-bold bg-gradient-to-r from-green-600 to-teal-600 bg-clip-text text-transparent">
              18
            </div>
            <div className="text-sm text-muted mt-1">Total Classes</div>
          </div>
        </div>
      </div>

      {/* Timetable Section */}
      <div className="card">
        <div className="card-header flex items-center justify-between">
          <div>
            <h3 className="text-xl font-semibold">Your Weekly Schedule</h3>
            <p className="text-sm text-muted mt-1">All your classes for this week</p>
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
                      Period {p}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {days.map((d, idx) => (
                  <tr key={d} className={idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                    <td className="p-3 border-b border-border font-semibold text-gray-700">{d}</td>
                    {periods.map((p) => (
                      <td key={`${d}-${p}`} className="p-3 border-b border-l border-border align-top">
                        {demoTimetable[d]?.[p] && demoTimetable[d][p]!.faculty === currentFacultyName ? (
                          <div className="space-y-1">
                            <div className="font-semibold text-blue-700 text-xs">
                              {demoTimetable[d][p]!.subject}
                            </div>
                            <div className="text-xs text-gray-600">
                              📍 {demoTimetable[d][p]!.room}
                            </div>
                            <div className="text-xs text-gray-500">
                              {demoTimetable[d][p]!.batch}
                            </div>
                          </div>
                        ) : (
                          <div className="text-xs text-gray-400 text-center">—</div>
                        )}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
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

            <button className="p-4 border-2 border-orange-200 rounded-xl hover:bg-orange-50 hover:border-orange-400 transition-all group">
              <div className="text-3xl mb-2 group-hover:scale-110 transition-transform">⚙️</div>
              <div className="font-semibold text-sm">Settings</div>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}


