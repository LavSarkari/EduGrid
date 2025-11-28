/**
 * API Client for EduGrid Backend
 * Handles all API requests with authentication
 */

import { config } from './config';

const API_BASE = config.apiBase;

// Token management
export const getToken = (): string | null => {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('auth_token') || localStorage.getItem('token');
};

export const setToken = (token: string): void => {
  if (typeof window !== 'undefined') {
    localStorage.setItem('auth_token', token);
  }
};

export const removeToken = (): void => {
  if (typeof window !== 'undefined') {
    localStorage.removeItem('auth_token');
  }
};

// User data management
export const getUserData = (): any | null => {
  if (typeof window === 'undefined') return null;
  const userData = localStorage.getItem('user_data');
  return userData ? JSON.parse(userData) : null;
};

export const setUserData = (user: any): void => {
  if (typeof window !== 'undefined') {
    localStorage.setItem('user_data', JSON.stringify(user));
  }
};

export const removeUserData = (): void => {
  if (typeof window !== 'undefined') {
    localStorage.removeItem('user_data');
  }
};

// API request helper
type ApiRequestOptions = RequestInit & {
  skipAuth?: boolean;
};

async function apiRequest<T>(
  endpoint: string,
  options: ApiRequestOptions = {}
): Promise<T> {
  const { skipAuth = false, ...rest } = options;
  const token = getToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((rest.headers as Record<string, string>) || {}),
  };

  if (!skipAuth && token) {
    headers['Authorization'] = `Bearer ${token}`;
    console.log('API Request with token:', endpoint);
  } else if (!skipAuth) {
    console.warn('API Request WITHOUT token:', endpoint);
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...rest,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    // Build a helpful error message: prefer `detail`, else stringify the error object
    const errMsg = error && typeof error === 'object'
      ? (error.detail || JSON.stringify(error))
      : String(error) || `HTTP error! status: ${response.status}`;

    // Check for "User not found" error which happens after DB reset
    if (errMsg.includes("User not found") || errMsg.includes("Invalid token") || errMsg.includes("Given token not valid")) {
      console.warn("User session invalid, logging out...");
      removeToken();
      if (typeof window !== 'undefined') {
        window.location.href = '/login';
      }
    }

    throw new Error(errMsg);
  }

  const data = await response.json();
  // Handle paginated responses automatically
  if (data && typeof data === 'object' && 'results' in data && Array.isArray(data.results)) {
    return data.results as T;
  }
  return data as T;
}

