"use client";

import { useState, useEffect } from "react";
import { universitiesAPI } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";

export default function UniversitySettingsPage() {
  const { user } = useAuth();
  const [university, setUniversity] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [formData, setFormData] = useState({
    name: "",
    code: "",
    address: "",
    contact_email: "",
    contact_phone: "",
  });

  useEffect(() => {
    if (user?.role === 'university_admin' && user.university_id) {
      loadData();
    }
  }, [user]);

  const loadData = async () => {
    try {
      const data = await universitiesAPI.getById(user?.university_id!);
      setUniversity(data);
      setFormData({
        name: data.name || "",
        code: data.code || "",
        address: data.address || "",
        contact_email: data.contact_email || "",
        contact_phone: data.contact_phone || "",
      });
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await universitiesAPI.update(user?.university_id!, {
        ...formData,
      });
      alert("University settings updated successfully");
      loadData();
    } catch (err: any) {
      alert(err.message || "Failed to update settings");
    }
  };

  if (loading) return <div className="p-6">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-header">
          <h1 className="text-2xl font-semibold">University Settings</h1>
          <p className="text-sm text-muted">Manage your university information</p>
        </div>
        <div className="card-content">
          <form onSubmit={handleSave} className="space-y-4">
            <div>
              <label className="text-sm font-medium">University Name *</label>
              <input
                type="text"
                className="input w-full mt-1"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
              />
            </div>
            <div>
              <label className="text-sm font-medium">University Code *</label>
              <input
                type="text"
                className="input w-full mt-1"
                value={formData.code}
                onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                required
              />
            </div>
            <div>
              <label className="text-sm font-medium">Address</label>
              <textarea
                className="input w-full mt-1"
                rows={3}
                value={formData.address}
                onChange={(e) => setFormData({ ...formData, address: e.target.value })}
              />
            </div>
            <div>
              <label className="text-sm font-medium">Contact Email</label>
              <input
                type="email"
                className="input w-full mt-1"
                value={formData.contact_email}
                onChange={(e) => setFormData({ ...formData, contact_email: e.target.value })}
              />
            </div>
            <div>
              <label className="text-sm font-medium">Contact Phone</label>
              <input
                type="tel"
                className="input w-full mt-1"
                value={formData.contact_phone}
                onChange={(e) => setFormData({ ...formData, contact_phone: e.target.value })}
              />
            </div>
            <div className="flex gap-3 pt-4">
              <button type="submit" className="btn-primary">
                Save Changes
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

