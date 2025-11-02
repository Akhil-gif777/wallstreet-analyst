import { TrendingUp, TrendingDown, Minus, Building2, ArrowRight, Loader2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import { Progress } from './ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, PieChart, Pie } from 'recharts';
import { useAllSectors } from '../hooks/useMarketData';

interface Sector {
  name: string;
  sentiment: number;
  stocksAnalyzed: number;
  trend: 'up' | 'down' | 'neutral';
  trendValue: number;
  marketCap: number;
  avgChange: number;
  topStocks: string[];
  keyThemes: string[];
}


interface SectorsViewProps {
  onSectorClick: (sector: string) => void;
  runNumber: number;
  lastUpdate: string;
}

export function SectorsView({ onSectorClick, runNumber, lastUpdate }: SectorsViewProps) {
  // Fetch sectors from API
  const { data: apiData, isLoading, error } = useAllSectors();

  // Transform API data to component format
  const allSectors: Sector[] = apiData?.sectors || [];

  const getSentimentColor = (sentiment: number) => {
    if (sentiment >= 70) return '#10b981';
    if (sentiment >= 60) return '#22c55e';
    if (sentiment >= 50) return '#eab308';
    if (sentiment >= 40) return '#f97316';
    return '#ef4444';
  };

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up':
        return <TrendingUp className="h-5 w-5 text-emerald-600" />;
      case 'down':
        return <TrendingDown className="h-5 w-5 text-red-600" />;
      default:
        return <Minus className="h-5 w-5 text-slate-400" />;
    }
  };

  const chartData = allSectors.map(sector => ({
    name: sector.name.length > 15 ? sector.name.substring(0, 15) + '...' : sector.name,
    sentiment: sector.sentiment
  }));

  const pieData = allSectors.map(sector => ({
    name: sector.name,
    value: sector.marketCap
  }));

  // Show loading state
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-center">
          <Loader2 className="mx-auto h-12 w-12 animate-spin text-purple-600" />
          <p className="mt-4 text-lg text-slate-600">Loading sectors...</p>
        </div>
      </div>
    );
  }

  // Show error state
  if (error) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-8 text-center">
        <p className="text-lg text-red-900">Failed to load sectors</p>
        <p className="mt-2 text-sm text-red-700">Please try again later</p>
      </div>
    );
  }

  // Show empty state
  if (allSectors.length === 0) {
    return (
      <div className="rounded-lg border border-slate-200 bg-slate-50 p-8 text-center">
        <p className="text-lg font-semibold text-slate-900">Analysis completed but no insights found</p>
        <p className="mt-2 text-sm text-slate-600">
          The latest analysis run did not generate any sector insights.
          <br />
          This may be due to limited article coverage or lack of valid data.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-3xl text-slate-900">Market Sectors</h1>
            <Badge variant="outline" className="text-slate-600">
              Run #{runNumber}
            </Badge>
          </div>
          <p className="text-slate-600">
            Comprehensive sector analysis and performance metrics • Updated {lastUpdate}
          </p>
        </div>
        <Badge variant="outline" className="text-purple-700">
          {allSectors.length} Sectors
        </Badge>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Leading Sector</p>
            <p className="mt-2 text-xl text-slate-900">
              {allSectors.length > 0 ? [...allSectors].sort((a, b) => b.sentiment - a.sentiment)[0].name : 'N/A'}
            </p>
            <p className="mt-1 text-xs text-emerald-600">
              Sentiment: {allSectors.length > 0 ? [...allSectors].sort((a, b) => b.sentiment - a.sentiment)[0].sentiment : 0}
            </p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Total Market Cap</p>
            <p className="mt-2 text-xl text-slate-900">
              ${allSectors.reduce((sum, s) => sum + s.marketCap, 0).toFixed(0)}B
            </p>
            <p className="mt-1 text-xs text-slate-500">Across all sectors</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Positive Sectors</p>
            <p className="mt-2 text-xl text-emerald-600">
              {allSectors.filter(s => s.trend === 'up').length}
            </p>
            <p className="mt-1 text-xs text-slate-500">Upward trend</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Stocks Analyzed</p>
            <p className="mt-2 text-xl text-slate-900">
              {allSectors.reduce((sum, s) => sum + s.stocksAnalyzed, 0)}
            </p>
            <p className="mt-1 text-xs text-slate-500">Total coverage</p>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle>Sector Sentiment Comparison</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" stroke="#64748b" angle={-45} textAnchor="end" height={100} />
                <YAxis stroke="#64748b" />
                <Tooltip />
                <Bar dataKey="sentiment" radius={[8, 8, 0, 0]}>
                  {chartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={getSentimentColor(entry.sentiment)} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle>Market Cap Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={120}
                  fill="#8b5cf6"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={getSentimentColor(allSectors[index].sentiment)} />
                  ))}
                </Pie>
                <Tooltip formatter={(value: number) => `$${value}B`} />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Sector Cards */}
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>All Sectors</CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="grid">
            <TabsList>
              <TabsTrigger value="grid">Grid View</TabsTrigger>
              <TabsTrigger value="list">List View</TabsTrigger>
            </TabsList>

            <TabsContent value="grid" className="mt-4">
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                {allSectors.map((sector) => (
                  <Card
                    key={sector.name}
                    className="cursor-pointer border-slate-200 transition-all hover:border-purple-300 hover:shadow-lg"
                    onClick={() => onSectorClick(sector.name)}
                  >
                    <CardContent className="pt-6">
                      <div className="space-y-4">
                        {/* Header */}
                        <div className="flex items-start justify-between">
                          <div className="flex items-center gap-2">
                            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-purple-100">
                              <Building2 className="h-5 w-5 text-purple-600" />
                            </div>
                            <div>
                              <h3 className="text-lg text-slate-900">{sector.name}</h3>
                              <p className="text-xs text-slate-500">{sector.stocksAnalyzed} stocks</p>
                            </div>
                          </div>
                          {getTrendIcon(sector.trend)}
                        </div>

                        {/* Sentiment Score */}
                        <div className="space-y-2">
                          <div className="flex items-center justify-between">
                            <span className="text-sm text-slate-600">Sentiment</span>
                            <span className="text-lg" style={{ color: getSentimentColor(sector.sentiment) }}>
                              {sector.sentiment}
                            </span>
                          </div>
                          <Progress value={sector.sentiment} className="h-2" />
                        </div>

                        {/* Metrics */}
                        <div className="grid grid-cols-2 gap-3 text-sm">
                          <div>
                            <p className="text-xs text-slate-500">Trend</p>
                            <p className={`${sector.trendValue >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                              {sector.trendValue >= 0 ? '+' : ''}{sector.trendValue}%
                            </p>
                          </div>
                          <div>
                            <p className="text-xs text-slate-500">Market Cap</p>
                            <p className="text-slate-900">${sector.marketCap}B</p>
                          </div>
                        </div>

                        {/* Top Stocks */}
                        <div>
                          <p className="mb-2 text-xs text-slate-500">Top Stocks</p>
                          <div className="flex flex-wrap gap-1">
                            {sector.topStocks.slice(0, 4).map((stock) => (
                              <Badge key={stock} variant="outline" className="text-xs">
                                {stock}
                              </Badge>
                            ))}
                            {sector.topStocks.length > 4 && (
                              <Badge variant="outline" className="text-xs">
                                +{sector.topStocks.length - 4}
                              </Badge>
                            )}
                          </div>
                        </div>

                        {/* View Details Button */}
                        <Button variant="ghost" size="sm" className="w-full">
                          View Details
                          <ArrowRight className="ml-2 h-4 w-4" />
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>

            <TabsContent value="list" className="mt-4">
              <div className="space-y-3">
                {allSectors.map((sector) => (
                  <div
                    key={sector.name}
                    className="cursor-pointer rounded-lg border border-slate-200 p-4 transition-all hover:border-purple-300 hover:shadow-md"
                    onClick={() => onSectorClick(sector.name)}
                  >
                    <div className="flex items-center gap-4">
                      {/* Icon */}
                      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-purple-100">
                        <Building2 className="h-6 w-6 text-purple-600" />
                      </div>

                      {/* Info */}
                      <div className="flex-1 space-y-2">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <h3 className="text-lg text-slate-900">{sector.name}</h3>
                            <Badge variant="outline">{sector.stocksAnalyzed} stocks</Badge>
                          </div>
                          <div className="flex items-center gap-3">
                            <span className={`text-sm ${sector.trendValue >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                              {sector.trendValue >= 0 ? '+' : ''}{sector.trendValue}%
                            </span>
                            {getTrendIcon(sector.trend)}
                          </div>
                        </div>

                        {/* Sentiment Bar */}
                        <div className="flex items-center gap-3">
                          <div className="flex-1">
                            <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
                              <div
                                className="h-full transition-all"
                                style={{
                                  width: `${sector.sentiment}%`,
                                  backgroundColor: getSentimentColor(sector.sentiment)
                                }}
                              />
                            </div>
                          </div>
                          <span className="text-sm" style={{ color: getSentimentColor(sector.sentiment) }}>
                            {sector.sentiment}
                          </span>
                        </div>

                        {/* Bottom Row */}
                        <div className="flex items-center justify-between">
                          <div className="flex gap-4 text-sm">
                            <span className="text-slate-600">Cap: ${sector.marketCap}B</span>
                            <span className="text-slate-600">
                              Avg Change: <span className={sector.avgChange >= 0 ? 'text-emerald-600' : 'text-red-600'}>
                                {sector.avgChange >= 0 ? '+' : ''}{sector.avgChange}%
                              </span>
                            </span>
                          </div>
                          <div className="flex flex-wrap gap-1">
                            {sector.topStocks.slice(0, 5).map((stock) => (
                              <Badge key={stock} variant="outline" className="text-xs">
                                {stock}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
}
