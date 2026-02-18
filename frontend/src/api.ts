import axios from 'axios';
import type { IntentValidationRequest, IntentValidationResponse, HealthCheckResponse, StatsResponse, SessionHistoryResponse } from './types';

// Use Vite proxy - requests to /api will be forwarded to backend
const API_BASE_URL = import.meta.env.VITE_API_URL || '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const intentApi = {
  healthCheck: async (): Promise<HealthCheckResponse> => {
    const { data } = await api.get<HealthCheckResponse>('/api/health');
    return data;
  },

  validateIntent: async (request: IntentValidationRequest): Promise<IntentValidationResponse> => {
    console.log(`[API DEBUG] Sending request:`, request);
    const { data } = await api.post<IntentValidationResponse>('/api/validate', request);
    console.log(`[API DEBUG] Response received:`, data);
    return data;
  },

  getStats: async (): Promise<StatsResponse> => {
    const { data } = await api.get<StatsResponse>('/api/stats');
    return data;
  },

  getSessionHistory: async (sessionId: string): Promise<SessionHistoryResponse> => {
    const { data } = await api.get<SessionHistoryResponse>(`/api/session/${sessionId}/history`);
    return data;
  },

  clearSession: async (sessionId: string): Promise<void> => {
    await api.delete(`/api/session/${sessionId}`);
  },
};
