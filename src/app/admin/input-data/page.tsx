export const metadata = { title: "Input Data • EduGrid" };

import FacultyTable from "./FacultyTable";

export default function AdminInputDataPage() {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Input Data</h2>
      <div className="card">
        <div className="card-header">Faculty</div>
        <div className="card-content">
          <FacultyTable />
        </div>
      </div>
    </div>
  );
}

