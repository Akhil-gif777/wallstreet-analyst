/**
 * React Query hooks for fetching market data
 * 
 * Provides data fetching, caching, and state management
 */

import React from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  analysisApi, 
  reportsApi, 
  insightsApi, 
  activityApi,
  healthApi 
} from '../api/client';
import { transformMarketReport, transformStockInsight } from '../api/utils';

// Query keys for cache management
export const queryKeys = {
  analysisStatus: ['analysis', 'status'],
  latestReport: ['reports', 'latest'],
  reportByDate: (date: string) => ['reports', 'date', date],
  stockInsights: (ticker: string) => ['insights', 'stock', ticker],
  sectorInsights: (sector: string) => ['insights', 'sector', sector],
  health: ['health'],
};

/**
 * Hook to get analysis status
 * Polls every 2 seconds when analysis is running to catch completion faster
 */
export const useAnalysisStatus = () => {
  const queryClient = useQueryClient();
  
  const { data, isLoading, error } = useQuery({
    queryKey: queryKeys.analysisStatus,
    queryFn: analysisApi.getStatus,
    refetchInterval: (data) => {
      // Poll every 2 seconds if analysis is running (faster polling to catch completion)
      if (data?.is_running) {
        return 2000; // Poll every 2 seconds while running
      }
      
      return false; // Stop polling once confirmed not running
    },
    retry: 2, // Retry failed requests 2 times
    retryDelay: 1000, // Wait 1 second between retries
    staleTime: 0, // Always consider data stale - we want fresh status
    refetchOnWindowFocus: true, // Refetch when window regains focus
    refetchOnMount: true, // Refetch when component mounts
  });

  // Watch for completion and auto-refresh related data
  React.useEffect(() => {
    if (data && !data.is_running && data.last_result === 'success') {
      // Analysis completed - immediately refresh all data
      queryClient.invalidateQueries({ queryKey: queryKeys.latestReport });
      queryClient.invalidateQueries({ queryKey: ['reports', 'history'] });
      queryClient.invalidateQueries({ queryKey: ['insights', 'all-stocks'] });
      queryClient.invalidateQueries({ queryKey: ['insights', 'all-sectors'] });
      queryClient.invalidateQueries({ queryKey: queryKeys.stockInsights });
      queryClient.invalidateQueries({ queryKey: queryKeys.sectorInsights });
      queryClient.invalidateQueries({ queryKey: ['themes', 'detailed'] });
      queryClient.invalidateQueries({ queryKey: ['activity', 'feed'] });

      // Force immediate refetch of critical dashboard data
      queryClient.refetchQueries({ queryKey: queryKeys.latestReport });
      queryClient.refetchQueries({ queryKey: ['reports', 'history'] });
      queryClient.refetchQueries({ queryKey: ['insights', 'all-stocks'] });
      queryClient.refetchQueries({ queryKey: ['activity', 'feed'] });
    }
  }, [data?.is_running, data?.last_result, queryClient]);

  return {
    status: data,
    isRunning: data?.is_running || false,
    isLoading,
    error,
  };
};

/**
 * Hook to trigger new analysis
 */
export const useRunAnalysis = (mode: string = 'demo') => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => analysisApi.runAnalysis(mode),
    onSuccess: () => {
      // Immediately refetch status to get updated is_running flag
      queryClient.invalidateQueries({ queryKey: queryKeys.analysisStatus });
      queryClient.refetchQueries({ queryKey: queryKeys.analysisStatus });
      // Invalidate reports so they refresh when analysis completes
      queryClient.invalidateQueries({ queryKey: queryKeys.latestReport });
    },
  });
};

/**
 * Hook to get latest market report
 */
export const useLatestReport = () => {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: queryKeys.latestReport,
    queryFn: async () => {
      const report = await reportsApi.getLatest();
      return transformMarketReport(report);
    },
    staleTime: 10 * 1000, // 10 seconds (much shorter to catch new reports quickly)
    cacheTime: 30 * 1000, // Keep in cache for 30 seconds
    retry: 2,
    refetchOnWindowFocus: true, // Refetch when user returns to tab
  });

  return {
    report: data,
    isLoading,
    error,
    refetch,
  };
};

/**
 * Hook to get report by date
 */
export const useReportByDate = (date: string) => {
  return useQuery({
    queryKey: queryKeys.reportByDate(date),
    queryFn: () => reportsApi.getByDate(date),
    enabled: !!date, // Only run if date is provided
    staleTime: 60 * 60 * 1000, // 1 hour (historical data doesn't change)
  });
};

/**
 * Hook to get stock insights
 */