// Auth API
export const authAPI = {
  login: async (email: string, password: string) => {
    const data = await apiRequest<{ access_token: string; token_type: string; user: any }>(
      '/auth/login/',
      {
        skipAuth: true,
        method: 'POST',
        body: JSON.stringify({ email, password }),
      }
    );
    setToken(data.access_token);
    setUserData(data.user); // Store user data for immediate use
    return data;
  },

  register: async (email: string, password: string, full_name: string, role: 'admin' | 'teacher' = 'teacher') => {
    const data = await apiRequest<{ id: number; email: string; full_name: string; role: string }>(
      '/auth/register/',
      {
        skipAuth: true,
        method: 'POST',
        body: JSON.stringify({ email, password, full_name, role }),
      }
    );
    return data;
  },

  getCurrentUser: async () => {
    return apiRequest<any>('/users/me/');
  },
  updateProfile: async (data: any) => {
    return apiRequest<any>('/users/update-profile/', {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  },
  changePassword: async (data: any) => {
    return apiRequest<any>('/users/change-password/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  logout: () => {
    removeToken();
    removeUserData();
  },
};

// Onboarding API
export const onboardingAPI = {
  getStatus: async () => {
    return apiRequest<{ onboarding_completed: boolean; role: string }>('/onboarding/status/');
  },

  submitOnboarding: async (data: {
    num_batches?: number;
    num_classrooms?: number;
    batches?: Array<{
      code: string;
      program: string;
      year: number;
      section: string;
      student_count: number;
    }>;
    classrooms?: Array<{
      code: string;
      capacity: number;
      room_type?: string;
      is_shared?: boolean;
    }>;
    faculty?: Array<{
      faculty_id: string;
      name: string;
      email?: string;
      rank?: string;
      primary_subject?: string;
      subjects_taught?: string[];
    }>;
    curriculum?: Array<{
      year: number;
      semester?: number;
      // subjects now accept objects with name and credits
      subjects: Array<{
        name: string;
        credits: number;
      }> | string[];
      is_core?: boolean;
    }>;
  }) => {
    return apiRequest<{ detail: string; onboarding_completed: boolean }>('/onboarding/submit/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  getDepartmentInfo: async () => {
    return apiRequest<any>('/onboarding/department/');
  },
};

// Universities API
export const universitiesAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/universities/');
  },

  getById: async (id: number) => {
    return apiRequest<any>(`/universities/${id}/`);
  },

  create: async (university: { name: string; code: string; address?: string; contact_email?: string; contact_phone?: string }) => {
    return apiRequest<any>('/universities/', {
      method: 'POST',
      body: JSON.stringify(university),
    });
  },

  update: async (id: number, university: { name?: string; code?: string; address?: string; contact_email?: string; contact_phone?: string }) => {
    return apiRequest<any>(`/universities/${id}/`, {
      method: 'PUT',
      body: JSON.stringify(university),
    });
  },

  assignAdmin: async (id: number, admin_email: string) => {
    return apiRequest<any>(`/universities/${id}/assign_admin/`, {
      method: 'POST',
      body: JSON.stringify({ admin_email }),
    });
  },
};

// Courses API
export const coursesAPI = {
  getAll: async (university_id?: number) => {
    const params = university_id ? `?university_id=${university_id}` : '';
    return apiRequest<any[]>(`/courses/${params}`);
  },

  getById: async (id: number) => {
    return apiRequest<any>(`/courses/${id}/`);
  },

  search: async (query: string, university_id?: number) => {
    if (!query.trim()) return [];
    const params = new URLSearchParams();
    params.append('q', query);
    if (university_id) params.append('university_id', university_id.toString());
    return apiRequest<any[]>(`/courses/search/?${params.toString()}`);
  },

  create: async (course: { university_id: number; name: string; code: string; duration_years?: number; description?: string }) => {
    // Transform university_id to university for backend
    const { university_id, ...rest } = course;
    return apiRequest<any>('/courses/', {
      method: 'POST',
      body: JSON.stringify({ university: university_id, ...rest }),
    });
  },
};

// Departments API
export const departmentsAPI = {
  getAll: async (university_id?: number) => {
    const params = university_id ? `?university_id=${university_id}` : '';
    return apiRequest<any[]>(`/departments/${params}`);
  },

  create: async (department: { university_id: number; course_id?: number; name: string; code: string }) => {
    return apiRequest<any>('/departments/', {
      method: 'POST',
      body: JSON.stringify(department),
    });
  },

  assignHod: async (id: number, hod_email: string) => {
    return apiRequest<any>(`/departments/${id}/assign_hod/`, {
      method: 'POST',
      body: JSON.stringify({ hod_email }),
    });
  },
};

// HoD Management API (for university admin)
export const hodManagementAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/hods/');
  },

  create: async (hod: {
    email: string;
    username: string;
    password: string;
    password2: string;
    first_name: string;
    last_name: string;
    course_id?: number;
  }) => {
    return apiRequest<any>('/hods/create/', {
      method: 'POST',
      body: JSON.stringify(hod),
    });
  },

  update: async (hodId: number, data: {
    email?: string;
    first_name?: string;
    last_name?: string;
    course_id?: number;
    is_active?: boolean;
  }) => {
    return apiRequest<any>(`/hods/${hodId}/`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  },

  delete: async (hodId: number) => {
    return apiRequest<void>(`/hods/${hodId}/delete/`, {
      method: 'DELETE',
    });
  },

  assignToDepartment: async (hodId: number, departmentId: number) => {
    return apiRequest<any>('/hods/assign/', {
      method: 'POST',
      body: JSON.stringify({ hod_id: hodId, department_id: departmentId }),
    });
  },
};

// Curriculum API
export const curriculumAPI = {
  getAll: async (course_id?: number, year?: number) => {
    const params = new URLSearchParams();
    if (course_id) params.append('course_id', course_id.toString());
    if (year) params.append('year', year.toString());
    const query = params.toString() ? `?${params.toString()}` : '';
    return apiRequest<any[]>(`/curriculum/${query}`);
  },

  create: async (curriculum: { course_id: number; year: number; semester?: number; subject_id: number; is_core?: boolean; credits?: number }) => {
    return apiRequest<any>('/curriculum/', {
      method: 'POST',
      body: JSON.stringify(curriculum),
    });
  },
};

// Faculty API
export const facultyAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/faculty/');
  },

  getById: async (id: number) => {
    return apiRequest<any>(`/faculty/${id}/`);
  },

  create: async (faculty: { faculty_id: string; name: string; subject: string; email?: string }) => {
    return apiRequest<any>('/faculty/', {
      method: 'POST',
      body: JSON.stringify(faculty),
    });
  },

  update: async (id: number, faculty: { name?: string; subject?: string; email?: string }) => {
    return apiRequest<any>(`/faculty/${id}/`, {
      method: 'PATCH',
      body: JSON.stringify(faculty),
    });
  },

  delete: async (id: number) => {
    return apiRequest<void>(`/faculty/${id}/`, {
      method: 'DELETE',
    });
  },

  // Faculty Availability
  getAvailability: async (facultyId?: number) => {
    const params = facultyId ? `?faculty_id=${facultyId}` : '';
    return apiRequest<any[]>(`/faculty-availability/${params}`);
  },

  createAvailability: async (availability: { faculty: number; day: string; period: number; status: string; reason?: string }) => {
    return apiRequest<any>('/faculty-availability/', {
      method: 'POST',
      body: JSON.stringify(availability),
    });
  },

  bulkCreateAvailability: async (availabilities: any[]) => {
    return apiRequest<any[]>('/faculty-availability/bulk_create/', {
      method: 'POST',
      body: JSON.stringify(availabilities),
    });
  },

  deleteAvailability: async (id: number) => {
    return apiRequest<void>(`/faculty-availability/${id}/`, {
      method: 'DELETE',
    });
  },

  // Workload Constraints
  getWorkloadConstraints: async (facultyId?: number) => {
    const params = facultyId ? `?faculty_id=${facultyId}` : '';
    return apiRequest<any[]>(`/faculty-workload-constraints/${params}`);
  },

  createWorkloadConstraints: async (constraints: any) => {
    return apiRequest<any>('/faculty-workload-constraints/', {
      method: 'POST',
      body: JSON.stringify(constraints),
    });
  },

  updateWorkloadConstraints: async (id: number, constraints: any) => {
    return apiRequest<any>(`/faculty-workload-constraints/${id}/`, {
      method: 'PATCH',
      body: JSON.stringify(constraints),
    });
  },

  createDefaultConstraints: async (facultyId: number) => {
    return apiRequest<any>('/faculty-workload-constraints/create-defaults/', {
      method: 'POST',
      body: JSON.stringify({ faculty_id: facultyId }),
    });
  },
};

