/**
 * MarketOverview Component - WITH REAL API DATA
 * 
 * This is an example of the updated component using real backend data.
 * Replace the original MarketOverview.tsx with this once backend is running.
 */

import { Play, RefreshCw, AlertCircle } from 'lucide-react';
import { Button } from './ui/button';
import { Card } from './ui/card';
import { Progress } from './ui/progress';
import { Badge } from './ui/badge';
import { Alert, AlertDescription } from './ui/alert';
import { useLatestReport, useRunAnalysis, useAnalysisStatus } from '../hooks/useMarketData';
import { getMarketRegimeLabel, formatRelativeTime } from '../api/utils';

export function MarketOverviewWithData() {
  // Fetch latest report data
  const { report, isLoading: reportLoading, error: reportError } = useLatestReport();
  
  // Analysis status (auto-polls when running)
  const { status, isRunning } = useAnalysisStatus();
  
  // Mutation to run analysis
  const runAnalysisMutation = useRunAnalysis();

  const handleRunAnalysis = () => {
    runAnalysisMutation.mutate();
  };

  // Loading state
  if (reportLoading) {
    return (
      <Card className="overflow-hidden border-purple-200/50 bg-gradient-to-br from-white to-purple-50/30">
        <div className="p-6">
          <div className="space-y-4">
            <div className="h-8 w-48 animate-pulse rounded bg-slate-200" />
            <div className="grid grid-cols-1 gap-6 md:grid-cols-5">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="space-y-2">
                  <div className="h-4 w-24 animate-pulse rounded bg-slate-200" />
                  <div className="h-8 w-32 animate-pulse rounded bg-slate-200" />
                </div>
              ))}
            </div>
          </div>
        </div>
      </Card>
    );
  }

  // Error state
  if (reportError) {
    return (
      <Card className="overflow-hidden border-red-200 bg-red-50">
        <div className="p-6">
          <Alert variant="destructive">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>
              Failed to load market data. Please ensure the backend is running on http://localhost:8000
              <Button 
                variant="outline" 
                size="sm" 
                className="ml-4"
                onClick={() => window.location.reload()}
              >
                Retry
              </Button>
            </AlertDescription>
          </Alert>
        </div>
      </Card>
    );
  }

  // Extract data from report
  const marketRegime = report?.market_regime || 'unknown';
  const marketBreadth = report?.market_breadth || 0; // Already converted to 0-100
  const reportDate = report?.report_date || new Date().toISOString();
  const lastUpdate = formatRelativeTime(reportDate);
  
  // Calculate average confidence from top insights
  const avgConfidence = report?.top_stock_insights?.length
    ? Math.round(
        report.top_stock_insights.reduce((sum, insight) => sum + insight.confidence, 0) / 
        report.top_stock_insights.length
      )
    : 0;

  return (
    <Card className="overflow-hidden border-purple-200/50 bg-gradient-to-br from-white to-purple-50/30">
      <div className="p-6">
        <div className="grid grid-cols-1 gap-6 md:grid-cols-5">
          {/* Market Regime */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">Market Regime</p>
            <div className="flex items-center gap-2">
              {marketRegime === 'risk_on' ? (
                <Badge className="bg-emerald-500 text-white hover:bg-emerald-600">
                  RISK ON
                </Badge>
              ) : marketRegime === 'risk_off' ? (
                <Badge className="bg-red-500 text-white hover:bg-red-600">
                  RISK OFF
                </Badge>
              ) : (
                <Badge className="bg-slate-500 text-white hover:bg-slate-600">
                  UNKNOWN
                </Badge>
              )}
              <div 
                className={`h-2 w-2 rounded-full ${
                  marketRegime === 'risk_on' ? 'bg-emerald-500' : 'bg-red-500'
                } ${isRunning ? 'animate-pulse' : ''}`} 
              />
            </div>
          </div>

          {/* Market Breadth */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">Market Breadth</p>
            <div className="space-y-1">
              <p className="text-2xl text-slate-900">{marketBreadth}%</p>
              <Progress value={marketBreadth} className="h-2" />
            </div>
          </div>

          {/* AI Confidence */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">AI Confidence</p>
            <div className="space-y-1">
              <p className="text-2xl text-slate-900">{avgConfidence}%</p>
              <Progress value={avgConfidence} className="h-2" />
            </div>
          </div>

          {/* Analysis Status */}
          <div className="space-y-2">
            <p className="text-sm text-slate-600">Last Analysis</p>
            <div className="space-y-1">
              <p className="text-slate-900">{lastUpdate}</p>
              <div className="flex items-center gap-2">
                <Badge 
                  variant="outline" 
                  className={
                    isRunning 
                      ? 'border-purple-500 text-purple-700' 
                      : 'border-green-500 text-green-700'
                  }
                >
                  {isRunning ? (
                    <>
                      <RefreshCw className="mr-1 h-3 w-3 animate-spin" />
                      Running
                    </>
                  ) : (
                    'Completed'
                  )}
                </Badge>
                {report?.report_id && (
                  <Badge variant="outline" className="text-xs">
                    {report.report_id.split('_')[1] || 'Latest'}
                  </Badge>
                )}
              </div>
            </div>
          </div>

          {/* Action Button */}
          <div className="flex items-end">
            <Button 
              className="w-full bg-gradient-to-r from-purple-600 to-blue-600 text-white hover:from-purple-700 hover:to-blue-700"
              onClick={handleRunAnalysis}
              disabled={isRunning || runAnalysisMutation.isPending}
            >
              {isRunning || runAnalysisMutation.isPending ? (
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

        {/* Show metadata if available */}
        {report?.metadata && (
          <div className="mt-4 flex items-center gap-6 text-xs text-slate-500">
            <span>📰 {report.metadata.articles_processed} articles processed</span>
            <span>💡 {report.metadata.total_insights} insights generated</span>
            {report.metadata.analysis_duration_seconds && (
              <span>⏱️ {Math.round(report.metadata.analysis_duration_seconds / 60)} min analysis time</span>
            )}
          </div>
        )}
      </div>
    </Card>
  );
}

