"use client";

import Link from "next/link";
import Image from "next/image";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Home, BookOpen, User, LogOut } from "lucide-react";
import { authAPI } from "@/lib/api";

const nav = [
    { href: "/student/dashboard", label: "Dashboard", icon: Home },
    { href: "/student/electives", label: "Elective Selection", icon: BookOpen },
    { href: "/student/profile", label: "My Profile", icon: User },
];

export default function StudentLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    const router = useRouter();
    const pathname = usePathname();
    const [user, setUser] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const checkAuth = async () => {
            try {
                const userData = await authAPI.getCurrentUser();
                if (userData.role !== "student") {
                    router.push("/login");
                    return;
                }
                setUser(userData);
            } catch (err) {
                console.error(err);
                router.push("/login");
            } finally {
                setLoading(false);
            }
        };
        checkAuth();
    }, [router]);

    if (loading) {
        return <div className="min-h-dvh flex items-center justify-center">Loading...</div>;
    }

    return (
        <div className="min-h-dvh grid md:grid-cols-[260px_1fr]">
            {/* Sidebar - Desktop */}
            <aside className="hidden md:flex flex-col p-4 gap-4 bg-card border border-border rounded-2xl m-4">
                <Link href="/student/dashboard" className="flex items-center gap-3 px-3 text-xl font-semibold tracking-tight text-black whitespace-nowrap">
                    <Image src="/LOGO.jpg" alt="EduGrid" width={28} height={28} className="rounded-full" />
                    EduGrid Student
                </Link>
                <nav className="flex-1 space-y-1">
                    {nav.map(({ href, label, icon: Icon }) => {
                        const active = pathname === href || pathname?.startsWith(`${href}/`);
                        return (
                            <Link key={href} href={href} className={`flex items-center gap-3 rounded-xl px-3 py-2 text-sm transition-colors ${active ? "bg-primary text-primary-foreground" : "text-black hover:bg-gray-50"}`}>
                                <Icon size={18} />
                                <span>{label}</span>
                            </Link>
                        );
                    })}
                </nav>
                <div className="pt-4 border-t border-border">
                    <div className="px-3 py-2 text-xs text-muted mb-2 truncate">{user?.email}</div>
                    <button
                        onClick={() => {
                            authAPI.logout();
                            router.push("/login");
                        }}
                        className="btn-secondary w-full justify-start gap-3 flex items-center"
                    >
                        <LogOut size={18} /> Logout
                    </button>
                </div>
            </aside>

            {/* Main Content Area */}
            <div className="flex flex-col min-h-dvh">
                {/* Header */}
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
                        {/* Mobile Logo */}
                        <Link href="/student/dashboard" className="md:hidden block">
                            <Image src="/LOGO.jpg" alt="EduGrid" width={28} height={28} className="rounded-full" />
                        </Link>

                        <div className="flex items-center gap-3">
                            <span className="text-sm font-medium hidden sm:block">
                                {user?.first_name} {user?.last_name} ({user?.username})
                            </span>
                            <button
                                onClick={() => {
                                    authAPI.logout();
                                    router.push("/login");
                                }}
                                className="btn-secondary text-xs px-3 py-2"
                            >
                                Logout
                            </button>
                        </div>
                    </div>
                </header>

                {/* Page Content */}
                <main className="container-responsive py-6 space-y-6 flex-1">
                    {children}
                </main>
            </div>
        </div>
    );
}
