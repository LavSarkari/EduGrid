"use client";

export default function HoDHelpPage() {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Help</h2>
      
      <div className="card">
        <div className="card-header">Getting Started</div>
        <div className="card-content space-y-4 text-sm">
          <div>
            <h3 className="font-semibold mb-2">1. Complete Onboarding</h3>
            <p className="text-muted">
              If you haven't completed onboarding, you'll be redirected to set up your department:
              sections, classrooms, faculty, and curriculum.
            </p>
          </div>
          
          <div>
            <h3 className="font-semibold mb-2">2. Input Data</h3>
            <p className="text-muted">
              Manage your department's faculty, batches, and rooms. You can edit faculty information,
              view batch details, and manage classroom resources.
            </p>
          </div>
          
          <div>
            <h3 className="font-semibold mb-2">3. Create Timetables</h3>
            <p className="text-muted">
              Generate timetables for your batches. Select a batch, provide a title, and the system
              will automatically create a conflict-free timetable.
            </p>
          </div>
          
          <div>
            <h3 className="font-semibold mb-2">4. Review & Approve</h3>
            <p className="text-muted">
              Review generated timetables and approve them. You can also view and manage timetables
              that are awaiting your approval.
            </p>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">Support</div>
        <div className="card-content text-sm text-muted">
          <p>For assistance, contact your University Admin or refer to the user guide.</p>
          <p className="mt-2">Email: support@edugrid.edu</p>
        </div>
      </div>
    </div>
  );
}

