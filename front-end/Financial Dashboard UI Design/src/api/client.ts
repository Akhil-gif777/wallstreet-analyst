/**
 * API Client for Market Analyst Backend
 * 
 * Centralized HTTP client for all backend API calls
 */

import axios, { AxiosError, AxiosInstance } from 'axios';

// Backend URL - change based on environment
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// Create axios instance with defaults
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add auth token when available
apiClient.interceptors.request.use(
  (config) => {
    // Add authentication token if available
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle errors globally
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    // Handle common errors
    if (error.response?.status === 401) {
      // Unauthorized - redirect to login
      console.error('Unauthorized - please log in');
      // Clear auth data
      localStorage.removeItem('auth_token');
      localStorage.removeItem('user');
      // Optionally redirect to login
      // window.location.href = '/';
    } else if (error.response?.status === 404) {
      console.error('Resource not found');
    } else if (error.response?.status === 500) {
      console.error('Server error - please try again later');
    } else if (error.code === 'ECONNABORTED') {
      console.error('Request timeout - please check your connection');
    }
    
    return Promise.reject(error);
  }
);

// ============================================
// API ENDPOINTS
// ============================================

/**
 * Analysis Endpoints
 */
export const analysisApi = {
  // Trigger new analysis
  // This should return immediately (< 1 second), so normal timeout is fine
  runAnalysis: async (mode: string = 'demo') => {
    const response = await apiClient.post('/api/v1/analyze/run', null, {
      params: { mode },
      timeout: 5000, // 5 seconds is enough for starting background task
    });
    return response.data;
  },

  // Get analysis status
  // This should be fast, normal timeout is fine
  getStatus: async () => {
    const response = await apiClient.get('/api/v1/analyze/status', {
      timeout: 5000,
    });
    return response.data;
  },
};

/**
 * Reports Endpoints
 */
export const reportsApi = {
  // Get latest report
  getLatest: async () => {
    const response = await apiClient.get('/api/v1/reports/latest');
    return response.data;
  },

  // Get report by date (YYYY-MM-DD)
  getByDate: async (date: string) => {
    const response = await apiClient.get(`/api/v1/reports/${date}`);
    return response.data;
  },

  // Get reports history
  getHistory: async (limit: number = 10) => {
    const response = await apiClient.get('/api/v1/reports/history', {
      params: { limit },
    });
    return response.data;
  },
};

/**
 * Insights Endpoints
 */
export const insightsApi = {
  // Get all stocks with insights
  getAllStocks: async (limit: number = 100) => {
    const response = await apiClient.get('/api/v1/insights/all-stocks', {
      params: { limit },
    });
    return response.data;
  },

  // Get all sectors with comprehensive data
  getAllSectors: async () => {
    const response = await apiClient.get('/api/v1/insights/all-sectors');
    return response.data;
  },

  // Get stock insights by ticker
  getStockInsights: async (ticker: string, limit: number = 10) => {
    const response = await apiClient.get(`/api/v1/insights/stock/${ticker}`, {
      params: { limit },
    });
    return response.data;
  },

  // Get detailed stock insights (for detail view)
  getStockDetailed: async (ticker: string) => {
    const response = await apiClient.get(`/api/v1/insights/stock/${ticker}/detailed`);
    return response.data;
  },

  // Get stock price history with sentiment
  getStockPriceHistory: async (ticker: string, days: number = 30) => {
    const response = await apiClient.get(`/api/v1/insights/stock/${ticker}/price-history`, {
      params: { days },
    });
    return response.data;
  },

  // Get related stocks with correlations
  getRelatedStocks: async (ticker: string, limit: number = 4) => {
    const response = await apiClient.get(`/api/v1/insights/stock/${ticker}/related`, {
      params: { limit },
    });
    return response.data;
  },

  // Get sector insights
  getSectorInsights: async (sector: string, limit: number = 10) => {
    const response = await apiClient.get(`/api/v1/insights/sector/${sector}`, {
      params: { limit },
    });
    return response.data;
  },

  // Get detailed sector insights (for detail view)
  getSectorDetailed: async (sector: string) => {
    const response = await apiClient.get(`/api/v1/insights/sector/${sector}/detailed`);
    return response.data;
  },

  // Get sector correlations
  getSectorCorrelations: async (sector: string) => {
    const response = await apiClient.get(`/api/v1/insights/sector/${sector}/correlations`);
    return response.data;
  },
};

/**
 * Activity and Themes
 */
export const activityApi = {
  // Get activity feed
  getFeed: async (limit: number = 20) => {
    const response = await apiClient.get('/api/v1/activity/feed', {
      params: { limit },
    });
    return response.data;
  },

  // Get detailed themes
  getThemes: async (limit: number = 10) => {
    const response = await apiClient.get('/api/v1/themes/detailed', {
      params: { limit },
    });
    return response.data;
  },
};

/**
 * Health Check
 */
export const healthApi = {
  check: async () => {
    const response = await apiClient.get('/api/v1/health');
    return response.data;
  },
};

// Export the axios instance for custom requests
export default apiClient;
