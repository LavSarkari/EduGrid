"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMemo, useState } from "react";
import { authAPI } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [error, setError] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const roleOptions = useMemo(
    () => [
      {
        value: "university_admin",
        label: "University Admin",
        description: "Manage courses, departments & HoDs",
      },
      {
        value: "hod",
        label: "HoD",
        description: "Department setup & timetable control",
      },
      {
        value: "teacher",
        label: "Teacher",
        description: "View assigned classes & schedules",
      },
    ],
    []
  );
  const [selectedRole, setSelectedRole] = useState<string>("university_admin");

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const form = new FormData(e.currentTarget);
      const login_id = String(form.get("login_id") || "");
      const password = String(form.get("password") || "");

      // Call backend API
      const response = await authAPI.login(login_id, password);

      // Validate selected role matches user's actual role
      const userRole = response.user.role;
      const selectedRoleValue = selectedRole;

      if (userRole !== selectedRoleValue) {
        setError(`You selected "${roleOptions.find(r => r.value === selectedRoleValue)?.label}" but your account is "${roleOptions.find(r => r.value === userRole)?.label || userRole}". Please select the correct role.`);
        setLoading(false);
        return;
      }

      // Redirect based on role
      if (userRole === "university_admin") {
        router.push("/university-admin/dashboard");
      } else if (userRole === "hod") {
        // Check if onboarding is completed
        if (!response.user.onboarding_completed) {
          router.push("/hod/onboarding");
        } else {
          router.push("/hod/dashboard");
        }
      } else if (userRole === "teacher") {
        router.push(`/teacher/dashboard?user=${encodeURIComponent(login_id)}`);
      } else {
        // Fallback to admin (legacy)
        router.push(`/admin/dashboard?user=${encodeURIComponent(login_id)}`);
      }
    } catch (err: any) {
      setError(err.message || "Login failed. Please check your credentials.");
      setLoading(false);
    }
  }
  return (
    <div className="min-h-dvh flex items-center justify-center" style={{ backgroundImage: "radial-gradient(circle at 20% 10%, #e6fffb 0, rgba(255,255,255,0) 40%), radial-gradient(circle at 80% 20%, #ecfeff 0, rgba(255,255,255,0) 35%)" }}>
      <div className="w-full max-w-md">
        <div className="text-center mb-6">
          <h1 className="text-3xl font-bold">EduGrid</h1>
          <p className="text-sm text-muted mt-1">Smart Classroom & Timetable Scheduler</p>
        </div>
        <div className="card">
          <div className="card-content space-y-4">
            <form className="space-y-4" onSubmit={onSubmit}>
              <div className="input-group text-left">
                <select
                  id="role"
                  name="role"
                  value={selectedRole}
                  onChange={(e) => setSelectedRole(e.target.value)}
                  className="input"
                  required
                >
                  {roleOptions.map((role) => (
                    <option key={role.value} value={role.value}>
                      {role.label}
                    </option>
                  ))}
                </select>
                <label htmlFor="role" className="user-label">Select your role</label>
              </div>

              <div className="input-group text-left">
                <input id="login_id" name="login_id" type="text" required className="input" />
                <label htmlFor="login_id" className="user-label">Username / Email</label>
              </div>
              <div className="input-group text-left">
                <input id="password" name="password" type="password" required className="input" />
                <label htmlFor="password" className="user-label">Password</label>
              </div>
              {error && (
                <div className="text-sm text-red-600 bg-red-50 p-3 rounded-lg">
                  {error}
                </div>
              )}
              <button
                className="btn-primary w-full"
                type="submit"
                disabled={loading}
              >
                {loading ? "Logging in..." : "Login"}
              </button>
            </form>
            <div className="text-center">
              <Link href="#" className="text-sm text-muted hover:underline">Forgot password?</Link>
            </div>
          </div>
        </div>
        <p className="text-center text-xs text-muted mt-6">Developed for SIH 2025</p>
      </div>
    </div>
  );
}


