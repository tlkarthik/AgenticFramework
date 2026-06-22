'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { isAuthenticated } from '@/lib/auth';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { format, subDays } from 'date-fns';

interface TrafficData {
  date: string;
  searches: number;
  sessions: number;
  clicks: number;
}

interface TopQuery {
  query: string;
  count: number;
  ctr: number;
  conversion_rate: number;
}

interface ZeroResultQuery {
  query: string;
  count: number;
  last_searched: string;
}

interface AnalyticsData {
  traffic: TrafficData[];
  top_queries: TopQuery[];
  zero_result_queries: ZeroResultQuery[];
  kpis: {
    total_searches: number;
    total_sessions: number;
    avg_ctr: number;
    conversion_rate: number;
  };
}

export default function AnalyticsPage() {
  const router = useRouter();
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState<'7d' | '30d' | '90d'>('7d');

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    fetchAnalytics();
  }, [period, router]);

  const fetchAnalytics = async () => {
    setLoading(true);
    try {
      const endDate = new Date();
      const startDate = subDays(endDate, period === '7d' ? 7 : period === '30d' ? 30 : 90);

      const traffic = await api.getTraffic(
        format(startDate, 'yyyy-MM-dd'),
        format(endDate, 'yyyy-MM-dd')
      );

      // For now, use demo data until backend is fully integrated
      setData({
        traffic: generateDemoTraffic(period === '7d' ? 7 : period === '30d' ? 30 : 90),
        top_queries: [
          { query: 'OLED TV 55 inch', count: 124, ctr: 68.5, conversion_rate: 12.3 },
          { query: 'washing machine front load', count: 98, ctr: 72.1, conversion_rate: 15.8 },
          { query: 'refrigerator double door', count: 87, ctr: 65.2, conversion_rate: 11.2 },
          { query: 'air conditioner 1.5 ton', count: 76, ctr: 58.9, conversion_rate: 9.8 },
          { query: 'microwave oven convection', count: 64, ctr: 71.3, conversion_rate: 14.1 },
        ],
        zero_result_queries: [
          { query: 'smart fridge with camera', count: 12, last_searched: '2 hours ago' },
          { query: 'portable AC under 20000', count: 8, last_searched: '5 hours ago' },
          { query: 'dishwasher compact size', count: 6, last_searched: '1 day ago' },
        ],
        kpis: {
          total_searches: 1247,
          total_sessions: 892,
          avg_ctr: 67.8,
          conversion_rate: 12.4,
        },
      });
    } catch (err) {
      console.error('Failed to fetch analytics:', err);
    } finally {
      setLoading(false);
    }
  };

  const generateDemoTraffic = (days: number): TrafficData[] => {
    const data: TrafficData[] = [];
    const today = new Date();

    for (let i = days - 1; i >= 0; i--) {
      const date = subDays(today, i);
      data.push({
        date: format(date, 'MMM dd'),
        searches: Math.floor(Math.random() * 150) + 50,
        sessions: Math.floor(Math.random() * 100) + 30,
        clicks: Math.floor(Math.random() * 80) + 20,
      });
    }

    return data;
  };

  const handleLogout = () => {
    api.logout();
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-teal-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <button
                onClick={() => router.push('/dashboard')}
                className="text-sm text-gray-600 hover:text-gray-900 mb-2 flex items-center"
              >
                <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                </svg>
                Back to Dashboard
              </button>
              <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
              <p className="text-sm text-gray-600">Track search performance and user behavior</p>
            </div>
            <button
              onClick={handleLogout}
              className="px-4 py-2 text-sm text-gray-700 hover:text-gray-900 font-medium"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Period Selector */}
        <div className="mb-6 flex items-center justify-between">
          <div className="flex gap-2">
            <button
              onClick={() => setPeriod('7d')}
              className={`px-4 py-2 rounded-lg font-medium text-sm transition-colors ${
                period === '7d'
                  ? 'bg-teal-600 text-white'
                  : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
              }`}
            >
              Last 7 Days
            </button>
            <button
              onClick={() => setPeriod('30d')}
              className={`px-4 py-2 rounded-lg font-medium text-sm transition-colors ${
                period === '30d'
                  ? 'bg-teal-600 text-white'
                  : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
              }`}
            >
              Last 30 Days
            </button>
            <button
              onClick={() => setPeriod('90d')}
              className={`px-4 py-2 rounded-lg font-medium text-sm transition-colors ${
                period === '90d'
                  ? 'bg-teal-600 text-white'
                  : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
              }`}
            >
              Last 90 Days
            </button>
          </div>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-sm font-medium text-gray-600">Total Searches</p>
            <p className="mt-2 text-3xl font-bold text-gray-900">
              {data?.kpis.total_searches.toLocaleString()}
            </p>
            <p className="mt-1 text-sm text-green-600">+12.5% vs previous period</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-sm font-medium text-gray-600">Total Sessions</p>
            <p className="mt-2 text-3xl font-bold text-gray-900">
              {data?.kpis.total_sessions.toLocaleString()}
            </p>
            <p className="mt-1 text-sm text-green-600">+8.3% vs previous period</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-sm font-medium text-gray-600">Avg Click-Through Rate</p>
            <p className="mt-2 text-3xl font-bold text-gray-900">
              {data?.kpis.avg_ctr.toFixed(1)}%
            </p>
            <p className="mt-1 text-sm text-green-600">+3.2% vs previous period</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-sm font-medium text-gray-600">Conversion Rate</p>
            <p className="mt-2 text-3xl font-bold text-gray-900">
              {data?.kpis.conversion_rate.toFixed(1)}%
            </p>
            <p className="mt-1 text-sm text-red-600">-1.4% vs previous period</p>
          </div>
        </div>

        {/* Traffic Chart */}
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Traffic Over Time</h3>
          <ResponsiveContainer width="100%" height={350}>
            <AreaChart data={data?.traffic}>
              <defs>
                <linearGradient id="colorSearches" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#0d9488" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#0d9488" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="colorSessions" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="colorClicks" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#f59e0b" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="date" stroke="#6b7280" style={{ fontSize: '12px' }} />
              <YAxis stroke="#6b7280" style={{ fontSize: '12px' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#fff',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                  padding: '12px',
                }}
              />
              <Legend wrapperStyle={{ paddingTop: '20px' }} />
              <Area
                type="monotone"
                dataKey="searches"
                stroke="#0d9488"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#colorSearches)"
                name="Searches"
              />
              <Area
                type="monotone"
                dataKey="sessions"
                stroke="#3b82f6"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#colorSessions)"
                name="Sessions"
              />
              <Area
                type="monotone"
                dataKey="clicks"
                stroke="#f59e0b"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#colorClicks)"
                name="Clicks"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Top Queries and Zero Results Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Top Queries */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Search Queries</h3>
            <div className="space-y-4">
              {data?.top_queries.map((query, index) => (
                <div key={index} className="border-b border-gray-200 pb-3 last:border-0">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">{query.query}</p>
                      <p className="text-sm text-gray-600">{query.count} searches</p>
                    </div>
                    <span className="px-2 py-1 bg-teal-100 text-teal-800 text-xs font-medium rounded">
                      #{index + 1}
                    </span>
                  </div>
                  <div className="flex items-center gap-4 text-sm">
                    <div>
                      <span className="text-gray-600">CTR: </span>
                      <span className="font-medium text-gray-900">{query.ctr.toFixed(1)}%</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Conversion: </span>
                      <span className="font-medium text-gray-900">{query.conversion_rate.toFixed(1)}%</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Zero Result Queries */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Zero-Result Queries</h3>
            <p className="text-sm text-gray-600 mb-4">
              Queries that returned no results — opportunities to expand your catalog or improve search
            </p>
            <div className="space-y-4">
              {data?.zero_result_queries.length === 0 ? (
                <div className="text-center py-8">
                  <svg
                    className="w-12 h-12 text-green-500 mx-auto mb-3"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                    />
                  </svg>
                  <p className="text-gray-900 font-medium">All searches returned results!</p>
                  <p className="text-sm text-gray-600 mt-1">Your catalog coverage is excellent.</p>
                </div>
              ) : (
                data?.zero_result_queries.map((query, index) => (
                  <div key={index} className="border-b border-gray-200 pb-3 last:border-0">
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex-1">
                        <p className="font-medium text-gray-900">{query.query}</p>
                        <p className="text-sm text-gray-600">
                          {query.count} attempts • Last: {query.last_searched}
                        </p>
                      </div>
                    </div>
                    <button className="text-sm text-teal-600 hover:text-teal-700 font-medium">
                      Fix with Copilot →
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Conversion Funnel */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Conversion Funnel</h3>
          <div className="space-y-3">
            <div className="flex items-center">
              <div className="w-32 text-sm font-medium text-gray-700">Searches</div>
              <div className="flex-1 bg-gray-200 rounded-full h-8 relative overflow-hidden">
                <div
                  className="bg-teal-500 h-full flex items-center justify-end pr-3 text-white text-sm font-medium"
                  style={{ width: '100%' }}
                >
                  {data?.kpis.total_searches.toLocaleString()}
                </div>
              </div>
              <div className="w-20 text-right text-sm text-gray-600">100%</div>
            </div>

            <div className="flex items-center">
              <div className="w-32 text-sm font-medium text-gray-700">Clicks</div>
              <div className="flex-1 bg-gray-200 rounded-full h-8 relative overflow-hidden">
                <div
                  className="bg-blue-500 h-full flex items-center justify-end pr-3 text-white text-sm font-medium"
                  style={{ width: `${data?.kpis.avg_ctr}%` }}
                >
                  {Math.floor((data?.kpis.total_searches || 0) * ((data?.kpis.avg_ctr || 0) / 100)).toLocaleString()}
                </div>
              </div>
              <div className="w-20 text-right text-sm text-gray-600">{data?.kpis.avg_ctr.toFixed(1)}%</div>
            </div>

            <div className="flex items-center">
              <div className="w-32 text-sm font-medium text-gray-700">Conversions</div>
              <div className="flex-1 bg-gray-200 rounded-full h-8 relative overflow-hidden">
                <div
                  className="bg-amber-500 h-full flex items-center justify-end pr-3 text-white text-sm font-medium"
                  style={{ width: `${data?.kpis.conversion_rate}%` }}
                >
                  {Math.floor((data?.kpis.total_searches || 0) * ((data?.kpis.conversion_rate || 0) / 100)).toLocaleString()}
                </div>
              </div>
              <div className="w-20 text-right text-sm text-gray-600">{data?.kpis.conversion_rate.toFixed(1)}%</div>
            </div>
          </div>

          <div className="mt-6 p-4 bg-blue-50 rounded-lg">
            <p className="text-sm text-blue-900">
              <strong>Insight:</strong> Your CTR is strong at {data?.kpis.avg_ctr.toFixed(1)}%, but conversion drops
              significantly. Consider using the Copilot to optimize product relevance and recommendations.
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
