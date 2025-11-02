/**
 * Authentication hooks for login, signup, and user management
 */

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import apiClient from '../api/client';

// ============================================
// Auth API Calls
// ============================================

interface LoginCredentials {
  email: string;
  password: string;
}

interface SignupData {
  email: string;
  full_name: string;
  company?: string;
  password: string;
}

interface AuthResponse {
  access_token: string;
  token_type: string;
  user: {
    id: string;
    email: string;
    full_name: string;
    company?: string;
    plan_type: string;
    preferences: any;
  };
}

const authApi = {
  login: async (credentials: LoginCredentials): Promise<AuthResponse> => {
    const response = await apiClient.post('/api/v1/auth/login', credentials);
    return response.data;
  },

  signup: async (data: SignupData): Promise<AuthResponse> => {
    const response = await apiClient.post('/api/v1/auth/signup', data);
    return response.data;
  },

  loginDemo: async (): Promise<AuthResponse> => {
    const response = await apiClient.post('/api/v1/auth/demo');
    return response.data;
  },

  logout: async () => {
    const response = await apiClient.post('/api/v1/auth/logout');
    return response.data;
  },

  getMe: async () => {
    const response = await apiClient.get('/api/v1/user/me');
    return response.data;
  },
};

// ============================================
// Auth Hooks
// ============================================

/**
 * Hook for user login
 */
export const useLogin = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: authApi.login,
    onSuccess: (data) => {
      // Store token in localStorage
      localStorage.setItem('auth_token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      
      // Update query cache
      queryClient.setQueryData(['user', 'me'], data.user);
      
      // Update axios default header
      apiClient.defaults.headers.common['Authorization'] = `Bearer ${data.access_token}`;
    },
  });
};

/**
 * Hook for user signup
 */
export const useSignup = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: authApi.signup,
    onSuccess: (data) => {
      // Store token in localStorage
      localStorage.setItem('auth_token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      
      // Update query cache
      queryClient.setQueryData(['user', 'me'], data.user);
      
      // Update axios default header
      apiClient.defaults.headers.common['Authorization'] = `Bearer ${data.access_token}`;
    },
  });
};

/**
 * Hook for demo login
 */
export const useDemoLogin = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: authApi.loginDemo,
    onSuccess: (data) => {
      // Store token in localStorage
      localStorage.setItem('auth_token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      
      // Update query cache
      queryClient.setQueryData(['user', 'me'], data.user);
      
      // Update axios default header
      apiClient.defaults.headers.common['Authorization'] = `Bearer ${data.access_token}`;
    },
  });
};

/**
 * Hook for logout
 */
export const useLogout = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: authApi.logout,
    onSuccess: () => {
      // Clear localStorage
      localStorage.removeItem('auth_token');
      localStorage.removeItem('user');
      
      // Clear axios header
      delete apiClient.defaults.headers.common['Authorization'];
      
      // Clear all cached data
      queryClient.clear();
    },
  });
};

/**
 * Hook to get current user
 */
export const useCurrentUser = () => {
  return useQuery({
    queryKey: ['user', 'me'],
    queryFn: authApi.getMe,
    enabled: !!localStorage.getItem('auth_token'),
    staleTime: 60 * 60 * 1000, // 1 hour
  });
};

/**
 * Check if user is authenticated
 */
export const useIsAuthenticated = (): boolean => {
  return !!localStorage.getItem('auth_token');
};

/**
 * Initialize auth on app load
 */
export const initializeAuth = () => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  }
};

