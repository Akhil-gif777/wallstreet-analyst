import { ArrowLeft, TrendingUp, Loader2 } from 'lucide-react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';
import { useSectorDetailed, useSectorCorrelations } from '../hooks/useMarketData';

interface SectorDetailViewProps {
  sector: string;
  onBack: () => void;
  runNumber: number;
  lastUpdate: string;
}

export function SectorDetailView({ sector, onBack, runNumber, lastUpdate }: SectorDetailViewProps) {
  // Fetch sector detailed data
  const { data: sectorData, isLoading: isLoadingSector, error: sectorError } = useSectorDetailed(sector);

  // Fetch sector correlations
  const { data: correlationsData, isLoading: isLoadingCorrelations, error: correlationsError } = useSectorCorrelations(sector);

  // Handle loading state
  if (isLoadingSector || isLoadingCorrelations) {
    return (
      <div className="flex h-96 items-center justify-center">
        <div className="text-center">
          <Loader2 className="mx-auto h-12 w-12 animate-spin text-purple-600" />
          <p className="mt-4 text-slate-600">Loading sector details...</p>
        </div>
      </div>
    );
  }

  // Handle error state
  if (sectorError || correlationsError) {
    return (
      <div className="space-y-6">
        <Button variant="ghost" onClick={onBack} className="mb-4">
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Dashboard
        </Button>
        <Card className="border-red-200 bg-red-50">
          <CardContent className="pt-6">
            <p className="text-red-900">
              Error loading sector details: {(sectorError as Error)?.message || (correlationsError as Error)?.message}
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Handle case where no data is available
  if (!sectorData || !sector) {
    return (
      <div className="space-y-6">
        <Button variant="ghost" onClick={onBack} className="mb-4">
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Dashboard
        </Button>
        <Card>
          <CardContent className="pt-6">
            <p className="text-slate-600">No data available for this sector.</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Extract data from API responses (multiply by 100 for 0-1 scale values)
  const topStocks = sectorData.top_stocks || [];
  const sectorThemes = sectorData.sector_themes || [];
  const correlations = correlationsData?.correlations || [];
  const aggregateSentiment = Math.round(sectorData.sentiment * 100);
  const avgConfidence = Math.round(sectorData.avg_confidence * 100);
  const bullishFactors = sectorData.bullish_factors || [];
  const riskFactors = sectorData.risk_factors || [];
  const keyMetrics = sectorData.key_metrics || {
    pe_ratio: 0,
    revenue_growth: 0,
    margin_trend: 0,
    rd_spend: 0,
  };
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <Button variant="ghost" onClick={onBack} className="mb-4">
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Dashboard
        </Button>

        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-4xl text-slate-900">{sector}</h1>
              <Badge variant="outline" className="text-slate-600">
                Run #{runNumber}
              </Badge>
            </div>
            <p className="mt-1 text-slate-600">
              Sector Analysis & Performance • Data from analysis {lastUpdate}
            </p>
          </div>

          <div className="text-right">
            <p className="text-xs text-slate-500">Aggregate Sentiment</p>
            <p className="text-3xl text-emerald-600">{aggregateSentiment}</p>
          </div>
        </div>
      </div>

      {/* Overview Cards */}
      <div className="grid grid-cols-1 gap-6 md:grid-cols-4">
        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Stocks Analyzed</p>
            <p className="mt-2 text-3xl text-slate-900">{sectorData.stocks_analyzed}</p>
            <p className="mt-1 text-xs text-slate-500">In this analysis</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Market Cap Weighted</p>
            <p className="mt-2 text-3xl text-slate-900">{Math.round(sectorData.market_cap_weighted * 100)}</p>
            <p className="mt-1 text-xs text-slate-500">Weighted sentiment</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Articles Processed</p>
            <p className="mt-2 text-3xl text-slate-900">{sectorData.articles_processed}</p>
            <p className="mt-1 text-xs text-blue-600">News analyzed</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Avg Confidence</p>
            <p className="mt-2 text-3xl text-slate-900">{avgConfidence}%</p>
            <p className="mt-1 text-xs text-emerald-600">{avgConfidence >= 70 ? 'High reliability' : avgConfidence >= 50 ? 'Medium reliability' : 'Low reliability'}</p>
          </CardContent>
        </Card>
      </div>

      {/* Top Performing Stocks */}
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Top Performing Stocks</CardTitle>
        </CardHeader>
        <CardContent>
          {topStocks.length === 0 ? (
            <p className="text-center text-slate-600">No stock data available.</p>
          ) : (
            <div className="space-y-3">
              {topStocks.map((stock, index) => (
                <div
                  key={stock.ticker}
                  className="flex items-center justify-between rounded-lg border border-slate-200 p-4 transition-all hover:border-purple-300 hover:shadow-sm"
                >
                  <div className="flex items-center gap-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-purple-100 text-lg text-purple-700">
                      #{index + 1}
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-lg text-slate-900">{stock.ticker}</span>
                        <span className="text-sm text-slate-600">{stock.company}</span>
                      </div>
                      <p className="text-xs text-slate-500">Market Cap: ${stock.marketCap.toFixed(2)}T</p>
                    </div>
                  </div>

                  <div className="flex items-center gap-6">
                    <div className="text-right">
                      <p className="text-xs text-slate-500">Sentiment</p>
                      <Badge className={Math.round(stock.sentiment * 100) >= 70 ? 'bg-emerald-500 hover:bg-emerald-600' : 'bg-yellow-500 hover:bg-yellow-600'}>
                        {Math.round(stock.sentiment * 100)}
                      </Badge>
                    </div>

                    <div className="text-right">
                      <p className="text-xs text-slate-500">Change</p>
                      <p className={`text-lg ${stock.change >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                        {stock.change >= 0 ? '+' : ''}{stock.change.toFixed(1)}%
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Charts Row */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Sector Themes */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle>Dominant Sector Themes</CardTitle>
          </CardHeader>
          <CardContent>
            {sectorThemes.length === 0 ? (
              <p className="text-center text-slate-600">No theme data available.</p>
            ) : (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={sectorThemes} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" stroke="#64748b" />
                  <YAxis dataKey="theme" type="category" width={140} stroke="#64748b" />
                  <Tooltip />
                  <Bar dataKey="mentions" fill="#8b5cf6" />
                </BarChart>
              </ResponsiveContainer>
            )}
          </CardContent>
        </Card>

        {/* Cross-Sector Correlation */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle>Cross-Sector Correlations</CardTitle>
          </CardHeader>
          <CardContent>
            {correlations.length === 0 ? (
              <p className="text-center text-slate-600">No correlation data available.</p>
            ) : (
              <ResponsiveContainer width="100%" height={300}>
                <RadarChart data={correlations}>
                  <PolarGrid stroke="#e2e8f0" />
                  <PolarAngleAxis dataKey="sector" stroke="#64748b" />
                  <PolarRadiusAxis stroke="#64748b" />
                  <Radar name="Correlation" dataKey="correlation" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.6} />
                </RadarChart>
              </ResponsiveContainer>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Sector Insights */}
      <Card className="border-purple-200/50 bg-gradient-to-br from-purple-50/50 to-blue-50/50">
        <CardHeader>
          <CardTitle>AI Sector Analysis</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {bullishFactors.length > 0 && (
              <div>
                <div className="mb-2 flex items-center gap-2">
                  <TrendingUp className="h-5 w-5 text-emerald-600" />
                  <h4 className="text-slate-900">Bullish Factors</h4>
                </div>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-700">
                  {bullishFactors.map((factor, index) => (
                    <li key={index}>{factor}</li>
                  ))}
                </ul>
              </div>
            )}

            {riskFactors.length > 0 && (
              <div>
                <div className="mb-2 flex items-center gap-2">
                  <TrendingUp className="h-5 w-5 rotate-180 text-red-600" />
                  <h4 className="text-slate-900">Risk Factors</h4>
                </div>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-700">
                  {riskFactors.map((factor, index) => (
                    <li key={index}>{factor}</li>
                  ))}
                </ul>
              </div>
            )}

            {bullishFactors.length === 0 && riskFactors.length === 0 && (
              <p className="text-center text-slate-600">No analysis factors available.</p>
            )}

            <div>
              <h4 className="mb-2 text-slate-900">Key Metrics to Monitor</h4>
              <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
                <div className="rounded-lg border border-purple-200 bg-white p-3">
                  <p className="text-xs text-slate-500">P/E Ratio</p>
                  <p className="mt-1 text-xl text-slate-900">{keyMetrics.pe_ratio.toFixed(1)}x</p>
                </div>
                <div className="rounded-lg border border-purple-200 bg-white p-3">
                  <p className="text-xs text-slate-500">Revenue Growth</p>
                  <p className={`mt-1 text-xl ${keyMetrics.revenue_growth >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                    {keyMetrics.revenue_growth >= 0 ? '+' : ''}{keyMetrics.revenue_growth.toFixed(1)}%
                  </p>
                </div>
                <div className="rounded-lg border border-purple-200 bg-white p-3">
                  <p className="text-xs text-slate-500">Margin Trend</p>
                  <p className={`mt-1 text-xl ${keyMetrics.margin_trend >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                    {keyMetrics.margin_trend >= 0 ? '+' : ''}{keyMetrics.margin_trend.toFixed(1)}%
                  </p>
                </div>
                <div className="rounded-lg border border-purple-200 bg-white p-3">
                  <p className="text-xs text-slate-500">R&D Spend</p>
                  <p className="mt-1 text-xl text-slate-900">{keyMetrics.rd_spend.toFixed(1)}%</p>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
