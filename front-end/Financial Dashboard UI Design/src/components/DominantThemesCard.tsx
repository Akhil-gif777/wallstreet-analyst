import { useMemo } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import { useDetailedThemes } from '../hooks/useMarketData';

interface Theme {
  name: string;
  mentions: number;
  relatedStocks: string[];
  confidence: 'high' | 'medium' | 'watch';
}

interface DominantThemesCardProps {
  onStockClick: (ticker: string) => void;
  runNumber?: number;
}

export function DominantThemesCard({ onStockClick, runNumber }: DominantThemesCardProps) {
  // Fetch real themes data from API (uses /themes/detailed endpoint)
  const { data, isLoading } = useDetailedThemes(10);
  
  // Transform API themes to UI format
  const themes = useMemo(() => {
    if (!data?.themes) {
      return [];
    }
    
    return data.themes.map((theme: any) => ({
      name: theme.name,
      mentions: theme.mentions || 0,
      relatedStocks: theme.relatedStocks || [],
      confidence: theme.confidence || 'medium' as 'high' | 'medium' | 'watch',
    }));
  }, [data]);
  
  const getConfidenceBadge = (confidence: string) => {
    switch (confidence) {
      case 'high':
        return <Badge className="bg-emerald-500 hover:bg-emerald-600">High</Badge>;
      case 'medium':
        return <Badge className="bg-blue-500 hover:bg-blue-600">Medium</Badge>;
      case 'watch':
        return <Badge className="bg-yellow-500 hover:bg-yellow-600">Watch</Badge>;
    }
  };
  
  if (isLoading) {
    return (
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Dominant Market Themes</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-500">Loading themes...</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="border-purple-200/50">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Dominant Market Themes</span>
          <div className="flex items-center gap-2">
            {runNumber && (
              <Badge variant="outline" className="text-xs text-slate-600">
                Run #{runNumber}
              </Badge>
            )}
            <Badge variant="outline" className="text-purple-700">
              {themes.reduce((sum, theme) => sum + theme.mentions, 0)} mentions
            </Badge>
          </div>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {themes.length === 0 ? (
            <p className="text-sm text-slate-500">No themes available. Run an analysis to generate themes.</p>
          ) : (
            themes.map((theme) => (
            <div
              key={theme.name}
              className="rounded-lg border border-slate-200 bg-white p-4 transition-all hover:border-purple-300 hover:shadow-sm"
            >
              <div className="space-y-3">
                {/* Header */}
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1">
                    <h4 className="text-slate-900">{theme.name}</h4>
                    <p className="text-xs text-slate-500">{theme.mentions} article mentions</p>
                  </div>
                  {getConfidenceBadge(theme.confidence)}
                </div>

                {/* Related Stocks */}
                <div className="flex flex-wrap gap-2">
                  {theme.relatedStocks.map((ticker) => (
                    <Button
                      key={ticker}
                      variant="outline"
                      size="sm"
                      className="h-7 rounded-full px-3 text-xs hover:border-purple-400 hover:bg-purple-50"
                      onClick={() => onStockClick(ticker)}
                    >
                      {ticker}
                    </Button>
                  ))}
                </div>
              </div>
            </div>
            ))
          )}
        </div>
      </CardContent>
    </Card>
  );
}
