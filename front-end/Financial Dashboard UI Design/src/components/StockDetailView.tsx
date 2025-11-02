import { ArrowLeft, TrendingUp, ExternalLink, Clock, Star, Loader2 } from 'lucide-react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { useStockDetailed, useStockPriceHistory, useRelatedStocks } from '../hooks/useMarketData';

interface StockDetailViewProps {
  ticker: string;
  onBack: () => void;
  runNumber: number;
  lastUpdate: string;
}

export function StockDetailView({ ticker, onBack, runNumber, lastUpdate }: StockDetailViewProps) {
  // Fetch data from API hooks
  const { data: stockData, isLoading: isLoadingStock, error: stockError } = useStockDetailed(ticker);
  const { data: priceHistoryData, isLoading: isLoadingPrice, error: priceError } = useStockPriceHistory(ticker, 30);
  const { data: relatedData, isLoading: isLoadingRelated, error: relatedError } = useRelatedStocks(ticker, 4);

  // Check if ticker is set
  if (!ticker) {
    return (
      <div className="flex h-96 items-center justify-center">
        <div className="text-center">
          <p className="text-slate-600">No stock selected</p>
          <Button variant="ghost" onClick={onBack} className="mt-4">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Dashboard
          </Button>
        </div>
      </div>
    );
  }

  // Loading state
  const isLoading = isLoadingStock || isLoadingPrice || isLoadingRelated;
  if (isLoading) {
    return (
      <div className="flex h-96 items-center justify-center">
        <div className="text-center">
          <Loader2 className="mx-auto h-8 w-8 animate-spin text-purple-600" />
          <p className="mt-4 text-slate-600">Loading stock details...</p>
        </div>
      </div>
    );
  }

  // Error state
  const error = stockError || priceError || relatedError;
  if (error) {
    return (
      <div className="flex h-96 items-center justify-center">
        <div className="text-center">
          <p className="text-red-600">Error loading stock data</p>
          <p className="mt-2 text-sm text-slate-600">{(error as Error).message}</p>
          <Button variant="ghost" onClick={onBack} className="mt-4">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Dashboard
          </Button>
        </div>
      </div>
    );
  }

  // No data state
  if (!stockData) {
    return (
      <div className="flex h-96 items-center justify-center">
        <div className="text-center">
          <p className="text-slate-600">No data available for {ticker}</p>
          <Button variant="ghost" onClick={onBack} className="mt-4">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Dashboard
          </Button>
        </div>
      </div>
    );
  }

  // Extract data from API responses
  const stockInfo = {
    ticker: stockData.ticker,
    company: stockData.company_name,
    price: stockData.current_price,
    change: stockData.price_change,
    changePercent: stockData.price_change_percent,
    sector: stockData.sector,
  };

  const priceData = priceHistoryData?.data || [];
  const catalysts = stockData.catalysts || [];
  const relatedStocks = relatedData?.related_stocks || [];
  const aiAnalysis = stockData.ai_analysis;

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
              <h1 className="text-4xl text-slate-900">{stockInfo.ticker}</h1>
              <Badge variant="outline">{stockInfo.sector}</Badge>
              <Badge variant="outline" className="text-slate-600">
                Run #{runNumber}
              </Badge>
            </div>
            <p className="mt-1 text-slate-600">
              {stockInfo.company} • Data from analysis {lastUpdate}
            </p>
          </div>

          <div className="text-right">
            <p className="text-3xl text-slate-900">${stockInfo.price}</p>
            <p className="text-emerald-600">
              +${stockInfo.change} (+{stockInfo.changePercent}%)
            </p>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Price Chart */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle>Price Movement</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={priceData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="date" stroke="#64748b" />
                <YAxis stroke="#64748b" />
                <Tooltip />
                <Line type="monotone" dataKey="price" stroke="#8b5cf6" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Sentiment Chart */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle>Sentiment Over Time</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={priceData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="date" stroke="#64748b" />
                <YAxis stroke="#64748b" />
                <Tooltip />
                <Line type="monotone" dataKey="sentiment" stroke="#10b981" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Catalyst Timeline */}
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Catalyst Timeline</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {catalysts.map((catalyst, index) => (
              <div key={index}>
                <div className="flex gap-4">
                  <div className="flex flex-col items-center">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-purple-100">
                      <TrendingUp className="h-5 w-5 text-purple-600" />
                    </div>
                    {index < catalysts.length - 1 && (
                      <div className="w-0.5 flex-1 bg-purple-200" style={{ minHeight: '60px' }} />
                    )}
                  </div>

                  <div className="flex-1 pb-8">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <h4 className="text-slate-900">{catalyst.title}</h4>
                          <Badge className="bg-emerald-500 hover:bg-emerald-600">
                            {catalyst.sentiment}
                          </Badge>
                        </div>
                        <div className="mt-1 flex items-center gap-2 text-xs text-slate-500">
                          <Clock className="h-3 w-3" />
                          {catalyst.date}
                        </div>
                      </div>
                    </div>

                    <p className="mt-2 text-sm text-slate-700">{catalyst.summary}</p>

                    <div className="mt-2 flex items-center gap-3">
                      <Badge variant="outline" className="text-xs">
                        {catalyst.source}
                      </Badge>
                      <div className="flex gap-0.5">
                        {[...Array(catalyst.credibility)].map((_, i) => (
                          <Star key={i} className="h-3 w-3 fill-yellow-400 text-yellow-400" />
                        ))}
                      </div>
                      <Button variant="ghost" size="sm" className="h-6 text-xs">
                        <ExternalLink className="mr-1 h-3 w-3" />
                        View Source
                      </Button>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Related Stocks */}
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Related Stocks in {stockInfo.sector}</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-4">
            {relatedStocks.map((stock) => (
              <div
                key={stock.ticker}
                className="rounded-lg border border-slate-200 p-4 transition-all hover:border-purple-300 hover:shadow-md"
              >
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-lg text-slate-900">{stock.ticker}</p>
                    <p className="text-xs text-slate-500">{stock.sector}</p>
                  </div>
                  <Badge variant="outline" className="text-xs">
                    {(stock.correlation * 100).toFixed(0)}%
                  </Badge>
                </div>
                <p className="mt-2 text-xs text-slate-600">Correlation</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* AI Analysis */}
      {aiAnalysis && (
        <Card className="border-purple-200/50 bg-gradient-to-br from-purple-50/50 to-blue-50/50">
          <CardHeader>
            <CardTitle>AI-Generated Analysis</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div>
                <h4 className="mb-2 text-slate-900">Investment Thesis</h4>
                <p className="text-sm text-slate-700">
                  {aiAnalysis.investment_thesis}
                </p>
              </div>

              <Separator />

              <div>
                <h4 className="mb-2 text-slate-900">Key Risks</h4>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-700">
                  {aiAnalysis.key_risks.map((risk, index) => (
                    <li key={index}>{risk}</li>
                  ))}
                </ul>
              </div>

              <Separator />

              <div>
                <h4 className="mb-2 text-slate-900">Catalysts to Watch</h4>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-700">
                  {aiAnalysis.catalysts_to_watch.map((catalyst, index) => (
                    <li key={index}>{catalyst}</li>
                  ))}
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
