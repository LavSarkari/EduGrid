/**
 * Constants for the EduGrid application.
 * Centralizes hardcoded values for better maintainability.
 */

// User Roles
export const ROLE_UNIVERSITY_ADMIN = 'university_admin';
export const ROLE_HOD = 'hod';
export const ROLE_TEACHER = 'teacher';

export const ROLE_CHOICES = [
    { value: ROLE_UNIVERSITY_ADMIN, label: 'University Admin' },
    { value: ROLE_HOD, label: 'Head of Department' },
    { value: ROLE_TEACHER, label: 'Teacher' },
] as const;

// Faculty Ranks
export const RANK_PROFESSOR = 'Professor';
export const RANK_ASSOCIATE_PROFESSOR = 'Associate Professor';
export const RANK_ASSISTANT_PROFESSOR = 'Assistant Professor';
export const RANK_LECTURER = 'Lecturer';

export const RANK_CHOICES = [
    { value: RANK_PROFESSOR, label: 'Professor' },
    { value: RANK_ASSOCIATE_PROFESSOR, label: 'Associate Professor' },
    { value: RANK_ASSISTANT_PROFESSOR, label: 'Assistant Professor' },
    { value: RANK_LECTURER, label: 'Lecturer' },
] as const;

// Room Types
export const ROOM_TYPE_CLASSROOM = 'classroom';
export const ROOM_TYPE_LAB = 'lab';
export const ROOM_TYPE_SEMINAR = 'seminar_hall';
export const ROOM_TYPE_AUDITORIUM = 'auditorium';

export const ROOM_TYPE_CHOICES = [
    { value: ROOM_TYPE_CLASSROOM, label: 'Classroom' },
    { value: ROOM_TYPE_LAB, label: 'Lab' },
    { value: ROOM_TYPE_SEMINAR, label: 'Seminar Hall' },
    { value: ROOM_TYPE_AUDITORIUM, label: 'Auditorium' },
] as const;

// API Configuration
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// Pagination
export const DEFAULT_PAGE_SIZE = 100;

// Password Requirements
export const PASSWORD_MIN_LENGTH = 8;
export const PASSWORD_REQUIREMENTS = [
    'At least 8 characters',
    'One uppercase letter',
    'One number',
    'One special character',
] as const;
