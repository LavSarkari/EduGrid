import ApprovedTimetablesList from "./ApprovedTimetablesList";

export const metadata = { title: "Approved Timetables • EduGrid" };

export default function ApprovedForMe() {
  return (
    <div className="space-y-6 h-full">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Approved Timetables</h2>
        <p className="text-gray-500 text-sm mt-1">View full weekly schedules for all your courses</p>
      </div>
      <ApprovedTimetablesList />
    </div>
  );
}


