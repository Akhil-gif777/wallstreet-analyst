/**
 * TypeScript type definitions for API responses
 * 
 * These types match the backend Pydantic models
 */

// ============================================
// Analysis Types
// ============================================

export interface AnalysisStatus {
  is_running: boolean;
  last_run: string | null;
  last_result: string | null;
}

export interface AnalysisRunResponse {
  status: string;
  message: string;
  timestamp: string;
}

// ============================================
// Market Report Types
// ============================================

export interface MarketReport {
  _id: string;
  report_id: string;
  report_date: string;
  market_regime: 'risk_on' | 'risk_off';
  market_breadth: number; // 0-1, multiply by 100 for display
  dominant_themes: string[];
  sector_rankings: SectorRanking[];
  top_stock_insights: StockInsightSummary[];
  tier_stats: TierStats;
  metadata: ReportMetadata;
}

export interface SectorRanking {
  rank: number;
  sector: string;
  sentiment: number; // 0-1, multiply by 100 for display
  aggregate_score: number;
  stock_count: number;
  trend?: 'up' | 'down' | 'neutral';
  trend_value?: number;
}

export interface StockInsightSummary {
  ticker: string;
  company_name?: string;
  sector: string;
  catalyst: string;
  reasoning: string;
  sentiment: number; // 0-1, multiply by 100 for display
  confidence: number; // 0-1, multiply by 100 for display
  final_confidence?: number;
  tier: 'high_confidence' | 'emerging' | 'watchlist';
  price_impact: 'strong_positive' | 'positive' | 'neutral' | 'negative' | 'strong_negative';
  analysis_timestamp?: string;
}

export interface TierStats {
  high_confidence: number;
  emerging: number;
  watchlist: number;
  avg_confidence: number;
}

export interface ReportMetadata {
  articles_processed: number;
  total_insights: number;
  analysis_duration_seconds: number;
  high_confidence_count?: number;
  sectors_analyzed?: number;
}

// ============================================
// Stock Insights Types
// ============================================

export interface StockInsightsResponse {
  ticker: string;
  count: number;
  insights: StockInsight[];
}

export interface StockInsight {
  _id?: string;
  ticker: string;
  company_name: string;
  sector: string;
  catalyst: string;
  reasoning: string;
  sentiment: number;
  confidence: number;
  final_confidence: number;
  price_impact: 'strong_positive' | 'positive' | 'neutral' | 'negative' | 'strong_negative';
  analysis_timestamp: string;
  sources?: string[];
  article_count?: number;
  // Market data (if available)
  current_price?: number;
  price_change?: number;
  price_change_percent?: number;
  volume?: number;
  market_cap?: number;
}

// ============================================
// Sector Insights Types
// ============================================

export interface SectorInsightsResponse {
  sector: string;
  count: number;
  insights: SectorInsight[];
}

export interface SectorInsight {
  _id?: string;
  sector: string;
  sentiment: number;
  aggregate_confidence: number;
  stocks_analyzed: number;
  key_drivers: string[];
  top_stocks: string[];
  market_cap_weighted_sentiment: number;
  analysis_timestamp: string;
  risk_factors?: string[];
  opportunities?: string[];
}

// ============================================
// Health Check Types
// ============================================

export interface HealthCheckResponse {
  status: 'healthy' | 'degraded' | 'unhealthy';
  mongodb: 'up' | 'down';
  ollama: 'up' | 'down';
  timestamp: string;
  error?: string;
}

// ============================================
// All Stocks/Sectors Types
// ============================================

export interface AllStocksResponse {
  stocks: StockInsight[];
  count: number;
}

export interface SectorData {
  name: string;
  sentiment: number; // 0-100 scale
  stocksAnalyzed: number;
  trend: 'up' | 'down' | 'neutral';
  trendValue: number;
  marketCap: number;
  avgChange: number;
  topStocks: string[];
  keyThemes: string[];
}

export interface AllSectorsResponse {
  sectors: SectorData[];
  count: number;
}

// ============================================
// Price History Types
// ============================================

export interface PriceHistoryDataPoint {
  date: string;
  price: number;
  volume: number;
  sentiment: number; // 0-100 scale
}

export interface PriceHistoryResponse {
  ticker: string;
  data: PriceHistoryDataPoint[];
}

// ============================================
// Related Stocks Types
// ============================================

export interface RelatedStock {
  ticker: string;
  sector: string;
  correlation: number;
}

export interface RelatedStocksResponse {
  ticker: string;
  related_stocks: RelatedStock[];
}

// ============================================
// Sector Correlations Types
// ============================================

export interface SectorCorrelation {
  sector: string;
  correlation: number; // 0-100 scale
}

export interface SectorCorrelationsResponse {
  sector: string;
  correlations: SectorCorrelation[];
}

// ============================================
// Reports History Types
// ============================================

export interface HistoricalReport {
  id: string;
  date: string;
  time: string;
  marketRegime: string;
  highlights: string[];
  totalInsights: number;
  articlesProcessed: number;
}

export interface ReportsHistoryResponse {
  reports: HistoricalReport[];
  count: number;
}

// ============================================
// Detailed View Types
// ============================================

export interface StockDetailedResponse {
  ticker: string;
  company_name: string;
  sector: string;
  current_price: number;
  price_change: number;
  price_change_percent: number;
  volume: number;
  market_cap: number;
  catalyst: string;
  reasoning: string;
  sentiment: number;
  confidence: number;
  price_impact: string;
  historical_data: PriceHistoryDataPoint[];
  catalysts: CatalystArticle[];
  related_stocks: RelatedStock[];
  ai_analysis: AIAnalysis;
}

export interface CatalystArticle {
  date: string;
  title: string;
  source: string;
  credibility: number;
  sentiment: number;
  summary: string;
}

export interface AIAnalysis {
  investment_thesis: string;
  key_risks: string[];
  catalysts_to_watch: string[];
}

export interface SectorDetailedResponse {
  sector: string;
  sentiment: number;
  confidence: number;
  stocks_analyzed: number;
  market_cap_weighted: number;
  articles_processed: number;
  avg_confidence: number;
  top_stocks: SectorTopStock[];
  sector_themes: SectorTheme[];
  cross_sector_correlations: SectorCorrelation[];
  bullish_factors: string[];
  risk_factors: string[];
  key_metrics: SectorKeyMetrics;
}

export interface SectorTopStock {
  ticker: string;
  company: string;
  sentiment: number;
  marketCap: number;
  change: number;
}

export interface SectorTheme {
  theme: string;
  mentions: number;
  growth: string;
}

export interface SectorKeyMetrics {
  pe_ratio: number;
  revenue_growth: number;
  margin_trend: number;
  rd_spend: number;
}

// ============================================
// UI-Specific Types (Frontend only)
// ============================================

export interface StockForTable extends StockInsight {
  // Additional UI fields
  lastUpdate: string;
}

export interface ThemeData {
  name: string;
  mentions: number;
  relatedStocks: string[];
  confidence: number;
}

export interface ActivityFeedItem {
  id: string;
  type: 'article' | 'insight' | 'alert' | 'update';
  title: string;
  description: string;
  timestamp: string;
  source?: string;
  ticker?: string;
}

