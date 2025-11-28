"use client";

import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/hooks/useAuth";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { Home, Calendar, FileText, Settings, LogOut, GraduationCap, AlertTriangle, HelpCircle, UserCheck } from "lucide-react";

const nav = [
  { href: "/hod/dashboard", label: "Dashboard", icon: Home },
  { href: "/hod/edit-data", label: "Edit Data", icon: FileText },
  { href: "/hod/faculty-availability", label: "Faculty Availability", icon: UserCheck },
  { href: "/hod/create-timetable", label: "Create Timetable", icon: Calendar },
  { href: "/hod/generated-timetable", label: "Generated Timetables", icon: GraduationCap },
  { href: "/hod/multi-view-timetable", label: "Master Schedule", icon: Calendar },
  { href: "/hod/conflict-resolution", label: "Conflict Resolution", icon: AlertTriangle },
  { href: "/hod/settings", label: "Settings", icon: Settings },
  { href: "/hod/help", label: "Help", icon: HelpCircle },
];

export default function HoDLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const { user, loading } = useAuth();
  const pathname = usePathname();

  useEffect(() => {
    if (!loading) {
      if (!user) {
        router.push('/login');
      } else if (user.role !== 'hod') {
        router.push('/');
      } else if (!user.onboarding_completed && pathname !== '/hod/onboarding') {
        router.push('/hod/onboarding');
      }
    }
  }, [user, loading, router, pathname]);

  if (loading || !user || user.role !== 'hod') {
    return <div className="min-h-dvh flex items-center justify-center">Loading...</div>;
  }

  // Don't show sidebar/nav for onboarding page
  if (pathname === '/hod/onboarding') {
    return <>{children}</>;
  }

  return (
    <div className="min-h-dvh grid md:grid-cols-[260px_1fr]">
      <aside className="hidden md:flex flex-col p-4 gap-4 bg-card border border-border rounded-2xl m-4">
        <Link href="/hod/dashboard" className="flex items-center gap-3 px-3 text-xl font-semibold tracking-tight text-black whitespace-nowrap">
          <Image src="/LOGO.jpg" alt="EduGrid" width={28} height={28} className="rounded-full" />
          EduGrid HoD
        </Link>
        <nav className="flex-1 space-y-1">
          {nav.map(({ href, label, icon: Icon }) => {
            const active = pathname === href;
            return (
              <Link key={href} href={href} className={`flex items-center gap-3 rounded-xl px-3 py-2 text-sm transition-colors ${active ? "bg-primary text-primary-foreground" : "text-black hover:bg-gray-50"}`}>
                <Icon size={18} />
                <span>{label}</span>
              </Link>
            );
          })}
        </nav>
        <div className="pt-4 border-t border-border">
          <div className="px-3 py-2 text-xs text-muted mb-2">{user.email}</div>
          <Link href="/login" className="btn-secondary w-full justify-start gap-3" onClick={() => localStorage.removeItem("auth_token")}>
            <LogOut size={18} /> Logout
          </Link>
        </div>
      </aside>
      <div className="flex flex-col min-h-dvh">
        <header className="">
          <div className="container-responsive h-16 mt-4 mb-2 flex items-center justify-between gap-4 bg-card border border-border rounded-2xl px-4">
            <nav className="hidden md:flex items-center gap-6 text-sm">
              {nav.map(({ href, label }) => (
                <Link
                  key={href}
                  href={href}
                  className={`text-black hover:opacity-80 ${pathname === href ? "font-semibold" : ""}`}
                >
                  {label}
                </Link>
              ))}
            </nav>
            <div className="flex items-center gap-3">
              <Link href="/hod/dashboard" className="md:hidden block">
                <Image src="/LOGO.jpg" alt="EduGrid" width={28} height={28} className="rounded-full" />
              </Link>
              <Link href="/login" className="btn-secondary" onClick={() => localStorage.removeItem("auth_token")}>
                Logout
              </Link>
            </div>
          </div>
        </header>
        <main className="container-responsive py-6 space-y-6 flex-1">{children}</main>
      </div>
    </div>
  );
}
