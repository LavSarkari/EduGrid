"use client";

import { useState, useEffect } from "react";
import { authAPI, getToken, getUserData } from "@/lib/api";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: "university_admin" | "hod" | "teacher" | "admin";
  university_id?: number | null;
  onboarding_completed?: boolean;
  is_active: boolean;
}

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getToken();
    if (token) {
      // First check if we have cached user data
      const cachedUser = getUserData();
      if (cachedUser) {
        setUser(cachedUser);
        setLoading(false);
        // Optionally refresh user data in background
        authAPI
          .getCurrentUser()
          .then((data) => {
            setUser(data);
          })
          .catch(() => {
            // Token invalid, clear it
            authAPI.logout();
            setUser(null);
          });
      } else {
        // No cached data, fetch from API
        authAPI
          .getCurrentUser()
          .then((data) => {
            setUser(data);
          })
          .catch(() => {
            // Token invalid, clear it
            authAPI.logout();
          })
          .finally(() => {
            setLoading(false);
          });
      }
    } else {
      setLoading(false);
    }
  }, []);

  const logout = () => {
    authAPI.logout();
    setUser(null);
  };

  return { user, loading, logout };
}

