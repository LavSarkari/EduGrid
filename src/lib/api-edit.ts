/**
 * API client for Timetable Edit functionality
 * 
 * This is a NEW file that doesn't modify existing api.ts
 * Provides functions to interact with edit-specific endpoints
 */

import { config } from './config';

const API_BASE = config.apiBase;

// Helper for making authenticated requests
async function apiRequest<T>(
    endpoint: string,
    options: RequestInit = {}
): Promise<T> {
    const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;

    const headers: HeadersInit = {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
        ...(options.headers || {}),
    };

    const fullUrl = `${API_BASE}${endpoint}`;
    console.log('API Request:', fullUrl);

    const response = await fetch(fullUrl, {
        ...options,
        headers,
    });

    if (!response.ok) {
        let errorMsg = 'Request failed';
        try {
            const error = await response.json();
            errorMsg = error.detail || error.error || error.message || JSON.stringify(error);
        } catch (e) {
            // If JSON parsing fails, use status text (likely HTML response for 404/500)
            errorMsg = `Request failed: ${response.status} ${response.statusText}`;

            // Log the raw text for debugging if needed
            const text = await response.text().catch(() => '');
            console.error('API Error (Non-JSON):', text.substring(0, 200));
        }
        throw new Error(errorMsg);
    }

    return response.json();
}

export interface Teacher {
    id: number;
    name: string;
    email: string;
    rank: string;
    current_weekly_load: number;
    current_daily_load: number;
    max_weekly_load: number;
    max_daily_load: number;
    status: 'available' | 'busy';
    reason?: string;
    conflict_details?: any;
    can_teach_subjects?: Array<{ id: number; name: string }>;
}

export interface AvailableTeachersResponse {
    available: Teacher[];
    busy: Teacher[];
}

export interface Subject {
    id: number;
    name: string;
    code: string;
    credits: number;
    is_lab: boolean;
    available_teachers: number[];
    teacher_count: number;
}

export interface Conflict {
    type: string;
    severity: string;
    message: string;
    details: any;
}

export interface ValidationResult {
    valid: boolean;
    conflicts: Conflict[];
    warnings: Conflict[];
}

export interface CellUpdateResult {
    success: boolean;
    cell: any;
    conflicts: Conflict[];
    warnings?: Conflict[];
}

export const timetableEditAPI = {
    /**
     * Get available and busy teachers for a specific time slot
     */
    getAvailableTeachers: async (
        timetableId: number,
        day: string,
        period: number,
        subjectId?: number
    ): Promise<AvailableTeachersResponse> => {
        const params = new URLSearchParams({
            day,
            period: period.toString(),
            ...(subjectId && { subject_id: subjectId.toString() }),
        });

        return apiRequest<AvailableTeachersResponse>(
            `/timetables/${timetableId}/available-teachers/?${params.toString()}`
        );
    },

    /**
     * Get available subjects for the timetable
     */
    getAvailableSubjects: async (timetableId: number): Promise<{ subjects: Subject[] }> => {
        return apiRequest<{ subjects: Subject[] }>(
            `/timetables/${timetableId}/available-subjects/`
        );
    },

    /**
     * Validate a cell update without saving (dry run)
     */
    validateCellUpdate: async (
        timetableId: number,
        data: {
            cell_id?: number;
            day: string;
            period: number;
            teacher_id: number;
            subject_id?: number;
            room_id?: number;
        }
    ): Promise<ValidationResult> => {
        return apiRequest<ValidationResult>(
            `/timetables/${timetableId}/cells/validate/`,
            {
                method: 'POST',
                body: JSON.stringify(data),
            }
        );
    },

    /**
     * Update a timetable cell
     */
    updateCell: async (
        timetableId: number,
        cellId: number,
        data: {
            teacher_id?: number;
            subject_id?: number;
            room_id?: number;
        }
    ): Promise<CellUpdateResult> => {
        return apiRequest<CellUpdateResult>(
            `/timetables/${timetableId}/cells/${cellId}/`,
            {
                method: 'PATCH',
                body: JSON.stringify(data),
            }
        );
    },

    /**
     * Get a teacher's full schedule
     */
    getTeacherSchedule: async (
        timetableId: number,
        teacherId: number
    ): Promise<{
        teacher: Teacher;
        schedule: Record<string, Record<number, any[]>>;
    }> => {
        return apiRequest(
            `/timetables/${timetableId}/teacher-schedule/${teacherId}/`
        );
    },
};
