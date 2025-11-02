import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { TrendingUp, Eye, Target } from 'lucide-react';
import { TierStats } from '../api/types';

interface ConfidenceTiersCardProps {
  tierStats: TierStats;
  isNewData?: boolean;
}

export function ConfidenceTiersCard({ tierStats, isNewData }: ConfidenceTiersCardProps) {
  // Convert avg_confidence from 0-1 to 0-100 for display
  const avgConfidencePercent = Math.round(tierStats.avg_confidence * 100);

  const tiers = [
    {
      name: 'High Confidence',
      count: tierStats.high_confidence,
      description: '≥ 85% reliable',
      icon: Target,
      bgColor: 'bg-emerald-50',
      borderColor: 'border-emerald-200',
      textColor: 'text-emerald-700',
      badgeClass: 'bg-emerald-500 text-white',
    },
    {
      name: 'Emerging',
      count: tierStats.emerging,
      description: '70-84% reliable',
      icon: TrendingUp,
      bgColor: 'bg-blue-50',
      borderColor: 'border-blue-200',
      textColor: 'text-blue-700',
      badgeClass: 'bg-blue-500 text-white',
    },
    {
      name: 'Watchlist',
      count: tierStats.watchlist,
      description: '< 70% reliable',
      icon: Eye,
      bgColor: 'bg-orange-50',
      borderColor: 'border-orange-200',
      textColor: 'text-orange-700',
      badgeClass: 'bg-orange-500 text-white',
    },
  ];

  return (
    <Card className={`border-purple-200/50 transition-all ${isNewData ? 'animate-in fade-in slide-in-from-bottom-2' : ''}`}>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Confidence Tiers</span>
          <Badge variant="outline" className="text-purple-700">
            Avg {avgConfidencePercent}%
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          {tiers.map((tier) => {
            const Icon = tier.icon;
            return (
              <div
                key={tier.name}
                className={`rounded-lg border ${tier.borderColor} ${tier.bgColor} p-4 transition-all hover:shadow-md`}
              >
                <div className="mb-3 flex items-center justify-between">
                  <Icon className={`h-5 w-5 ${tier.textColor}`} />
                  <Badge className={tier.badgeClass}>{tier.count}</Badge>
                </div>
                <h3 className={`mb-1 text-lg font-semibold ${tier.textColor}`}>
                  {tier.name}
                </h3>
                <p className="text-sm text-slate-600">{tier.description}</p>
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
