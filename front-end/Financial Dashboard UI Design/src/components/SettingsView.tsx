import { Bell, Database, Shield, TrendingUp, CheckCircle, AlertCircle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Label } from './ui/label';
import { Switch } from './ui/switch';
import { Slider } from './ui/slider';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';

export function SettingsView() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl text-slate-900">Settings</h1>
        <p className="text-slate-600">Configure analysis parameters and notifications</p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Analysis Thresholds */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5" />
              Analysis Thresholds
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <Label>Minimum Sentiment Score</Label>
                <span className="text-sm text-slate-600">70</span>
              </div>
              <Slider defaultValue={[70]} max={100} step={5} />
              <p className="text-xs text-slate-500">
                Only show insights with sentiment scores above this threshold
              </p>
            </div>

            <Separator />

            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <Label>Minimum Confidence Level</Label>
                <span className="text-sm text-slate-600">65%</span>
              </div>
              <Slider defaultValue={[65]} max={100} step={5} />
              <p className="text-xs text-slate-500">
                Filter insights based on AI confidence level
              </p>
            </div>

            <Separator />

            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <Label>Article Age Limit</Label>
                <span className="text-sm text-slate-600">48 hours</span>
              </div>
              <Slider defaultValue={[48]} max={168} step={12} />
              <p className="text-xs text-slate-500">
                Maximum age of articles to include in analysis
              </p>
            </div>

            <Separator />

            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <Label>Source Credibility Minimum</Label>
                <span className="text-sm text-slate-600">3 stars</span>
              </div>
              <Slider defaultValue={[3]} max={5} step={1} />
              <p className="text-xs text-slate-500">
                Minimum credibility rating for news sources
              </p>
            </div>
          </CardContent>
        </Card>

        {/* Notifications */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Bell className="h-5 w-5" />
              Notifications
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>New High-Confidence Insights</Label>
                <p className="text-xs text-slate-500">Alert when confidence {'>'} 85%</p>
              </div>
              <Switch defaultChecked />
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Market Regime Changes</Label>
                <p className="text-xs text-slate-500">RISK_ON/RISK_OFF transitions</p>
              </div>
              <Switch defaultChecked />
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Sector Sentiment Shifts</Label>
                <p className="text-xs text-slate-500">Alert on {'>'} 10% sentiment change</p>
              </div>
              <Switch defaultChecked />
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Analysis Completion</Label>
                <p className="text-xs text-slate-500">Notify when analysis finishes</p>
              </div>
              <Switch />
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Daily Summary Report</Label>
                <p className="text-xs text-slate-500">Email digest at 9:00 AM</p>
              </div>
              <Switch defaultChecked />
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Breaking News Alerts</Label>
                <p className="text-xs text-slate-500">High-impact news detection</p>
              </div>
              <Switch defaultChecked />
            </div>
          </CardContent>
        </Card>

        {/* API Status */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              Data Sources & API Status
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {[
              { name: 'Bloomberg Terminal', status: 'active', latency: '45ms' },
              { name: 'Reuters Newswire', status: 'active', latency: '52ms' },
              { name: 'Wall Street Journal', status: 'active', latency: '38ms' },
              { name: 'CNBC Real-time', status: 'active', latency: '61ms' },
              { name: 'Financial Times', status: 'active', latency: '49ms' },
              { name: 'Yahoo Finance', status: 'degraded', latency: '234ms' },
            ].map((source) => (
              <div key={source.name} className="flex items-center justify-between rounded-lg border border-slate-200 p-3">
                <div className="flex items-center gap-3">
                  {source.status === 'active' ? (
                    <CheckCircle className="h-5 w-5 text-emerald-600" />
                  ) : (
                    <AlertCircle className="h-5 w-5 text-yellow-600" />
                  )}
                  <span className="text-sm text-slate-900">{source.name}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-slate-500">{source.latency}</span>
                  <Badge variant={source.status === 'active' ? 'default' : 'secondary'} className={source.status === 'active' ? 'bg-emerald-500 hover:bg-emerald-600' : 'bg-yellow-500 hover:bg-yellow-600'}>
                    {source.status}
                  </Badge>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>

        {/* Privacy & Security */}
        <Card className="border-purple-200/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              Privacy & Security
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Data Encryption</Label>
                <p className="text-xs text-slate-500">End-to-end encryption enabled</p>
              </div>
              <Badge className="bg-emerald-500 hover:bg-emerald-600">Enabled</Badge>
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Two-Factor Authentication</Label>
                <p className="text-xs text-slate-500">Additional security layer</p>
              </div>
              <Switch defaultChecked />
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Anonymous Usage Analytics</Label>
                <p className="text-xs text-slate-500">Help improve the platform</p>
              </div>
              <Switch defaultChecked />
            </div>

            <Separator />

            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>API Key Rotation</Label>
                <p className="text-xs text-slate-500">Last rotated: 14 days ago</p>
              </div>
              <Badge variant="outline">Healthy</Badge>
            </div>

            <Separator />

            <div className="space-y-2">
              <Label>Session Timeout</Label>
              <p className="text-xs text-slate-500">Automatically log out after inactivity</p>
              <div className="flex gap-2">
                {['15 min', '30 min', '1 hour', '4 hours'].map((time) => (
                  <Badge key={time} variant="outline" className="cursor-pointer hover:bg-purple-100">
                    {time}
                  </Badge>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
