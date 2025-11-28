/**
 * Application Configuration
 * Centralized configuration for API URLs and other settings
 */

export const config = {
  apiUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  apiBase: `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1`,
} as const;

