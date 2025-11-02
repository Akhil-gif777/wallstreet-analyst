import { useState, useMemo } from 'react';
import { Search, SlidersHorizontal, TrendingUp, TrendingDown, Star, ArrowUpDown, Loader2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Input } from './ui/input';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './ui/table';
import { useAllStocks } from '../hooks/useMarketData';
import { formatDistanceToNow } from 'date-fns';
import { ConfidenceTiersCard } from './ConfidenceTiersCard';

interface Stock {
  ticker: string;
  company: string;
  sector: string;
  price: number;
  change: number;
  changePercent: number;
  sentiment: number;
  confidence: number;
  marketCap: number;
  volume: number;
  priceImpact: 'strong_positive' | 'positive' | 'neutral' | 'negative' | 'strong_negative';
  lastUpdate: string;
}

interface StocksViewProps {
  onStockClick: (ticker: string) => void;
  runNumber: number;
  lastUpdate: string;
}

export function StocksView({ onStockClick, runNumber, lastUpdate }: StocksViewProps) {
  const [searchTerm, setSearchTerm] = useState('');
  const [sectorFilter, setSectorFilter] = useState('all');
  const [sentimentFilter, setSentimentFilter] = useState('all');
  const [sortBy, setSortBy] = useState<'sentiment' | 'change' | 'volume' | 'marketCap' | 'confidence'>('confidence');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');

  // Fetch stocks from API (limit 50 to match backend default and prevent UI overload)
  const { stocks: apiStocks, isLoading, error } = useAllStocks(50);

  // Transform API data to component format
  const allStocks: Stock[] = useMemo(() => {
    return apiStocks.map(stock => ({
      ticker: stock.ticker,
      company: stock.company_name || stock.ticker,
      sector: stock.sector,
      price: stock.current_price || 0,
      change: stock.price_change || 0,
      changePercent: stock.price_change_percent || 0,
      sentiment: Math.round(stock.sentiment), // Already 0-100 from transformStockInsight
      // Use final_confidence (scored) if available, otherwise fall back to base confidence
      confidence: Math.round(stock.final_confidence ?? stock.confidence), // Already 0-100
      marketCap: stock.market_cap ? stock.market_cap / 1e9 : 0, // Convert to billions
      volume: stock.volume || 0,
      priceImpact: stock.price_impact,
      lastUpdate: stock.analysis_timestamp
        ? formatDistanceToNow(new Date(stock.analysis_timestamp), { addSuffix: true })
        : 'Unknown',
    }));
  }, [apiStocks]);

  const sectors = useMemo(() =>
    ['all', ...Array.from(new Set(allStocks.map(s => s.sector)))],
    [allStocks]
  );

  const filteredStocks = useMemo(() =>
    allStocks
      .filter(stock => {
        const matchesSearch =
          stock.ticker.toLowerCase().includes(searchTerm.toLowerCase()) ||
          stock.company.toLowerCase().includes(searchTerm.toLowerCase());

        const matchesSector = sectorFilter === 'all' || stock.sector === sectorFilter;

        const matchesSentiment =
          sentimentFilter === 'all' ||
          (sentimentFilter === 'bullish' && stock.sentiment >= 70) ||
          (sentimentFilter === 'neutral' && stock.sentiment >= 40 && stock.sentiment < 70) ||
          (sentimentFilter === 'bearish' && stock.sentiment < 40);

        return matchesSearch && matchesSector && matchesSentiment;
      })
      .sort((a, b) => {
        const modifier = sortOrder === 'asc' ? 1 : -1;
        let primarySort = 0;

        switch (sortBy) {
          case 'sentiment':
            primarySort = (a.sentiment - b.sentiment) * modifier;
            break;
          case 'change':
            primarySort = (a.changePercent - b.changePercent) * modifier;
            break;
          case 'volume':
            primarySort = (a.volume - b.volume) * modifier;
            break;
          case 'marketCap':
            primarySort = (a.marketCap - b.marketCap) * modifier;
            break;
          case 'confidence':
            primarySort = (a.confidence - b.confidence) * modifier;
            break;
          default:
            primarySort = 0;
        }

        // Add stable secondary sort by ticker to prevent jumbling when primary values are equal
        if (primarySort === 0) {
          return a.ticker.localeCompare(b.ticker);
        }

        return primarySort;
      }),
    [allStocks, searchTerm, sectorFilter, sentimentFilter, sortBy, sortOrder]
  );

  // Calculate tier stats from all analyzed stocks
  const tierStats = useMemo(() => {
    if (allStocks.length === 0) {
      return null;
    }

    const highConfidence = allStocks.filter(s => s.confidence >= 85).length;
    const emerging = allStocks.filter(s => s.confidence >= 70 && s.confidence < 85).length;
    const watchlist = allStocks.filter(s => s.confidence < 70).length;
    const avgConfidence = allStocks.reduce((sum, s) => sum + s.confidence, 0) / allStocks.length / 100; // Convert to 0-1 range

    return {
      high_confidence: highConfidence,
      emerging: emerging,
      watchlist: watchlist,
      avg_confidence: avgConfidence,
    };
  }, [allStocks]);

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

  const getStarRating = (confidence: number) => {
    return Math.round((confidence / 100) * 5);
  };

  const toggleSort = (field: typeof sortBy) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder('desc');
    }
  };

  // Show loading state
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-center">
          <Loader2 className="mx-auto h-12 w-12 animate-spin text-purple-600" />
          <p className="mt-4 text-lg text-slate-600">Loading stocks...</p>
        </div>
      </div>
    );
  }

  // Show error state
  if (error) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-8 text-center">
        <p className="text-lg text-red-900">Failed to load stocks</p>
        <p className="mt-2 text-sm text-red-700">Please try again later</p>
      </div>
    );
  }

  // Show empty state
  if (allStocks.length === 0) {
    return (
      <div className="rounded-lg border border-slate-200 bg-slate-50 p-8 text-center">
        <p className="text-lg font-semibold text-slate-900">Analysis completed but no insights found</p>
        <p className="mt-2 text-sm text-slate-600">
          The latest analysis run did not generate any actionable stock insights.
          <br />
          This may be due to limited article coverage or lack of valid tickers with available data.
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
            <h1 className="text-3xl text-slate-900">All Stocks</h1>
            <Badge variant="outline" className="text-slate-600">
              Run #{runNumber}
            </Badge>
          </div>
          <p className="text-slate-600">
            Comprehensive stock analysis and insights • Updated {lastUpdate}
          </p>
        </div>
        <Badge variant="outline" className="text-purple-700">
          {filteredStocks.length} / {allStocks.length} Stocks
        </Badge>
      </div>

      {/* Confidence Tiers Card - Show if we have analyzed stocks */}
      {tierStats && (
        <ConfidenceTiersCard tierStats={tierStats} />
      )}

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Bullish Stocks</p>
            <p className="mt-2 text-3xl text-emerald-600">
              {allStocks.filter(s => s.sentiment >= 70).length}
            </p>
            <p className="mt-1 text-xs text-slate-500">Sentiment {'>'} 70</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Neutral Stocks</p>
            <p className="mt-2 text-3xl text-yellow-600">
              {allStocks.filter(s => s.sentiment >= 40 && s.sentiment < 70).length}
            </p>
            <p className="mt-1 text-xs text-slate-500">Sentiment 40-69</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Bearish Stocks</p>
            <p className="mt-2 text-3xl text-red-600">
              {allStocks.filter(s => s.sentiment < 40).length}
            </p>
            <p className="mt-1 text-xs text-slate-500">Sentiment {'<'} 40</p>
          </CardContent>
        </Card>

        <Card className="border-purple-200/50">
          <CardContent className="pt-6">
            <p className="text-sm text-slate-600">Avg Confidence</p>
            <p className="mt-2 text-3xl text-slate-900">
              {allStocks.length > 0
                ? Math.round(allStocks.reduce((sum, s) => sum + s.confidence, 0) / allStocks.length)
                : 0}%
            </p>
            <p className="mt-1 text-xs text-slate-500">High reliability</p>
          </CardContent>
        </Card>
      </div>

      {/* Filters and Views */}
      <Card className="border-purple-200/50">
        <CardHeader>
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div className="flex flex-1 items-center gap-3">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <Input
                  placeholder="Search stocks by ticker or company name..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>

            <div className="flex items-center gap-2">
              <SlidersHorizontal className="h-4 w-4 text-slate-600" />
              <Select value={sectorFilter} onValueChange={setSectorFilter}>
                <SelectTrigger className="w-[180px]">
                  <SelectValue placeholder="All Sectors" />
                </SelectTrigger>
                <SelectContent>
                  {sectors.map(sector => (
                    <SelectItem key={sector} value={sector}>
                      {sector === 'all' ? 'All Sectors' : sector}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Select value={sentimentFilter} onValueChange={setSentimentFilter}>
                <SelectTrigger className="w-[150px]">
                  <SelectValue placeholder="All Sentiment" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Sentiment</SelectItem>
                  <SelectItem value="bullish">Bullish</SelectItem>
                  <SelectItem value="neutral">Neutral</SelectItem>
                  <SelectItem value="bearish">Bearish</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardHeader>

        <CardContent>
          <Tabs defaultValue="table" className="w-full">
            <TabsList>
              <TabsTrigger value="table">Table View</TabsTrigger>
              <TabsTrigger value="grid">Grid View</TabsTrigger>
            </TabsList>

            <TabsContent value="table" className="mt-4">
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Stock</TableHead>
                      <TableHead>Sector</TableHead>
                      <TableHead className="text-right">Price</TableHead>
                      <TableHead className="text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => toggleSort('change')}
                          className="h-8 px-2"
                        >
                          Change
                          <ArrowUpDown className="ml-1 h-3 w-3" />
                        </Button>
                      </TableHead>
                      <TableHead className="text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => toggleSort('sentiment')}
                          className="h-8 px-2"
                        >
                          Sentiment
                          <ArrowUpDown className="ml-1 h-3 w-3" />
                        </Button>
                      </TableHead>
                      <TableHead className="text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => toggleSort('confidence')}
                          className="h-8 px-2"
                        >
                          Confidence
                          <ArrowUpDown className="ml-1 h-3 w-3" />
                        </Button>
                      </TableHead>
                      <TableHead className="text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => toggleSort('marketCap')}
                          className="h-8 px-2"
                        >
                          Market Cap
                          <ArrowUpDown className="ml-1 h-3 w-3" />
                        </Button>
                      </TableHead>
                      <TableHead className="text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => toggleSort('volume')}
                          className="h-8 px-2"
                        >
                          Volume
                          <ArrowUpDown className="ml-1 h-3 w-3" />
                        </Button>
                      </TableHead>
                      <TableHead className="text-right">Updated</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {filteredStocks.map((stock) => (
                      <TableRow
                        key={stock.ticker}
                        className="cursor-pointer hover:bg-purple-50"
                        onClick={() => onStockClick(stock.ticker)}
                      >
                        <TableCell>
                          <div>
                            <p className="text-slate-900">{stock.ticker}</p>
                            <p className="text-xs text-slate-500">{stock.company}</p>
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge variant="outline" className="text-xs">
                            {stock.sector}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <p className="text-slate-900">${stock.price.toFixed(2)}</p>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex items-center justify-end gap-1">
                            {stock.change >= 0 ? (
                              <TrendingUp className="h-4 w-4 text-emerald-600" />
                            ) : (
                              <TrendingDown className="h-4 w-4 text-red-600" />
                            )}
                            <span className={stock.change >= 0 ? 'text-emerald-600' : 'text-red-600'}>
                              {stock.changePercent >= 0 ? '+' : ''}{stock.changePercent.toFixed(2)}%
                            </span>
                          </div>
                        </TableCell>
                        <TableCell className="text-right">
                          <Badge className={`${getSentimentBg(stock.sentiment)} ${getSentimentColor(stock.sentiment)} hover:${getSentimentBg(stock.sentiment)}`}>
                            {stock.sentiment}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex items-center justify-end gap-1">
                            {[...Array(5)].map((_, i) => (
                              <Star
                                key={i}
                                className={`h-3 w-3 ${
                                  i < getStarRating(stock.confidence)
                                    ? 'fill-yellow-400 text-yellow-400'
                                    : 'text-slate-300'
                                }`}
                              />
                            ))}
                          </div>
                        </TableCell>
                        <TableCell className="text-right">
                          <p className="text-slate-900">${(stock.marketCap).toFixed(0)}B</p>
                        </TableCell>
                        <TableCell className="text-right">
                          <p className="text-slate-900">{(stock.volume / 1000000).toFixed(1)}M</p>
                        </TableCell>
                        <TableCell className="text-right">
                          <p className="text-xs text-slate-500">{stock.lastUpdate}</p>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </TabsContent>

            <TabsContent value="grid" className="mt-4">
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                {filteredStocks.map((stock) => (
                  <Card
                    key={stock.ticker}
                    className="cursor-pointer border-slate-200 transition-all hover:border-purple-300 hover:shadow-lg"
                    onClick={() => onStockClick(stock.ticker)}
                  >
                    <CardContent className="pt-6">
                      <div className="space-y-3">
                        {/* Header */}
                        <div className="flex items-start justify-between">
                          <div>
                            <h3 className="text-2xl text-slate-900">{stock.ticker}</h3>
                            <p className="text-xs text-slate-500">{stock.company}</p>
                          </div>
                          <Badge variant="outline" className="text-xs">
                            {stock.sector}
                          </Badge>
                        </div>

                        {/* Price */}
                        <div className="flex items-end justify-between">
                          <div>
                            <p className="text-2xl text-slate-900">${stock.price.toFixed(2)}</p>
                            <div className="flex items-center gap-1">
                              {stock.change >= 0 ? (
                                <TrendingUp className="h-4 w-4 text-emerald-600" />
                              ) : (
                                <TrendingDown className="h-4 w-4 text-red-600" />
                              )}
                              <span className={`text-sm ${stock.change >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                                {stock.changePercent >= 0 ? '+' : ''}{stock.changePercent.toFixed(2)}%
                              </span>
                            </div>
                          </div>

                          <Badge className={`${getSentimentBg(stock.sentiment)} ${getSentimentColor(stock.sentiment)}`}>
                            {stock.sentiment}
                          </Badge>
                        </div>

                        {/* Metrics */}
                        <div className="grid grid-cols-2 gap-2 text-xs">
                          <div>
                            <p className="text-slate-500">Market Cap</p>
                            <p className="text-slate-900">${stock.marketCap.toFixed(0)}B</p>
                          </div>
                          <div>
                            <p className="text-slate-500">Volume</p>
                            <p className="text-slate-900">{(stock.volume / 1000000).toFixed(1)}M</p>
                          </div>
                        </div>

                        {/* Confidence */}
                        <div className="flex items-center justify-between">
                          <span className="text-xs text-slate-500">Confidence</span>
                          <div className="flex items-center gap-1">
                            {[...Array(5)].map((_, i) => (
                              <Star
                                key={i}
                                className={`h-3 w-3 ${
                                  i < getStarRating(stock.confidence)
                                    ? 'fill-yellow-400 text-yellow-400'
                                    : 'text-slate-300'
                                }`}
                              />
                            ))}
                          </div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
}
