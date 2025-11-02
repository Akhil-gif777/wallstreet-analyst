import { Download, FileText, Calendar, ChevronRight, Loader2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';
import { useState } from 'react';
import { useReportsHistory } from '../hooks/useMarketData';

interface Report {
  id: string;
  date: string;
  time: string;
  marketRegime: 'RISK_ON' | 'RISK_OFF';
  highlights: string[];
  totalInsights: number;
  articlesProcessed: number;
}

export function ReportsView() {
  const [selectedReport, setSelectedReport] = useState<Report | null>(null);

  // Fetch reports from API
  const { data, isLoading, error } = useReportsHistory(10);

  // Transform API data to component format
  const reports: Report[] = data?.reports || [];

  // Show loading state
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="text-center">
          <Loader2 className="mx-auto h-12 w-12 animate-spin text-purple-600" />
          <p className="mt-4 text-lg text-slate-600">Loading reports...</p>
        </div>
      </div>
    );
  }

  // Show error state
  if (error) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-8 text-center">
        <p className="text-lg text-red-900">Failed to load reports</p>
        <p className="mt-2 text-sm text-red-700">Please try again later</p>
      </div>
    );
  }

  if (selectedReport) {
    return (
      <div className="space-y-6">
        <div>
          <Button variant="ghost" onClick={() => setSelectedReport(null)} className="mb-4">
            <ChevronRight className="mr-2 h-4 w-4 rotate-180" />
            Back to Reports
          </Button>

          <Card className="border-purple-200/50">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-2xl">Market Analysis Report</CardTitle>
                  <div className="mt-2 flex items-center gap-2 text-sm text-slate-600">
                    <Calendar className="h-4 w-4" />
                    {selectedReport.date} at {selectedReport.time}
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button variant="outline">
                    <Download className="mr-2 h-4 w-4" />
                    JSON
                  </Button>
                  <Button variant="outline">
                    <Download className="mr-2 h-4 w-4" />
                    Markdown
                  </Button>
                  <Button className="bg-gradient-to-r from-purple-600 to-blue-600 text-white">
                    <Download className="mr-2 h-4 w-4" />
                    PDF
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                {/* Executive Summary */}
                <div>
                  <h3 className="mb-3 text-lg text-slate-900">Executive Summary</h3>
                  <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                      <p className="text-xs text-slate-500">Market Regime</p>
                      <Badge className={`mt-2 ${selectedReport.marketRegime === 'RISK_ON' ? 'bg-emerald-500 hover:bg-emerald-600' : 'bg-red-500 hover:bg-red-600'}`}>
                        {selectedReport.marketRegime}
                      </Badge>
                    </div>
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                      <p className="text-xs text-slate-500">Total Insights</p>
                      <p className="mt-2 text-2xl text-slate-900">{selectedReport.totalInsights}</p>
                    </div>
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                      <p className="text-xs text-slate-500">Articles Analyzed</p>
                      <p className="mt-2 text-2xl text-slate-900">{selectedReport.articlesProcessed}</p>
                    </div>
                  </div>
                </div>

                <Separator />

                {/* Key Highlights */}
                <div>
                  <h3 className="mb-3 text-lg text-slate-900">Key Highlights</h3>
                  <ul className="space-y-2">
                    {selectedReport.highlights.map((highlight, index) => (
                      <li key={index} className="flex gap-3">
                        <div className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-purple-600" />
                        <span className="text-slate-700">{highlight}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <Separator />

                {/* Full Report Content */}
                <div>
                  <h3 className="mb-3 text-lg text-slate-900">Detailed Analysis</h3>
                  <div className="space-y-4 text-sm text-slate-700">
                    <p>
                      The market displayed a {selectedReport.marketRegime === 'RISK_ON' ? 'risk-on' : 'risk-off'} posture 
                      during the analysis period, with {selectedReport.totalInsights} actionable insights generated from 
                      {selectedReport.articlesProcessed} processed articles across multiple sources.
                    </p>

                    <p>
                      <strong className="text-slate-900">Sector Performance:</strong> Technology sector maintained 
                      leadership with strong sentiment scores driven by AI infrastructure developments. Healthcare showed 
                      resilience with M&A activity supporting valuations. Financials benefited from rate cut expectations 
                      while energy and materials faced headwinds.
                    </p>

                    <p>
                      <strong className="text-slate-900">Dominant Themes:</strong> AI infrastructure expansion continues 
                      as the primary market theme with increasing enterprise adoption. Cloud migration trends remain strong 
                      despite macro uncertainties. Cybersecurity investments accelerating across sectors.
                    </p>

                    <p>
                      <strong className="text-slate-900">Top Stock Movers:</strong> NVDA led technology gains on new 
                      architecture announcement. TSLA showed strength on delivery beats. AMD benefited from data center 
                      share gains. BA faced headwinds from regulatory scrutiny.
                    </p>

                    <p>
                      <strong className="text-slate-900">Risk Factors:</strong> Elevated valuations across growth sectors 
                      remain a concern. Geopolitical tensions affecting supply chains. Regulatory scrutiny on major tech 
                      platforms increasing. Interest rate policy uncertainty persists.
                    </p>

                    <p>
                      <strong className="text-slate-900">Outlook:</strong> Near-term outlook remains constructive with 
                      strong corporate fundamentals and easing inflation pressures. Monitor Fed communications and 
                      geopolitical developments. Technology sector leadership likely to continue barring significant 
                      macro shocks.
                    </p>
                  </div>
                </div>

                <Separator />

                {/* Methodology */}
                <div>
                  <h3 className="mb-3 text-lg text-slate-900">Methodology</h3>
                  <p className="text-sm text-slate-600">
                    This report was generated using our AI-powered multi-agent analysis system, processing news articles 
                    from Bloomberg, Reuters, WSJ, CNBC, and other credible sources. Sentiment scores are derived using 
                    natural language processing and validated through cross-reference checks. Confidence levels reflect 
                    source credibility, article recency, and signal consistency.
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl text-slate-900">Historical Reports</h1>
        <p className="text-slate-600">View and download past market analysis reports</p>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {reports.map((report) => (
          <Card
            key={report.id}
            className="cursor-pointer border-purple-200/50 transition-all hover:border-purple-300 hover:shadow-lg"
            onClick={() => setSelectedReport(report)}
          >
            <CardContent className="p-6">
              <div className="flex items-start justify-between gap-4">
                <div className="flex gap-4">
                  <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-purple-100">
                    <FileText className="h-6 w-6 text-purple-600" />
                  </div>

                  <div className="flex-1 space-y-3">
                    <div>
                      <div className="flex items-center gap-3">
                        <h3 className="text-lg text-slate-900">Market Analysis Report</h3>
                        <Badge className={report.marketRegime === 'RISK_ON' ? 'bg-emerald-500 hover:bg-emerald-600' : 'bg-red-500 hover:bg-red-600'}>
                          {report.marketRegime}
                        </Badge>
                      </div>
                      <div className="mt-1 flex items-center gap-2 text-sm text-slate-500">
                        <Calendar className="h-4 w-4" />
                        {report.date} at {report.time}
                      </div>
                    </div>

                    <div className="space-y-1">
                      <p className="text-xs text-slate-500">Key Highlights:</p>
                      <ul className="space-y-1">
                        {report.highlights.map((highlight, index) => (
                          <li key={index} className="flex gap-2 text-sm text-slate-700">
                            <span className="text-purple-600">•</span>
                            <span>{highlight}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    <div className="flex gap-4">
                      <Badge variant="outline">
                        {report.totalInsights} Insights
                      </Badge>
                      <Badge variant="outline">
                        {report.articlesProcessed} Articles
                      </Badge>
                    </div>
                  </div>
                </div>

                <ChevronRight className="h-5 w-5 text-slate-400" />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
