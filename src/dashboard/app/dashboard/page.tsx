'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { isAuthenticated, getCurrentUser } from '@/lib/auth';

interface Overview {
  searches_today: number;
  sessions_today: number;
  ctr: number;
  revenue_attributed: number;
}

export default function DashboardPage() {
  const router = useRouter();
  const [overview, setOverview] = useState<Overview | null>(null);
  const [loading, setLoading] = useState(true);
  const [user, setUser] = useState<any>(null);

  useEffect(() => {
    // Check authentication
    const authenticated = isAuthenticated();
    console.log('🔐 Dashboard - Is authenticated?', authenticated);

    if (!authenticated) {
      console.log('❌ Not authenticated, redirecting to login');
      router.push('/login');
      return;
    }

    const currentUser = getCurrentUser();
    console.log('👤 Current user:', currentUser);
    setUser(currentUser);

    // Set demo data immediately (API call will be added later)
    setOverview({
      searches_today: 0,
      sessions_today: 0,
      ctr: 0,
      revenue_attributed: 0,
    });
    setLoading(false);

    // Fetch overview data (optional - fails gracefully)
    api
      .getOverview()
      .then(setOverview)
      .catch((err) => {
        console.error('Failed to fetch overview:', err);
        // Keep demo data
      });
  }, [router]);

  const handleLogout = () => {
    api.logout();
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-teal-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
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
              <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
              {user && (
                <p className="text-sm text-gray-600">
                  {user.tenant.store_name || user.user.email}
                </p>
              )}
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
        {/* Welcome Message */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900">
            Welcome to Nexora! 🎉
          </h2>
          <p className="mt-2 text-gray-600">
            Your AI-powered search platform is ready. Let's get started with the onboarding.
          </p>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Searches Today</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">
                  {overview?.searches_today || 0}
                </p>
              </div>
              <div className="p-3 bg-blue-100 rounded-lg">
                <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Sessions</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">
                  {overview?.sessions_today || 0}
                </p>
              </div>
              <div className="p-3 bg-green-100 rounded-lg">
                <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Click-Through Rate</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">
                  {(overview?.ctr || 0).toFixed(1)}%
                </p>
              </div>
              <div className="p-3 bg-purple-100 rounded-lg">
                <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 15l-2 5L9 9l11 4-5 2zm0 0l5 5M7.188 2.239l.777 2.897M5.136 7.965l-2.898-.777M13.95 4.05l-2.122 2.122m-5.657 5.656l-2.12 2.122" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Revenue</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">
                  ₹{(overview?.revenue_attributed || 0).toLocaleString()}
                </p>
              </div>
              <div className="p-3 bg-amber-100 rounded-lg">
                <svg className="w-6 h-6 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-teal-500 hover:bg-teal-50 transition-all text-left">
              <div className="font-medium text-gray-900">Complete Onboarding</div>
              <div className="text-sm text-gray-600 mt-1">Upload your product catalog and configure features</div>
            </button>

            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-teal-500 hover:bg-teal-50 transition-all text-left">
              <div className="font-medium text-gray-900">Get API Key</div>
              <div className="text-sm text-gray-600 mt-1">Generate key to embed search widget</div>
            </button>

            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-teal-500 hover:bg-teal-50 transition-all text-left">
              <div className="font-medium text-gray-900">Invite Team</div>
              <div className="text-sm text-gray-600 mt-1">Add team members to collaborate</div>
            </button>
          </div>
        </div>

        {/* Getting Started Guide */}
        <div className="mt-8 bg-gradient-to-r from-teal-500 to-blue-500 rounded-lg shadow-lg p-6 text-white">
          <h3 className="text-xl font-bold mb-2">Getting Started 🚀</h3>
          <p className="mb-4 opacity-90">Follow these steps to go live:</p>
          <ol className="space-y-2">
            <li className="flex items-center">
              <span className="flex-shrink-0 w-6 h-6 bg-white text-teal-600 rounded-full flex items-center justify-center text-sm font-bold mr-3">1</span>
              <span>Upload your product catalog (CSV or connect Shopify)</span>
            </li>
            <li className="flex items-center">
              <span className="flex-shrink-0 w-6 h-6 bg-white text-teal-600 rounded-full flex items-center justify-center text-sm font-bold mr-3">2</span>
              <span>Configure search features and AI copilot</span>
            </li>
            <li className="flex items-center">
              <span className="flex-shrink-0 w-6 h-6 bg-white text-teal-600 rounded-full flex items-center justify-center text-sm font-bold mr-3">3</span>
              <span>Get your API key and embed widget on your website</span>
            </li>
            <li className="flex items-center">
              <span className="flex-shrink-0 w-6 h-6 bg-white text-teal-600 rounded-full flex items-center justify-center text-sm font-bold mr-3">4</span>
              <span>Monitor analytics and optimize with AI suggestions</span>
            </li>
          </ol>
        </div>
      </main>
    </div>
  );
}
