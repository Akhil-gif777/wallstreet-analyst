import { useMemo } from 'react';
import { Play, RefreshCw } from 'lucide-react';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Progress } from './ui/progress';
import { Badge } from './ui/badge';
import { useLatestReport } from '../hooks/useMarketData';

interface MarketOverviewProps {
  isRunning: boolean;
  onRunAnalysis: () => void;
  lastUpdate: string;
  runNumber: number;
}

export function MarketOverview({ isRunning, onRunAnalysis, lastUpdate, runNumber }: MarketOverviewProps) {
  // Fetch real data from API
  const { report, isLoading } = useLatestReport();
  
  // Extract data from report
  const marketRegime = useMemo(() => {
    if (!report?.market_regime) return 'RISK_ON';
    // Convert backend format (risk_on) to display format (RISK_ON)
    return report.market_regime.toUpperCase().replace('_', ' ');
  }, [report]);
  
  const marketBreadth = useMemo(() => {
    const value = report?.market_breadth || 0;
    // transformMarketReport converts 0-1 to 0-100, so if value > 1 it's already converted
    // If value <= 1, it's still in 0-1 scale and needs conversion (shouldn't happen but be safe)
    if (value > 1) {
      // Already converted to 0-100, just clamp and round
      return Math.min(100, Math.max(0, Math.round(value)));
    } else {
      // Still in 0-1 scale, convert to 0-100 (shouldn't happen if transform works)
      return Math.min(100, Math.max(0, Math.round(value * 100)));
    }
  }, [report]);
  
  const avgConfidence = useMemo(() => {
    if (!report?.top_stock_insights?.length) return 0;
    const sum = report.top_stock_insights.reduce((acc, insight) => {
      // transformStockInsight already converts confidence to 0-100 in utils.ts
      const conf = insight.confidence || insight.final_confidence || 0;
      // Use value directly (already in 0-100 scale)
      return acc + Math.min(100, Math.max(0, conf));
    }, 0);
    return Math.round(sum / report.top_stock_insights.length);
  }, [report]);

  // Check if we have any report data
  const hasData = report && runNumber > 0;

  return (
    <Card className="overflow-hidden border-purple-200/50 bg-gradient-to-br from-white to-purple-50/30">
      <div className="p-6">
        <div className="grid grid-cols-1 gap-6 md:grid-cols-5">
          {/* Market Regime */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">Market Regime</p>
            <div className="flex items-center gap-2">
              {hasData ? (
                <>
                  {marketRegime.includes('RISK_ON') || marketRegime.includes('RISK ON') ? (
                    <Badge className="bg-emerald-500 text-white hover:bg-emerald-600">
                      RISK ON
                    </Badge>
                  ) : (
                    <Badge className="bg-red-500 text-white hover:bg-red-600">
                      RISK OFF
                    </Badge>
                  )}
                  <div className={`h-2 w-2 rounded-full ${marketRegime.includes('RISK_ON') || marketRegime.includes('RISK ON') ? 'bg-emerald-500' : 'bg-red-500'} ${isRunning ? 'animate-pulse' : ''}`} />
                </>
              ) : (
                <p className="text-sm text-slate-500">No data</p>
              )}
            </div>
          </div>

          {/* Market Breadth */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">Market Breadth</p>
            <div className="space-y-1">
              {hasData ? (
                <>
                  <p className="text-2xl text-slate-900">{marketBreadth}%</p>
                  <Progress value={marketBreadth} className="h-2" />
                </>
              ) : (
                <p className="text-sm text-slate-500">No data</p>
              )}
            </div>
          </div>

          {/* AI Confidence */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">AI Confidence</p>
            <div className="space-y-1">
              {hasData ? (
                <>
                  <p className="text-2xl text-slate-900">{avgConfidence}%</p>
                  <Progress value={avgConfidence} className="h-2" />
                </>
              ) : (
                <p className="text-sm text-slate-500">No data</p>
              )}
            </div>
          </div>

          {/* Analysis Status */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">Last Analysis</p>
            <div className="space-y-1">
              {hasData || isRunning ? (
                <>
                  <p className="text-slate-900">{lastUpdate}</p>
                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className={isRunning ? 'border-purple-500 text-purple-700' : 'border-green-500 text-green-700'}>
                      {isRunning ? (
                        <>
                          <RefreshCw className="mr-1 h-3 w-3 animate-spin" />
                          Running
                        </>
                      ) : (
                        'Completed'
                      )}
                    </Badge>
                    {!isRunning && runNumber > 0 && (
                      <Badge variant="outline" className="text-xs">
                        Run #{runNumber}
                      </Badge>
                    )}
                  </div>
                </>
              ) : (
                <p className="text-sm text-slate-500">Not run yet</p>
              )}
            </div>
          </div>

          {/* Action Button */}
          <div className="flex items-end">
            <Button 
              className="w-full bg-gradient-to-r from-purple-600 to-blue-600 text-white hover:from-purple-700 hover:to-blue-700"
              onClick={onRunAnalysis}
              disabled={isRunning}
            >
              {isRunning ? (
                <>
                  <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Play className="mr-2 h-4 w-4" />
                  Run New Analysis
                </>
              )}
            </Button>
          </div>
        </div>
      </div>
    </Card>
  );
}
