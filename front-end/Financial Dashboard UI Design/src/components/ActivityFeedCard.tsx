import { useMemo } from 'react';
import { FileText, TrendingUp, AlertCircle, CheckCircle, Clock } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { useActivityFeed } from '../hooks/useMarketData';
import { formatRelativeTime } from '../api/utils';

interface Activity {
  id: string;
  type: 'article' | 'insight' | 'update' | 'alert';
  title: string;
  description: string;
  timestamp: string;
  source?: string;
  credibility?: number;
}

interface ActivityFeedCardProps {
  onNewActivity?: (activity: Activity) => void;
}

export function ActivityFeedCard({ onNewActivity }: ActivityFeedCardProps = {}) {
  // Fetch real data from API
  const { data, isLoading } = useActivityFeed(20);
  
  // Transform API data to UI format
  const activities = useMemo(() => {
    // Backend returns { activities: [...], count: N }
    const activityList = data?.activities || [];
    
    if (activityList.length === 0) {
      return [];
    }
    
    return activityList.map((item: any) => ({
      id: item.id || item._id || `activity-${Date.now()}-${Math.random()}`,
      type: item.type || 'update',
      title: item.title || 'Activity',
      description: item.description || '',
      timestamp: item.timestamp ? formatRelativeTime(item.timestamp) : 'Recently',
      source: item.source,
      credibility: item.credibility,
    }));
  }, [data]);
  
  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'article':
        return <FileText className="h-4 w-4 text-blue-600" />;
      case 'insight':
        return <TrendingUp className="h-4 w-4 text-purple-600" />;
      case 'update':
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'alert':
        return <AlertCircle className="h-4 w-4 text-orange-600" />;
      default:
        return <Clock className="h-4 w-4 text-slate-600" />;
    }
  };

  const getActivityBg = (type: string) => {
    switch (type) {
      case 'article':
        return 'bg-blue-50';
      case 'insight':
        return 'bg-purple-50';
      case 'update':
        return 'bg-green-50';
      case 'alert':
        return 'bg-orange-50';
      default:
        return 'bg-slate-50';
    }
  };

  const getCredibilityStars = (credibility?: number) => {
    if (!credibility) return null;
    const stars = Math.min(5, Math.max(1, Math.round(credibility)));
    return (
      <div className="flex gap-0.5">
        {[...Array(stars)].map((_, i) => (
          <div key={i} className="h-2 w-2 rounded-full bg-yellow-400" />
        ))}
      </div>
    );
  };
  
  if (isLoading) {
    return (
      <Card className="border-purple-200/50">
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-slate-500">Loading activity...</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="border-purple-200/50">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Recent Activity</span>
          <Badge variant="outline" className="text-purple-700">
            <div className="mr-1 h-2 w-2 animate-pulse rounded-full bg-purple-600" />
            Live
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ScrollArea className="h-[600px] pr-4">
          <div className="space-y-3">
            {activities.length === 0 ? (
              <p className="text-sm text-slate-500">
                No recent activity. Run an analysis to see activity feed.
              </p>
            ) : (
              activities.map((activity, index) => (
              <div
                key={activity.id}
                className={`animate-in fade-in slide-in-from-top-2 rounded-lg border border-slate-200 p-3 transition-all hover:border-purple-300 hover:shadow-sm`}
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <div className="flex gap-3">
                  <div className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${getActivityBg(activity.type)}`}>
                    {getActivityIcon(activity.type)}
                  </div>
                  
                  <div className="flex-1 space-y-1">
                    <div className="flex items-start justify-between gap-2">
                      <h4 className="text-sm font-medium text-slate-900">{activity.title}</h4>
                      <div className="flex shrink-0 items-center gap-1 rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-700">
                        <Clock className="h-3 w-3" />
                        {activity.timestamp}
                      </div>
                    </div>

                    <p className="text-xs text-slate-600">{activity.description}</p>
                    
                    {activity.source && (
                      <div className="flex items-center gap-2">
                        <Badge variant="outline" className="text-xs">
                          {activity.source}
                        </Badge>
                        {getCredibilityStars(activity.credibility)}
                      </div>
                    )}
                  </div>
                </div>
              </div>
              ))
            )}
          </div>
        </ScrollArea>
      </CardContent>
    </Card>
  );
}
