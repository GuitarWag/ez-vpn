/**
 * API Service Layer
 * Handles all HTTP requests to the EZ-VPN backend
 */

import axios, { AxiosError } from 'axios';
import type {
  Region,
  ProvisionRequest,
  ProvisionResponse,
  StatusResponse,
  HealthCheckResponse,
  ErrorResponse,
} from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Get list of available VPN regions
 */
export const getRegions = async (): Promise<Region[]> => {
  try {
    const response = await api.get<{ regions: Region[] }>('/vpn/regions');
    return response.data.regions;
  } catch (error) {
    throw handleApiError(error);
  }
};

/**
 * Provision a new VPN instance
 */
export const provisionVpn = async (
  request: ProvisionRequest
): Promise<ProvisionResponse> => {
  try {
    const response = await api.post<ProvisionResponse>('/vpn/provision', request);
    return response.data;
  } catch (error) {
    throw handleApiError(error);
  }
};

/**
 * Get status of a VPN instance
 */
export const getVpnStatus = async (instanceId: string): Promise<StatusResponse> => {
  try {
    const response = await api.get<StatusResponse>(`/vpn/status/${instanceId}`);
    return response.data;
  } catch (error) {
    throw handleApiError(error);
  }
};

/**
 * Check backend health status
 */
export const checkHealth = async (): Promise<HealthCheckResponse> => {
  try {
    const response = await api.get<HealthCheckResponse>('/health');
    return response.data;
  } catch (error) {
    throw handleApiError(error);
  }
};

/**
 * Handle API errors and extract meaningful error messages
 */
function handleApiError(error: unknown): Error {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ErrorResponse>;

    if (axiosError.response) {
      // Server responded with error
      const message = axiosError.response.data?.detail || axiosError.message;
      return new Error(message);
    } else if (axiosError.request) {
      // Request made but no response
      return new Error('No response from server. Please check your connection.');
    }
  }

  // Unknown error
  return new Error('An unexpected error occurred');
}

export default api;
