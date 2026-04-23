import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Eye, ThumbsUp, Activity, RefreshCw, BarChart3, TrendingUp } from 'lucide-react';
import { Card, Button, Badge } from '../components/ui';

interface SummaryData {
  videos: number;
  views: number;
  likes: number;
  engagement: number;
}

export function Dashboard() {
  const [data, setData] = useState<SummaryData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    setError(false);
    try {
      // In development/production, data is relative to current URL or public root
      const response = await fetch('/data/output/summary.json');
      if (!response.ok) throw new Error('Failed to fetch');
      const json = await response.json();
      setData(json);
    } catch (err) {
      console.error(err);
      setError(true);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const stats = [
    {
      label: 'Total Videos',
      value: data?.videos.toLocaleString() || '0',
      icon: BarChart3,
      color: 'text-dataviz-purple',
    },
    {
      label: 'Total Views',
      value: data?.views.toLocaleString() || '0',
      icon: Eye,
      color: 'text-dataviz-blue',
    },
    {
      label: 'Total Likes',
      value: data?.likes.toLocaleString() || '0',
      icon: ThumbsUp,
      color: 'text-dataviz-pink',
    },
    {
      label: 'Avg Engagement',
      value: data?.engagement.toFixed(4) || '0.0000',
      icon: Activity,
      color: 'text-dataviz-green',
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="p-6 space-y-8"
    >
      <header className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-text-primary">Analytics Overview</h1>
          <p className="text-text-secondary text-sm">YouTube Trending Pipeline Analysis</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant={error ? 'error' : 'success'}>
            {error ? 'Data Unavailable' : 'System Ready'}
          </Badge>
          <Button variant="ghost" onClick={fetchData} disabled={loading}>
            <RefreshCw className={`w-4 h-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
            Sync Data
          </Button>
        </div>
      </header>

      {/* KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, i) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
          >
            <Card className="flex items-center gap-4">
              <div className={`p-3 rounded-xl bg-white/5 ${stat.color}`}>
                <stat.icon className="w-6 h-6" />
              </div>
              <div>
                <p className="text-xs font-medium text-text-muted uppercase tracking-wider">
                  {stat.label}
                </p>
                <h3 className="text-xl font-bold text-text-primary mt-1">
                  {loading ? '...' : stat.value}
                </h3>
              </div>
            </Card>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Plotly Embed */}
        <Card className="lg:col-span-2 flex flex-col min-h-[600px]">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2">
              <TrendingUp className="text-brand w-5 h-5" />
              <h3 className="font-semibold text-text-primary">Interactive Dashboard</h3>
            </div>
            <a
              href="/data/output/dashboard.html"
              target="_blank"
              rel="noreferrer"
              className="text-xs text-brand hover:underline"
            >
              Open in New Tab
            </a>
          </div>
          <iframe
            src="/data/output/dashboard.html"
            className="flex-1 w-full rounded-lg bg-neutral-bg3 border border-white/5"
            title="Plotly Dashboard"
          />
        </Card>

        {/* Action Panel */}
        <div className="space-y-6">
          <Card>
            <h3 className="font-semibold text-text-primary mb-4">Core Visual Reports</h3>
            <div className="space-y-3">
              <a
                href="/data/output/correlation_heatmap.html"
                target="_blank"
                rel="noreferrer"
                className="flex items-center justify-between p-4 rounded-xl bg-white/5 border border-white/5 hover:bg-white/10 transition-all group"
              >
                <span className="text-sm font-medium text-text-secondary group-hover:text-text-primary">
                  Correlation Heatmap
                </span>
                <ExternalLink className="w-4 h-4 text-text-muted" />
              </a>
              <a
                href="/data/output/engagement_scatter.html"
                target="_blank"
                rel="noreferrer"
                className="flex items-center justify-between p-4 rounded-xl bg-white/5 border border-white/5 hover:bg-white/10 transition-all group"
              >
                <span className="text-sm font-medium text-text-secondary group-hover:text-text-primary">
                  Engagement Scatter
                </span>
                <ExternalLink className="w-4 h-4 text-text-muted" />
              </a>
            </div>
          </Card>

          <Card className="bg-brand/5 border-brand/20">
            <h4 className="text-brand font-semibold mb-2">Pipeline Status</h4>
            <p className="text-xs text-text-secondary leading-relaxed">
              The analysis was last performed automatically. Ensure your <code>.env</code> is
              configured with a valid YouTube API key for live data updates.
            </p>
            <Button variant="primary" className="w-full mt-4 text-sm py-2">
              Run Analysis Pipeline
            </Button>
          </Card>
        </div>
      </div>
    </motion.div>
  );
}

function ExternalLink({ className }: { className?: string }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
      <polyline points="15 3 21 3 21 9" />
      <line x1="10" y1="14" x2="21" y2="3" />
    </svg>
  );
}
