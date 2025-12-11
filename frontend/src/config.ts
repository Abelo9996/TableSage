export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const ROUTES = {
  HOME: '/',
  PROFILE: '/profile',
  CLEANING: '/cleaning',
  SCHEMA: '/schema',
  MODELING: '/modeling',
  CHAT: '/chat',
} as const;

export const SEVERITY_COLORS = {
  high: 'text-red-600 bg-red-50',
  medium: 'text-yellow-600 bg-yellow-50',
  low: 'text-blue-600 bg-blue-50',
} as const;