// Rank Workload API
export const rankWorkloadAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/rank-workload/');
  },

  create: async (data: any) => {
    return apiRequest<any>('/rank-workload/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  update: async (id: number, data: any) => {
    return apiRequest<any>(`/rank-workload/${id}/`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  },

  delete: async (id: number) => {
    return apiRequest<void>(`/rank-workload/${id}/`, {
      method: 'DELETE',
    });
  },
};

// Rooms API
export const roomsAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/rooms/');
  },

  create: async (room: { code: string; capacity: number; room_type?: string }) => {
    return apiRequest<any>('/rooms/', {
      method: 'POST',
      body: JSON.stringify(room),
    });
  },

  update: async (id: number, room: { code?: string; capacity?: number; room_type?: string }) => {
    return apiRequest<any>(`/rooms/${id}/`, {
      method: 'PATCH',
      body: JSON.stringify(room),
    });
  },

  delete: async (id: number) => {
    return apiRequest<void>(`/rooms/${id}/`, {
      method: 'DELETE',
    });
  },
};

// Batches API
export const batchesAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/batches/');
  },

  create: async (batch: { code: string; program: string; year: number; section: string }) => {
    return apiRequest<any>('/batches/', {
      method: 'POST',
      body: JSON.stringify(batch),
    });
  },

  update: async (id: number, batch: { code?: string; program?: string; year?: number; section?: string }) => {
    return apiRequest<any>(`/batches/${id}/`, {
      method: 'PATCH',
      body: JSON.stringify(batch),
    });
  },

  delete: async (id: number) => {
    return apiRequest<void>(`/batches/${id}/`, {
      method: 'DELETE',
    });
  },
};

// Subjects API
export const subjectsAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/subjects/');
  },

  search: async (query: string) => {
    if (!query.trim()) return [];
    return apiRequest<any[]>(`/subjects/search/?q=${encodeURIComponent(query)}`);
  },

  create: async (subject: { name: string; code?: string }) => {
    return apiRequest<any>('/subjects/', {
      method: 'POST',
      body: JSON.stringify(subject),
    });
  },

  update: async (id: number, subject: { name?: string; code?: string }) => {
    return apiRequest<any>(`/subjects/${id}/`, {
      method: 'PATCH',
      body: JSON.stringify(subject),
    });
  },

  delete: async (id: number) => {
    return apiRequest<void>(`/subjects/${id}/`, {
      method: 'DELETE',
    });
  },
};

