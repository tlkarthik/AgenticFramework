'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';

export default function CompletePage() {
  const router = useRouter();
  const [healthScore] = useState(91);
  const [animateScore, setAnimateScore] = useState(0);

  useEffect(() => {
    // Animate health score
    const timer = setInterval(() => {
      setAnimateScore((prev) => {
        if (prev >= healthScore) {
          clearInterval(timer);
          return healthScore;
        }
        return prev + 1;
      });
    }, 20);

    return () => clearInterval(timer);
  }, [healthScore]);

  const handleOpenDashboard = () => {
    // Mark onboarding as complete
    localStorage.setItem('onboarding_complete', 'true');
    router.push('/dashboard');
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8">
      {/* Celebration Header */}
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-teal-400 to-blue-500 rounded-full mb-4 animate-bounce">
          <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M5 13l4 4L19 7"
            />
          </svg>
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">You're All Set! 🎉</h1>
        <p className="text-gray-600">
          Your AI-powered search is ready. Let's see how everything looks.
        </p>
      </div>

      {/* Health Score */}
      <div className="bg-gradient-to-br from-teal-50 to-blue-50 border-2 border-teal-200 rounded-2xl p-8 mb-8">
        <div className="text-center">
          <p className="text-sm font-medium text-gray-600 mb-4">Search Health Score</p>
          <div className="relative inline-flex items-center justify-center">
            <svg className="w-40 h-40 transform -rotate-90">
              <circle
                cx="80"
                cy="80"
                r="70"
                stroke="currentColor"
                strokeWidth="12"
                fill="none"
                className="text-gray-200"
              />
              <circle
                cx="80"
                cy="80"
                r="70"
                stroke="currentColor"
                strokeWidth="12"
                fill="none"
                strokeDasharray={`${2 * Math.PI * 70}`}
                strokeDashoffset={`${2 * Math.PI * 70 * (1 - animateScore / 100)}`}
                className="text-teal-600 transition-all duration-1000"
                strokeLinecap="round"
              />
            </svg>
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="text-center">
                <div className="text-5xl font-bold text-gray-900">{animateScore}</div>
                <div className="text-sm text-gray-600">/ 100</div>
              </div>
            </div>
          </div>
          <p className="mt-4 text-sm text-gray-700">
            Excellent! Your catalog is indexed and search is optimized.
          </p>
        </div>
      </div>

      {/* What's Working */}
      <div className="mb-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">What's Working</h3>
        <div className="space-y-3">
          <div className="flex items-start p-4 bg-green-50 border border-green-200 rounded-lg">
            <svg
              className="w-5 h-5 text-green-600 mr-3 mt-0.5 flex-shrink-0"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <div>
              <p className="font-medium text-green-900">Catalog Embedded</p>
              <p className="text-sm text-green-800">All products vectorized and ready for semantic search</p>
            </div>
          </div>

          <div className="flex items-start p-4 bg-green-50 border border-green-200 rounded-lg">
            <svg
              className="w-5 h-5 text-green-600 mr-3 mt-0.5 flex-shrink-0"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <div>
              <p className="font-medium text-green-900">Hybrid Search Active</p>
              <p className="text-sm text-green-800">Combining semantic + keyword search for best results</p>
            </div>
          </div>

          <div className="flex items-start p-4 bg-green-50 border border-green-200 rounded-lg">
            <svg
              className="w-5 h-5 text-green-600 mr-3 mt-0.5 flex-shrink-0"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <div>
              <p className="font-medium text-green-900">AI Copilot Ready</p>
              <p className="text-sm text-green-800">Natural language tuning available in dashboard</p>
            </div>
          </div>

          <div className="flex items-start p-4 bg-green-50 border border-green-200 rounded-lg">
            <svg
              className="w-5 h-5 text-green-600 mr-3 mt-0.5 flex-shrink-0"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <div>
              <p className="font-medium text-green-900">Analytics Tracking</p>
              <p className="text-sm text-green-800">Search events and conversions being recorded</p>
            </div>
          </div>
        </div>
      </div>

      {/* Next Steps */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-8">
        <h3 className="text-lg font-semibold text-blue-900 mb-3">Next Steps</h3>
        <ol className="space-y-2 text-sm text-blue-800">
          <li className="flex items-start">
            <span className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold mr-3 mt-0.5">
              1
            </span>
            <span>Get your API key from Settings → API Keys</span>
          </li>
          <li className="flex items-start">
            <span className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold mr-3 mt-0.5">
              2
            </span>
            <span>Copy the widget embed code and add it to your website</span>
          </li>
          <li className="flex items-start">
            <span className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold mr-3 mt-0.5">
              3
            </span>
            <span>Test search on your site and monitor analytics</span>
          </li>
          <li className="flex items-start">
            <span className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold mr-3 mt-0.5">
              4
            </span>
            <span>Use AI Copilot to tune search based on user behavior</span>
          </li>
        </ol>
      </div>

      {/* CTA Button */}
      <button
        onClick={handleOpenDashboard}
        className="w-full py-4 bg-gradient-to-r from-teal-600 to-blue-600 text-white font-semibold rounded-lg hover:from-teal-700 hover:to-blue-700 transition-all transform hover:scale-105 flex items-center justify-center"
      >
        <span>Open Dashboard</span>
        <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
        </svg>
      </button>

      {/* Trust Message */}
      <div className="mt-6 text-center">
        <p className="text-sm text-gray-500">
          <svg className="inline w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"
            />
          </svg>
          Your data is encrypted and DPDP compliant
        </p>
      </div>
    </div>
  );
}
