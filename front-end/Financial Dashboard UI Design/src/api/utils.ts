/**
 * Utility functions for data transformation and formatting
 */

import { format, formatDistanceToNow, parseISO } from 'date-fns';

/**
 * Transform backend percentage (0-1) to display percentage (0-100)
 */
export const toDisplayPercentage = (value: number): number => {
  return Math.round(value * 100);
};

/**
 * Transform backend price impact to display label
 */
export const getPriceImpactLabel = (impact: string): string => {
  const labels: Record<string, string> = {
    strong_positive: 'Strong Positive',
    positive: 'Positive',
    neutral: 'Neutral',
    negative: 'Negative',
    strong_negative: 'Strong Negative',
  };
  return labels[impact] || impact;
};

/**
 * Transform backend market regime to display format
 */
export const getMarketRegimeLabel = (regime: string): string => {
  return regime.toUpperCase().replace('_', ' ');
};

/**
 * Get sentiment color class for Tailwind
 */
export const getSentimentColorClass = (sentiment: number): string => {
  if (sentiment >= 70) return 'text-emerald-600';
  if (sentiment >= 40) return 'text-yellow-600';
  return 'text-red-600';
};

/**
 * Get sentiment background color class for Tailwind
 */
export const getSentimentBgClass = (sentiment: number): string => {
  if (sentiment >= 70) return 'bg-emerald-100';
  if (sentiment >= 40) return 'bg-yellow-100';
  return 'bg-red-100';
};

/**
 * Convert confidence (0-100) to star rating (1-5)
 */
export const getStarRating = (confidence: number): number => {
  return Math.round((confidence / 100) * 5);
};

/**
 * Format ISO date string to relative time (e.g., "2 minutes ago")
 */
export const formatRelativeTime = (isoDate: string): string => {
  try {
    const date = parseISO(isoDate);
    return formatDistanceToNow(date, { addSuffix: true });
  } catch (error) {
    return 'Unknown';
  }
};

/**
 * Format ISO date string to human-readable date
 */
export const formatDate = (isoDate: string, formatStr: string = 'PPpp'): string => {
  try {
    const date = parseISO(isoDate);
    return format(date, formatStr);
  } catch (error) {
    return 'Invalid date';
  }
};

/**
 * Format large numbers with suffixes (K, M, B)
 */
export const formatLargeNumber = (num: number): string => {
  if (num >= 1e9) return `${(num / 1e9).toFixed(1)}B`;
  if (num >= 1e6) return `${(num / 1e6).toFixed(1)}M`;
  if (num >= 1e3) return `${(num / 1e3).toFixed(1)}K`;
  return num.toFixed(0);
};

/**
 * Format currency
 */
export const formatCurrency = (amount: number, decimals: number = 2): string => {
  return `$${amount.toFixed(decimals)}`;
};

/**
 * Get trend icon based on trend value
 */
export const getTrendDirection = (trendValue: number): 'up' | 'down' | 'neutral' => {
  if (trendValue > 0.5) return 'up';
  if (trendValue < -0.5) return 'down';
  return 'neutral';
};

/**
 * Transform backend StockInsight to frontend StockInsight with display values
 */
export const transformStockInsight = (backendInsight: any) => {
  return {
    ...backendInsight,
    sentiment: toDisplayPercentage(backendInsight.sentiment),
    confidence: toDisplayPercentage(backendInsight.confidence),
    final_confidence: backendInsight.final_confidence 
      ? toDisplayPercentage(backendInsight.final_confidence)
      : toDisplayPercentage(backendInsight.confidence),
    lastUpdate: backendInsight.analysis_timestamp 
      ? formatRelativeTime(backendInsight.analysis_timestamp)
      : 'Unknown',
  };
};

/**
 * Transform backend SectorRanking to frontend display
 */
export const transformSectorRanking = (backendSector: any) => {
  return {
    ...backendSector,
    sentiment: toDisplayPercentage(backendSector.sentiment),
    trend: getTrendDirection(backendSector.sentiment - 0.5), // Simplified trend detection
  };
};

/**
 * Transform backend MarketReport to frontend display
 */
export const transformMarketReport = (backendReport: any) => {
  return {
    ...backendReport,
    market_breadth: toDisplayPercentage(backendReport.market_breadth),
    sector_rankings: backendReport.sector_rankings?.map(transformSectorRanking) || [],
    top_stock_insights: backendReport.top_stock_insights?.map(transformStockInsight) || [],
  };
};

/**
 * Check if analysis is currently running
 */
export const isAnalysisRunning = (status: any): boolean => {
  return status?.is_running === true;
};

/**
 * Check if last analysis was successful
 */
export const wasLastAnalysisSuccessful = (status: any): boolean => {
  return status?.last_result === 'success';
};

