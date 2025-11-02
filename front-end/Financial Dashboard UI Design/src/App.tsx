import { useState, useEffect } from 'react';
import { LoginView } from './components/LoginView';
import { Navigation } from './components/Navigation';
import { DashboardView } from './components/DashboardView';
import { StocksView } from './components/StocksView';
import { SectorsView } from './components/SectorsView';
import { StockDetailView } from './components/StockDetailView';
import { SectorDetailView } from './components/SectorDetailView';
import { ReportsView } from './components/ReportsView';
import { SettingsView } from './components/SettingsView';
import { useRunAnalysis, useAnalysisStatus } from './hooks/useMarketData';
import { toast } from 'sonner';

type View = 'dashboard' | 'stocks' | 'sectors' | 'reports' | 'settings' | 'stock-detail' | 'sector-detail';

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [userEmail, setUserEmail] = useState('');
  const [currentView, setCurrentView] = useState<View>('dashboard');
  const [selectedStock, setSelectedStock] = useState<string | null>(null);
  const [selectedSector, setSelectedSector] = useState<string | null>(null);
  
  // Use real API hooks
  const runAnalysisMutation = useRunAnalysis();
  const { status, isRunning } = useAnalysisStatus();

  const handleLogin = (email: string) => {
    setUserEmail(email);
    setIsAuthenticated(true);
  };

  const handleRunAnalysis = () => {
    console.log('🚀 Running REAL analysis via API...');
    
    runAnalysisMutation.mutate(undefined, {
      onSuccess: (data) => {
        console.log('✅ Analysis started:', data);
        toast.success(`Analysis started in ${data.mode} mode`, {
          description: `Estimated duration: ${data.estimated_duration}`
        });
      },
      onError: (error: any) => {
        console.error('❌ Analysis failed:', error);
        
        let errorMessage = 'Failed to start analysis';
        if (error.code === 'ECONNABORTED') {
          errorMessage = 'Request timed out - backend may be slow or not responding';
        } else if (error.response?.data?.detail) {
          errorMessage = error.response.data.detail;
        } else if (error.message) {
          errorMessage = error.message;
        }
        
        toast.error(errorMessage, {
          description: 'Make sure backend is running on http://localhost:8000'
        });
      }
    });
  };
  
  // Show notification when analysis completes
  useEffect(() => {
    if (status?.last_result === 'success' && !isRunning) {
      toast.success('Analysis completed!', {
        description: `${status.last_mode || 'quick'} mode analysis finished`
      });
    }
  }, [status?.last_result, isRunning]);

  const handleViewChange = (view: View) => {
    setCurrentView(view);
  };

  const handleStockClick = (ticker: string) => {
    setSelectedStock(ticker);
    setCurrentView('stock-detail');
  };

  const handleSectorClick = (sector: string) => {
    setSelectedSector(sector);
    setCurrentView('sector-detail');
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setUserEmail('');
    setCurrentView('dashboard');
  };

  // Show login page if not authenticated
  if (!isAuthenticated) {
    return <LoginView onLogin={handleLogin} />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-purple-50/30 to-blue-50/30">
      <Navigation currentView={currentView} onViewChange={handleViewChange} onLogout={handleLogout} />
      
      <main className="container mx-auto px-4 py-6">
        {currentView === 'dashboard' && (
          <DashboardView
            onStockClick={handleStockClick}
            onSectorClick={handleSectorClick}
            runNumber={status?.run_number || 0}
            lastUpdate={status?.last_run || '2 minutes ago'}
            isRunning={isRunning || runAnalysisMutation.isPending}
            onRunAnalysis={handleRunAnalysis}
          />
        )}
        {currentView === 'stocks' && (
          <StocksView
            onStockClick={handleStockClick}
            runNumber={status?.run_number || 0}
            lastUpdate={status?.last_run || '2 minutes ago'}
          />
        )}
        {currentView === 'sectors' && (
          <SectorsView
            onSectorClick={handleSectorClick}
            runNumber={status?.run_number || 0}
            lastUpdate={status?.last_run || '2 minutes ago'}
          />
        )}
        {currentView === 'stock-detail' && selectedStock && (
          <StockDetailView
            ticker={selectedStock}
            onBack={() => setCurrentView('dashboard')}
            runNumber={status?.run_number || 0}
            lastUpdate={status?.last_run || '2 minutes ago'}
          />
        )}
        {currentView === 'sector-detail' && selectedSector && (
          <SectorDetailView
            sector={selectedSector}
            onBack={() => setCurrentView('dashboard')}
            runNumber={status?.run_number || 0}
            lastUpdate={status?.last_run || '2 minutes ago'}
          />
        )}
        {currentView === 'reports' && (
          <ReportsView />
        )}
        {currentView === 'settings' && (
          <SettingsView />
        )}
      </main>
    </div>
  );
}
