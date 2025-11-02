import { useMemo } from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import { useLatestReport } from '../hooks/useMarketData';

interface SectorData {
  sector: string;
  sentiment: number;
  stocksAnalyzed: number;
  trend: 'up' | 'down' | 'neutral';
  trendValue: number;
}

interface SectorPerformanceCardProps {
  onSectorClick: (sector: string) => void;
  runNumber?: number;
}

export function SectorPerformanceCard({ onSectorClick, runNumber }: SectorPerformanceCardProps) {
  // Fetch real data from API
  const { report, isLoading } = useLatestReport();
  
  // Transform sector rankings from report
  const sectors = useMemo(() => {
    if (!report?.sector_rankings) {
      return [];
    }
    
    return report.sector_rankings.map((ranking) => {
      // sentiment is already 0-100 from transformSectorRanking
      const sentiment = Math.min(100, Math.max(0, ranking.sentiment || 0));
      
      // Determine trend based on sentiment (simple heuristic)
      let trend: 'up' | 'down' | 'neutral' = 'neutral';
      let trendValue = 0;
      
      if (ranking.trend) {
        trend = ranking.trend;
        trendValue = ranking.trend_value || 0;
      } else {
        // Fallback: determine trend from sentiment level
        if (sentiment >= 60) {
          trend = 'up';
          trendValue = (sentiment - 50) / 10; // Convert to percentage change
        } else if (sentiment < 40) {
          trend = 'down';
          trendValue = (sentiment - 50) / 10;
        }
      }
      
      return {
        sector: ranking.sector,
        sentiment: Math.round(sentiment),
        stocksAnalyzed: ranking.stock_count || 0,
        trend,
        trendValue: Math.round(trendValue * 10) / 10, // Round to 1 decimal
      };
    });
  }, [report]);
  
  const getSentimentColor = (sentiment: number) => {
    if (sentiment >= 70) return 'bg-emerald-500';
    if (sentiment >= 60) return 'bg-green-500';
    if (sentiment >= 50) return 'bg-yellow-500';
    if (sentiment >= 40) return 'bg-orange-500';
    return 'bg-red-500';
  };

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up':
        return <TrendingUp className="h-4 w-4 text-emerald-600" />;
      case 'down':
        return <TrendingDown className="h-4 w-4 text-red-600" />;
      default:
        return <Minus className="h-4 w-4 text-slate-400" />;
    }
  };
  
  if (isLoading) {
    return (
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Sector Performance</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-500">Loading sectors...</p>
        </CardContent>
      </Card>
    );
  }
  
  if (!sectors || sectors.length === 0) {
    return (
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Sector Performance</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-500">
            No sector data available. Run an analysis to generate sector performance.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="border-purple-200/50">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Sector Performance</span>
          <div className="flex items-center gap-2">
            {runNumber && (
              <Badge variant="outline" className="text-xs text-slate-600">
                Run #{runNumber}
              </Badge>
            )}
            <Badge variant="outline" className="text-purple-700">
              Live
            </Badge>
          </div>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {sectors.map((sector) => (
            <Button
              key={sector.sector}
              variant="ghost"
              className="h-auto w-full justify-start p-0 hover:bg-transparent"
              onClick={() => onSectorClick(sector.sector)}
            >
              <div className="w-full space-y-2 rounded-lg border border-slate-200 p-3 transition-all hover:border-purple-300 hover:shadow-sm">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <span className="text-sm text-slate-900">{sector.sector}</span>
                    <Badge variant="outline" className="text-xs">
                      {sector.stocksAnalyzed} stocks
                    </Badge>
                  </div>
                  
                  <div className="flex items-center gap-3">
                    <span className={`text-sm ${sector.trend === 'up' ? 'text-emerald-600' : sector.trend === 'down' ? 'text-red-600' : 'text-slate-600'}`}>
                      {sector.trendValue > 0 ? '+' : ''}{sector.trendValue}%
                    </span>
                    {getTrendIcon(sector.trend)}
                  </div>
                </div>

                {/* Sentiment Bar */}
                <div className="flex items-center gap-3">
                  <div className="flex-1">
                    <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
                      <div
                        className={`h-full transition-all ${getSentimentColor(sector.sentiment)}`}
                        style={{ width: `${sector.sentiment}%` }}
                      />
                    </div>
                  </div>
                  <span className="text-sm text-slate-600">{sector.sentiment}</span>
                </div>
              </div>
            </Button>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
