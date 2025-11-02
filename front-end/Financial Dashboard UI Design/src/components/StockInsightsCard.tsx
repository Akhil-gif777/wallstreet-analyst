import { useState, useMemo } from 'react';
import { Search, ChevronDown, ChevronUp, TrendingUp, TrendingDown, Minus, Star, Sparkles } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from './ui/collapsible';
import { useLatestReport } from '../hooks/useMarketData';

interface StockInsight {
  ticker: string;
  company: string;
  sector: string;
  catalyst: string;
  fullReasoning: string;
  sentiment: number;
  confidence: number;
  tier: 'high_confidence' | 'emerging' | 'watchlist';
  priceImpact: 'strong_positive' | 'positive' | 'neutral' | 'negative' | 'strong_negative';
}

interface StockInsightsCardProps {
  onStockClick: (ticker: string) => void;
  runNumber: number;
  lastUpdate: string;
  isNewData?: boolean;
}

export function StockInsightsCard({ onStockClick, runNumber, lastUpdate, isNewData }: StockInsightsCardProps) {
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedId, setExpandedId] = useState<string | null>(null);
  
  // Fetch real data from API
  const { report, isLoading } = useLatestReport();
  
  // Transform report data to match component interface
  const insights = useMemo(() => {
    if (!report?.top_stock_insights) {
      return [];
    }

    return report.top_stock_insights.map((insight) => ({
      ticker: insight.ticker,
      company: insight.company_name || insight.ticker,
      sector: insight.sector,
      catalyst: insight.catalyst,
      fullReasoning: insight.reasoning,
      sentiment: Math.round(insight.sentiment || 0), // Already 0-100 from transformStockInsight
      confidence: Math.round(insight.confidence || insight.final_confidence || 0), // Already 0-100 from transformStockInsight
      tier: insight.tier,
      priceImpact: insight.price_impact || 'neutral',
    }));
  }, [report]);

  const filteredInsights = useMemo(() => {
    return insights.filter(
      (insight) =>
        insight.ticker.toLowerCase().includes(searchTerm.toLowerCase()) ||
        insight.company.toLowerCase().includes(searchTerm.toLowerCase()) ||
        insight.sector.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [insights, searchTerm]);

  // Show loading state
  if (isLoading) {
    return (
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Top Stock Insights</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-500">Loading insights...</p>
        </CardContent>
      </Card>
    );
  }

  // Show empty state if no insights
  if (!insights || insights.length === 0) {
    return (
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Top Stock Insights</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-500">
            No insights available. Run an analysis to generate stock insights.
          </p>
        </CardContent>
      </Card>
    );
  }

  const getSentimentColor = (sentiment: number) => {
    if (sentiment >= 70) return 'text-emerald-600';
    if (sentiment >= 40) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getSentimentBg = (sentiment: number) => {
    if (sentiment >= 70) return 'bg-emerald-100';
    if (sentiment >= 40) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  const getPriceImpactIcon = (impact: string) => {
    switch (impact) {
      case 'strong_positive':
        return <TrendingUp className="h-5 w-5 text-emerald-600" />;
      case 'positive':
        return <TrendingUp className="h-5 w-5 text-emerald-500" />;
      case 'neutral':
        return <Minus className="h-5 w-5 text-slate-400" />;
      case 'negative':
        return <TrendingDown className="h-5 w-5 text-red-500" />;
      case 'strong_negative':
        return <TrendingDown className="h-5 w-5 text-red-600" />;
    }
  };

  const getPriceImpactLabel = (impact: string) => {
    switch (impact) {
      case 'strong_positive':
        return 'Strong Positive';
      case 'positive':
        return 'Positive';
      case 'neutral':
        return 'Neutral';
      case 'negative':
        return 'Negative';
      case 'strong_negative':
        return 'Strong Negative';
    }
  };

  const getStarRating = (confidence: number) => {
    const stars = Math.round((confidence / 100) * 5);
    return stars;
  };

  const getTierBadge = (tier: string) => {
    switch (tier) {
      case 'high_confidence':
        return { label: 'High Confidence', className: 'bg-emerald-500 text-white' };
      case 'emerging':
        return { label: 'Emerging', className: 'bg-blue-500 text-white' };
      case 'watchlist':
        return { label: 'Watchlist', className: 'bg-orange-500 text-white' };
      default:
        return { label: 'Unknown', className: 'bg-slate-500 text-white' };
    }
  };

  return (
    <Card className={`border-purple-200/50 transition-all ${isNewData ? 'animate-in fade-in slide-in-from-bottom-2' : ''}`}>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span>Top Stock Insights</span>
            {isNewData && (
              <Badge className="animate-pulse bg-gradient-to-r from-purple-600 to-blue-600">
                <Sparkles className="mr-1 h-3 w-3" />
                New
              </Badge>
            )}
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="outline" className="text-xs text-slate-600">
              Run #{runNumber}
            </Badge>
            <Badge variant="outline" className="text-purple-700">
              {filteredInsights.length} Stocks
            </Badge>
          </div>
        </CardTitle>
        <div className="flex items-center justify-between">
          <div className="relative mt-4 flex-1">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <Input
              placeholder="Search by ticker, company, or sector..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10"
            />
          </div>
          <p className="ml-4 mt-4 text-xs text-slate-500">Updated {lastUpdate}</p>
        </div>
      </CardHeader>
      <CardContent>
        {filteredInsights.length === 0 ? (
          <div className="rounded-lg border border-slate-200 bg-slate-50 p-8 text-center">
            <p className="text-lg font-semibold text-slate-900">
              {insights.length === 0 ? 'Analysis completed but no insights found' : 'No stocks match your search'}
            </p>
            <p className="mt-2 text-sm text-slate-600">
              {insights.length === 0
                ? 'This analysis run did not generate any actionable stock insights. This may be due to limited article coverage or lack of valid tickers.'
                : 'Try adjusting your search or filter criteria'}
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredInsights.map((insight) => (
            <Collapsible
              key={insight.ticker}
              open={expandedId === insight.ticker}
              onOpenChange={() => setExpandedId(expandedId === insight.ticker ? null : insight.ticker)}
            >
              <div className="rounded-lg border border-slate-200 bg-white p-4 transition-all hover:border-purple-300 hover:shadow-md">
                <div className="space-y-3">
                  {/* Header Row */}
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-start gap-3">
                      <Button
                        variant="ghost"
                        className="h-auto p-0 hover:bg-transparent"
                        onClick={() => onStockClick(insight.ticker)}
                      >
                        <span className="text-2xl text-slate-900">{insight.ticker}</span>
                      </Button>
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <p className="text-sm text-slate-600">{insight.company}</p>
                          <Badge className={`text-xs ${getTierBadge(insight.tier).className}`}>
                            {getTierBadge(insight.tier).label}
                          </Badge>
                        </div>
                        <Badge variant="outline" className="text-xs">
                          {insight.sector}
                        </Badge>
                      </div>
                    </div>
                    
                    {/* Price Impact */}
                    <div className="flex items-center gap-2">
                      {getPriceImpactIcon(insight.priceImpact)}
                      <span className="text-sm text-slate-600">{getPriceImpactLabel(insight.priceImpact)}</span>
                    </div>
                  </div>

                  {/* Catalyst */}
                  <p className="text-sm text-slate-700">{insight.catalyst}</p>

                  {/* Metrics Row */}
                  <div className="flex items-center gap-6">
                    {/* Sentiment Score */}
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-slate-500">Sentiment:</span>
                      <div className={`rounded-full px-3 py-1 ${getSentimentBg(insight.sentiment)}`}>
                        <span className={`${getSentimentColor(insight.sentiment)}`}>
                          {insight.sentiment}
                        </span>
                      </div>
                    </div>

                    {/* Confidence Score */}
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-slate-500">Confidence:</span>
                      <div className="flex items-center gap-1">
                        {[...Array(5)].map((_, i) => (
                          <Star
                            key={i}
                            className={`h-4 w-4 ${
                              i < getStarRating(insight.confidence)
                                ? 'fill-yellow-400 text-yellow-400'
                                : 'text-slate-300'
                            }`}
                          />
                        ))}
                        <span className="ml-1 text-sm text-slate-600">{insight.confidence}%</span>
                      </div>
                    </div>

                    {/* Expand Button */}
                    <CollapsibleTrigger asChild>
                      <Button variant="ghost" size="sm" className="ml-auto">
                        {expandedId === insight.ticker ? (
                          <>
                            <ChevronUp className="mr-1 h-4 w-4" />
                            Less
                          </>
                        ) : (
                          <>
                            <ChevronDown className="mr-1 h-4 w-4" />
                            More
                          </>
                        )}
                      </Button>
                    </CollapsibleTrigger>
                  </div>

                  {/* Expanded Content */}
                  <CollapsibleContent>
                    <div className="mt-3 rounded-md bg-slate-50 p-4">
                      <p className="mb-2 text-xs text-slate-600">Full AI Analysis:</p>
                      <p className="text-sm text-slate-700">{insight.fullReasoning}</p>
                    </div>
                  </CollapsibleContent>
                </div>
              </div>
            </Collapsible>
          ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