// Timetables API
export const timetablesAPI = {
  getAll: async (params?: { batch_id?: number; status?: string }) => {
    const queryParams = new URLSearchParams();
    if (params?.batch_id) queryParams.append('batch_id', params.batch_id.toString());
    if (params?.status) queryParams.append('status', params.status);
    const query = queryParams.toString() ? `?${queryParams.toString()}` : '';
    return apiRequest<any[]>(`/timetables/${query}`);
  },

  getById: async (id: number) => {
    return apiRequest<any>(`/timetables/${id}/`);
  },

  generate: async (data: {
    batch_id: number;
    title: string;
    week?: string;
    faculty_availability?: any;
    fixed_classes?: any[];
    leaves?: any[];
  }) => {
    return apiRequest<any>('/timetables/generate/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  generatePriorityQueue: async (data: {
    batch_ids: number[];
    semester: number;
    working_days: string[];
    lectures_per_day: number;
    special_classes?: Array<{
      teacher_name: string;
      subject_name: string;
      day: string;
      period: number;
    }>;
  }) => {
    return apiRequest<{
      success: boolean;
      message: string;
      candidates?: Array<{
        option: number;
        score: number;
        timetables: any[];
        suggestions: string[];
      }>;
      timetables?: any[];
      score?: number;
    }>('/timetables/priority-queue/generate/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  getTeacherWorkloadStats: async () => {
    return apiRequest<any>('/timetables/teacher/workload-stats/');
  },

  getTeacherWeeklySchedule: async () => {
    return apiRequest<any>('/timetables/teacher/weekly-schedule/');
  },

  create: async (data: {
    title: string;
    batch_id: number;
    week?: string;
    cells: Array<{ day: string; period: number; subject_id?: number; room_id?: number; faculty_id?: number }>;
  }) => {
    return apiRequest<any>('/timetables/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  // NEW: Multi-alternative generation
  generateAlternatives: async (data: {
    batch_id: number;
    semester: number;
    num_alternatives?: number;
    special_classes?: Array<{
      subject_id: number;
      faculty_id: number;
      room_id: number;
      day: string;
      period: number;
    }>;
    config?: {
      working_days?: string[];
      lectures_per_day?: number; // NEW: Added for Priority Queue config
      start_time?: string;
      end_time?: string;
      slot_duration?: number;
      break_duration?: number;
      break_periods?: number[];
      max_iterations?: number;
    };
  }) => {
    return apiRequest<{
      success: boolean;
      message: string;
      alternatives: Array<{
        timetable_id: number;
        alternative_number: number;
        title: string;
        status: string;
        quality_score: number;
        conflict_count: number;
        workload_balance: number;
        constraint_satisfaction_rate: number;
        room_utilization_percentage: number;
        avg_gaps_per_day: number;
        faculty_hours: Record<number, number>;
        room_hours: Record<number, number>;
      }>;
      comparison_data: {
        metrics_comparison: {
          quality_scores: Array<{ alternative: string; value: number }>;
          conflict_counts: Array<{ alternative: string; value: number }>;
          workload_balance: Array<{ alternative: string; value: number }>;
          constraint_satisfaction: Array<{ alternative: string; value: number }>;
          room_utilization: Array<{ alternative: string; value: number }>;
        };
        recommendations: Array<{
          type: string;
          alternative: number;
          reason: string;
          timetable_id: number;
        }>;
      };
    }>('/timetables/generate-alternatives/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  // NEW: Get analytics for a timetable
  getAnalytics: async (id: number) => {
    return apiRequest<{
      timetable_id: number;
      analytics: {
        total_classes: number;
        conflict_count: number;
        quality_score: number;
        faculty_workload_balance: number;
        avg_faculty_hours: number;
        min_faculty_hours: number;
        max_faculty_hours: number;
        faculty_utilization: Record<number, number>;
        room_utilization: Record<number, number>;
        room_utilization_percentage: number;
        constraint_satisfaction_rate: number;
        avg_gaps_per_day: number;
        max_consecutive_classes: number;
        days_utilized: number;
      };
    }>(`/timetables/${id}/analytics/`);
  },

  getTimetableCells: async (id: number) => {
    return apiRequest<any>(`/timetables/${id}/cells/`);
  },

  // NEW: Approve alternative and delete others
  approveAlternative: async (id: number, alternatives_to_delete: number[]) => {
    return apiRequest<{
      success: boolean;
      message: string;
      timetable: any;
    }>(`/timetables/${id}/approve/`, {
      method: 'POST',
      body: JSON.stringify({ alternatives_to_delete }),
    });
  },

  approve: async (id: number) => {
    return apiRequest<any>(`/timetables/${id}/approve/`, {
      method: 'PATCH',
    });
  },

  delete: async (id: number) => {
    return apiRequest<void>(`/timetables/${id}/`, {
      method: 'DELETE',
    });
  },

  flushAll: async () => {
    return apiRequest<{ message: string; deleted_count: number }>('/timetables/flush-all/', {
      method: 'DELETE',
    });
  },

  exportSingle: async (id: number, format: 'pdf' | 'xlsx' = 'pdf') => {
    const endpoint = `/timetables/export/${id}/?format=${format}`;
    // We don't know the filename yet, backend sends it in Content-Disposition
    // But for now we can guess or let the browser handle it if we could use window.open
    // Since we need auth headers, we use the download helper
    return downloadFile(endpoint);
  },

  exportBulk: async (filters?: { batch_id?: number; semester?: number }) => {
    const params = new URLSearchParams();
    if (filters?.batch_id) params.append('batch_id', filters.batch_id.toString());
    if (filters?.semester) params.append('semester', filters.semester.toString());
    const query = params.toString() ? `?${params.toString()}` : '';
    return downloadFile(`/timetables/export/bulk/${query}`);
  },

  exportMySchedule: async () => {
    return downloadFile('/timetables/export/me/');
  },
};

// Helper for downloading files with Auth headers
export const downloadFile = async (endpoint: string) => {
  const token = getToken();
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Download failed: ${errorText}`);
  }

  // Try to get filename from Content-Disposition header
  const disposition = response.headers.get('Content-Disposition');

  // Detect format from URL (e.g., ?format=pdf)
  const formatMatch = endpoint.match(/[?&]format=(\w+)/);
  const format = formatMatch ? formatMatch[1] : 'pdf';

  let filename = `download.${format}`;  // Default with detected extension

  if (disposition) {
    // Try to extract filename - handles both quoted and unquoted filenames
    const filenameMatch = disposition.match(/filename[*]?=['"]?([^'";\s]+)['"]?/i);
    if (filenameMatch && filenameMatch[1]) {
      filename = filenameMatch[1];
      console.log('Extracted filename from header:', filename);
    }
  }

  console.log('Final download filename:', filename);

  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  window.URL.revokeObjectURL(url);
  document.body.removeChild(a);
};

// Conflicts API
export const conflictsAPI = {
  getAll: async (timetable_id?: number, is_resolved?: boolean) => {
    const params = new URLSearchParams();
    if (timetable_id) params.append('timetable_id', timetable_id.toString());
    if (is_resolved !== undefined) params.append('is_resolved', is_resolved.toString());
    const query = params.toString() ? `?${params.toString()}` : '';
    return apiRequest<any[]>(`/conflicts/${query}`);
  },

  getById: async (id: number) => {
    return apiRequest<any>(`/conflicts/${id}/`);
  },

  resolve: async (id: number) => {
    return apiRequest<any>(`/conflicts/${id}/resolve/`, {
      method: 'POST',
      body: JSON.stringify({ conflict_id: id, action: 'apply_fix' }),
    });
  },
};

// Users API
export const usersAPI = {
  getAll: async () => {
    return apiRequest<any[]>('/users/');
  },

  getMe: async () => {
    return apiRequest<any>('/users/me/');
  },
};


// Import API
export const importAPI = {
  getTemplate: async (type: string) => {
    return downloadFile(`/import/template/${type}/`);
  },

  preview: async (type: string, file: File) => {
    const formData = new FormData();
    formData.append('file', file);

    // We need to use fetch directly because apiRequest assumes JSON body
    const token = getToken();
    const response = await fetch(`${API_BASE}/import/preview/${type}/`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || error.error || 'Upload failed');
    }

    return response.json();
  },

  confirm: async (type: string, data: any[]) => {
    return apiRequest<{ message: string; count: number; errors?: string[] }>(`/import/confirm/${type}/`, {
      method: 'POST',
      body: JSON.stringify({ data }),
    });
  },
};
