"use client";
import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/hooks/useAuth";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Table, CalendarCheck, HelpCircle, LogOut, Settings, Menu, X } from "lucide-react";

const nav = [
  { href: "/teacher/dashboard", label: "My Timetables", icon: Table },
  { href: "/teacher/approved", label: "View Batch Timetables", icon: CalendarCheck },
  { href: "/teacher/settings", label: "Settings", icon: Settings },
  { href: "/teacher/help", label: "Help", icon: HelpCircle },
];

export default function TeacherLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { user, loading } = useAuth();
  const pathname = usePathname();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  useEffect(() => {
    if (!loading) {
      if (!user) {
        router.push('/login');
      } else if (user.role !== 'teacher') {
        router.push('/');
      }
    }
  }, [user, loading, router]);

  // Close mobile menu when route changes
  useEffect(() => {
    setIsMobileMenuOpen(false);
  }, [pathname]);

  if (loading || !user || user.role !== 'teacher') {
    return <div className="min-h-dvh flex items-center justify-center">Loading...</div>;
  }

  return (
    <div className="min-h-dvh grid md:grid-cols-[260px_1fr]">
      {/* Desktop Sidebar */}
      <aside className="hidden md:flex flex-col p-4 gap-4 bg-card border border-border rounded-2xl m-4 h-[calc(100vh-2rem)] sticky top-4">
        <Link href="/teacher/dashboard" className="flex items-center gap-3 px-3 text-xl font-semibold tracking-tight text-black whitespace-nowrap">
          <Image src="/LOGO.jpg" alt="EduGrid" width={28} height={28} className="rounded-full" />
          EduGrid Teacher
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

      {/* Mobile Header & Content */}
      <div className="flex flex-col min-h-dvh">
        <header className="md:hidden sticky top-0 z-30 bg-white border-b border-border px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button onClick={() => setIsMobileMenuOpen(true)} className="p-2 -ml-2 text-gray-600">
              <Menu size={24} />
            </button>
            <Link href="/teacher/dashboard" className="flex items-center gap-2 font-semibold text-lg">
              <Image src="/LOGO.jpg" alt="EduGrid" width={24} height={24} className="rounded-full" />
              EduGrid
            </Link>
          </div>
        </header>

        {/* Mobile Menu Overlay */}
        {isMobileMenuOpen && (
          <div className="fixed inset-0 z-50 md:hidden">
            <div className="absolute inset-0 bg-black/50" onClick={() => setIsMobileMenuOpen(false)} />
            <div className="absolute left-0 top-0 bottom-0 w-[280px] bg-white p-4 flex flex-col gap-4 animate-in slide-in-from-left duration-200">
              <div className="flex items-center justify-between px-2">
                <Link href="/teacher/dashboard" className="flex items-center gap-3 text-xl font-semibold tracking-tight text-black">
                  <Image src="/LOGO.jpg" alt="EduGrid" width={28} height={28} className="rounded-full" />
                  EduGrid
                </Link>
                <button onClick={() => setIsMobileMenuOpen(false)} className="p-2 text-gray-500">
                  <X size={20} />
                </button>
              </div>

              <nav className="flex-1 space-y-1 mt-4">
                {nav.map(({ href, label, icon: Icon }) => {
                  const active = pathname === href;
                  return (
                    <Link key={href} href={href} className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm transition-colors ${active ? "bg-primary text-primary-foreground" : "text-black hover:bg-gray-50"}`}>
                      <Icon size={18} />
                      <span>{label}</span>
                    </Link>
                  );
                })}
              </nav>

              <div className="pt-4 border-t border-border mt-auto">
                <div className="px-3 py-2 text-xs text-muted mb-2">{user.email}</div>
                <Link href="/login" className="btn-secondary w-full justify-start gap-3" onClick={() => localStorage.removeItem("auth_token")}>
                  <LogOut size={18} /> Logout
                </Link>
              </div>
            </div>
          </div>
        )}

        {/* Desktop Header (Hidden on Mobile) */}
        <header className="hidden md:block">
          <div className="container-responsive h-16 mt-4 mb-2 flex items-center justify-between gap-4 bg-card border border-border rounded-2xl px-4">
            <nav className="flex items-center gap-6 text-sm">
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