export const useStockInsights = (ticker: string, limit: number = 10) => {
  const { data, isLoading, error } = useQuery({
    queryKey: [...queryKeys.stockInsights(ticker), limit],
    queryFn: async () => {
      const response = await insightsApi.getStockInsights(ticker, limit);
      return {
        ...response,
        insights: response.insights.map(transformStockInsight),
      };
    },
    enabled: !!ticker,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });

  return {
    data,
    insights: data?.insights || [],
    isLoading,
    error,
  };
};

/**
 * Hook to get sector insights
 */
export const useSectorInsights = (sector: string, limit: number = 10) => {
  const { data, isLoading, error } = useQuery({
    queryKey: [...queryKeys.sectorInsights(sector), limit],
    queryFn: () => insightsApi.getSectorInsights(sector, limit),
    enabled: !!sector,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });

  return {
    data,
    insights: data?.insights || [],
    isLoading,
    error,
  };
};

/**
 * Hook to check system health
 */
export const useHealthCheck = () => {
  return useQuery({
    queryKey: queryKeys.health,
    queryFn: healthApi.check,
    refetchInterval: 30000, // Check every 30 seconds
    retry: false,
  });
};

/**
 * Hook to get activity feed
 */
export const useActivityFeed = (limit: number = 20) => {
  return useQuery({
    queryKey: ['activity', 'feed', limit],
    queryFn: () => activityApi.getFeed(limit),
    refetchInterval: 30000, // Refresh every 30 seconds
    staleTime: 15000, // 15 seconds
  });
};

/**
 * Hook to get detailed themes
 */
export const useDetailedThemes = (limit: number = 10) => {
  return useQuery({
    queryKey: ['themes', 'detailed', limit],
    queryFn: () => activityApi.getThemes(limit),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to get detailed stock insights (for detail page)
 */
export const useStockDetailed = (ticker: string) => {
  return useQuery({
    queryKey: ['stock', 'detailed', ticker],
    queryFn: () => insightsApi.getStockDetailed(ticker),
    enabled: !!ticker,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to get detailed sector insights (for detail page)
 */
export const useSectorDetailed = (sector: string) => {
  return useQuery({
    queryKey: ['sector', 'detailed', sector],
    queryFn: () => insightsApi.getSectorDetailed(sector),
    enabled: !!sector,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to get all stocks
 */
export const useAllStocks = (limit: number = 100) => {
  const { data, isLoading, error } = useQuery({
    queryKey: ['stocks', 'all', limit],
    queryFn: async () => {
      const response = await insightsApi.getAllStocks(limit);
      return {
        ...response,
        stocks: response.stocks.map(transformStockInsight),
      };
    },
    staleTime: 30 * 1000, // 30 seconds (reduced from 10 to prevent frequent reordering)
    cacheTime: 60 * 1000, // Keep in cache for 60 seconds
    refetchOnWindowFocus: false, // Disabled to prevent reordering when switching tabs
  });

  return {
    data,
    stocks: data?.stocks || [],
    isLoading,
    error,
  };
};

/**
 * Hook to get all sectors
 */
export const useAllSectors = () => {
  return useQuery({
    queryKey: ['sectors', 'all'],
    queryFn: () => insightsApi.getAllSectors(),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to get stock price history
 */
export const useStockPriceHistory = (ticker: string, days: number = 30) => {
  return useQuery({
    queryKey: ['stock', 'price-history', ticker, days],
    queryFn: () => insightsApi.getStockPriceHistory(ticker, days),
    enabled: !!ticker,
    staleTime: 2 * 60 * 1000, // 2 minutes
  });
};

/**
 * Hook to get related stocks
 */
export const useRelatedStocks = (ticker: string, limit: number = 4) => {
  return useQuery({
    queryKey: ['stock', 'related', ticker, limit],
    queryFn: () => insightsApi.getRelatedStocks(ticker, limit),
    enabled: !!ticker,
    staleTime: 10 * 60 * 1000, // 10 minutes
  });
};

/**
 * Hook to get sector correlations
 */
export const useSectorCorrelations = (sector: string) => {
  return useQuery({
    queryKey: ['sector', 'correlations', sector],
    queryFn: () => insightsApi.getSectorCorrelations(sector),
    enabled: !!sector,
    staleTime: 10 * 60 * 1000, // 10 minutes
  });
};

/**
 * Hook to get reports history
 */
export const useReportsHistory = (limit: number = 10) => {
  return useQuery({
    queryKey: ['reports', 'history', limit],
    queryFn: () => reportsApi.getHistory(limit),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to invalidate all data (force refresh)
 */
export const useRefreshAllData = () => {
  const queryClient = useQueryClient();

  return () => {
    queryClient.invalidateQueries({ queryKey: queryKeys.latestReport });
    queryClient.invalidateQueries({ queryKey: queryKeys.analysisStatus });
  };
};

