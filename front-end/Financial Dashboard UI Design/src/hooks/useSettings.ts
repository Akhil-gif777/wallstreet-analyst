/**
 * Settings and preferences hooks
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import apiClient from '../api/client';

// ============================================
// Settings Types
// ============================================

export interface UserPreferences {
  // Analysis thresholds
  min_sentiment_score: number;
  min_confidence_level: number;
  article_age_limit_hours: number;
  source_credibility_min: number;
  
  // Notifications
  notify_high_confidence: boolean;
  notify_market_regime_change: boolean;
  notify_sector_sentiment_shift: boolean;
  notify_analysis_completion: boolean;
  notify_daily_summary: boolean;
  notify_breaking_news: boolean;
  
  // Privacy
  enable_2fa: boolean;
  anonymous_analytics: boolean;
  session_timeout_minutes: number;
}

export interface DataSource {
  name: string;
  status: 'active' | 'degraded' | 'down';
  latency: string;
  description?: string;
}

// ============================================
// Settings API
// ============================================

const settingsApi = {
  getSettings: async (): Promise<UserPreferences> => {
    const response = await apiClient.get('/api/v1/user/settings');
    return response.data;
  },

  updateSettings: async (preferences: Partial<UserPreferences>): Promise<UserPreferences> => {
    const response = await apiClient.put('/api/v1/user/settings', preferences);
    return response.data;
  },

  getDataSources: async () => {
    const response = await apiClient.get('/api/v1/user/sources/status');
    return response.data;
  },
};

// ============================================
// Settings Hooks
// ============================================

/**
 * Get user settings
 */
export const useSettings = () => {
  return useQuery({
    queryKey: ['user', 'settings'],
    queryFn: settingsApi.getSettings,
    staleTime: 10 * 60 * 1000, // 10 minutes
  });
};

/**
 * Update user settings
 */
export const useUpdateSettings = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: settingsApi.updateSettings,
    onSuccess: (data) => {
      // Update cache
      queryClient.setQueryData(['user', 'settings'], data);
    },
  });
};

/**
 * Get data sources status
 */
export const useDataSources = () => {
  return useQuery({
    queryKey: ['user', 'sources'],
    queryFn: settingsApi.getDataSources,
    refetchInterval: 30000, // Refresh every 30 seconds
  });
};

