import { useState, useEffect } from 'react';
import { MarketOverview } from './MarketOverview';
import { StockInsightsCard } from './StockInsightsCard';
import { SectorPerformanceCard } from './SectorPerformanceCard';
import { DominantThemesCard } from './DominantThemesCard';
import { ActivityFeedCard } from './ActivityFeedCard';
import { ConfidenceTiersCard } from './ConfidenceTiersCard';
import { useLatestReport } from '../hooks/useMarketData';

interface DashboardViewProps {
  onStockClick: (ticker: string) => void;
  onSectorClick: (sector: string) => void;
  runNumber: number;
  lastUpdate: string;
  isRunning: boolean;
  onRunAnalysis: () => void;
}

export function DashboardView({ onStockClick, onSectorClick, runNumber, lastUpdate, isRunning, onRunAnalysis }: DashboardViewProps) {
  const [isNewData, setIsNewData] = useState(false);
  const { report } = useLatestReport();

  // Track when run number changes to show "new" indicator
  useEffect(() => {
    if (runNumber > 1247) {
      setIsNewData(true);
      const timeout = setTimeout(() => {
        setIsNewData(false);
      }, 5000);
      return () => clearTimeout(timeout);
    }
  }, [runNumber]);

  return (
    <div className="space-y-6">
      {/* Hero Section */}
      <MarketOverview
        isRunning={isRunning}
        onRunAnalysis={onRunAnalysis}
        lastUpdate={lastUpdate}
        runNumber={runNumber}
      />

      {/* Confidence Tiers Section - Only show if there are insights */}
      {report?.tier_stats && report?.top_stock_insights && report.top_stock_insights.length > 0 && (
        <ConfidenceTiersCard tierStats={report.tier_stats} isNewData={isNewData} />
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Stock Insights - Takes 2 columns */}
        <div className="lg:col-span-2">
          <StockInsightsCard
            onStockClick={onStockClick}
            runNumber={runNumber}
            lastUpdate={lastUpdate}
            isNewData={isNewData}
          />
        </div>

        {/* Activity Feed - Takes 1 column */}
        <div className="lg:col-span-1">
          <ActivityFeedCard />
        </div>
      </div>

      {/* Secondary Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Sector Performance */}
        <SectorPerformanceCard onSectorClick={onSectorClick} runNumber={runNumber} />

        {/* Dominant Themes */}
        <DominantThemesCard onStockClick={onStockClick} runNumber={runNumber} />
      </div>
    </div>
  );
}
