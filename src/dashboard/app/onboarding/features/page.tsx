'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

interface Feature {
  id: string;
  name: string;
  description: string;
  icon: string;
  enabled: boolean;
  tier: 'free' | 'pro' | 'enterprise';
}

export default function FeaturesPage() {
  const router = useRouter();
  const [features, setFeatures] = useState<Feature[]>([
    {
      id: 'hybrid_search',
      name: 'Hybrid Search',
      description: 'Combine semantic and keyword search for best results',
      icon: 'search',
      enabled: true,
      tier: 'free',
    },
    {
      id: 'recommendations',
      name: 'AI Recommendations',
      description: 'Show upsell and cross-sell suggestions',
      icon: 'sparkles',
      enabled: true,
      tier: 'free',
    },
    {
      id: 'voice_search',
      name: 'Voice Search',
      description: 'Enable voice-powered search with Sarvam AI',
      icon: 'microphone',
      enabled: false,
      tier: 'pro',
    },
    {
      id: 'zero_results_copilot',
      name: 'Zero-Results AI',
      description: 'Automatic suggestions when no results found',
      icon: 'lightbulb',
      enabled: true,
      tier: 'free',
    },
    {
      id: 'typo_tolerance',
      name: 'Typo Tolerance',
      description: 'Understand misspellings and typos',
      icon: 'pencil',
      enabled: true,
      tier: 'free',
    },
    {
      id: 'copilot',
      name: 'AI Copilot',
      description: 'Natural language commands to tune search',
      icon: 'robot',
      enabled: true,
      tier: 'pro',
    },
    {
      id: 'analytics',
      name: 'Advanced Analytics',
      description: 'Track search performance and user behavior',
      icon: 'chart',
      enabled: true,
      tier: 'free',
    },
    {
      id: 'multilingual',
      name: 'Multilingual Support',
      description: 'Search in multiple languages simultaneously',
      icon: 'globe',
      enabled: false,
      tier: 'pro',
    },
  ]);

  const toggleFeature = (id: string) => {
    setFeatures((prev) =>
      prev.map((feature) =>
        feature.id === id ? { ...feature, enabled: !feature.enabled } : feature
      )
    );
  };

  const handleContinue = () => {
    localStorage.setItem('onboarding_features', JSON.stringify(features));
    router.push('/onboarding/complete');
  };

  const getIcon = (iconName: string) => {
    const icons: { [key: string]: JSX.Element } = {
      search: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
        />
      ),
      sparkles: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z"
        />
      ),
      microphone: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"
        />
      ),
      lightbulb: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
        />
      ),
      pencil: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z"
        />
      ),
      robot: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
        />
      ),
      chart: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
        />
      ),
      globe: (
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
        />
      ),
    };
    return icons[iconName] || icons.search;
  };

  const getTierBadge = (tier: string) => {
    const badges: { [key: string]: { color: string; text: string } } = {
      free: { color: 'bg-green-100 text-green-800', text: 'Free' },
      pro: { color: 'bg-purple-100 text-purple-800', text: 'Pro' },
      enterprise: { color: 'bg-amber-100 text-amber-800', text: 'Enterprise' },
    };
    const badge = badges[tier] || badges.free;
    return (
      <span className={`text-xs font-medium px-2 py-1 rounded ${badge.color}`}>
        {badge.text}
      </span>
    );
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Configure Features</h1>
        <p className="text-gray-600">
          Enable the features you want for your search experience. You can change these anytime from your dashboard.
        </p>
      </div>

      {/* Feature Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        {features.map((feature) => (
          <div
            key={feature.id}
            className={`p-6 border-2 rounded-xl transition-all cursor-pointer ${
              feature.enabled
                ? 'border-teal-600 bg-teal-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
            onClick={() => toggleFeature(feature.id)}
          >
            <div className="flex items-start justify-between mb-4">
              <div
                className={`w-12 h-12 rounded-lg flex items-center justify-center ${
                  feature.enabled ? 'bg-teal-600' : 'bg-gray-200'
                }`}
              >
                <svg
                  className={`w-6 h-6 ${feature.enabled ? 'text-white' : 'text-gray-600'}`}
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  {getIcon(feature.icon)}
                </svg>
              </div>
              <div className="flex items-center gap-2">
                {getTierBadge(feature.tier)}
                <label className="relative inline-flex items-center cursor-pointer">
                  <input
                    type="checkbox"
                    checked={feature.enabled}
                    onChange={() => toggleFeature(feature.id)}
                    className="sr-only peer"
                    onClick={(e) => e.stopPropagation()}
                  />
                  <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-teal-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-teal-600"></div>
                </label>
              </div>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">{feature.name}</h3>
            <p className="text-sm text-gray-600">{feature.description}</p>
          </div>
        ))}
      </div>

      {/* Summary */}
      <div className="bg-gradient-to-r from-teal-50 to-blue-50 border border-teal-200 rounded-lg p-6 mb-8">
        <div className="flex items-start">
          <svg
            className="w-6 h-6 text-teal-600 mr-3 mt-0.5 flex-shrink-0"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
          <div>
            <p className="text-sm font-medium text-teal-900 mb-1">Features Selected</p>
            <p className="text-sm text-teal-800">
              You've enabled {features.filter((f) => f.enabled).length} out of {features.length}{' '}
              features. These will be active as soon as you complete onboarding.
            </p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <div className="flex items-center justify-between pt-6 border-t border-gray-200">
        <button
          onClick={() => router.back()}
          className="px-4 py-2 text-gray-600 hover:text-gray-900 font-medium flex items-center"
        >
          <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
          Back
        </button>
        <button
          onClick={handleContinue}
          className="px-6 py-3 bg-teal-600 text-white font-medium rounded-lg hover:bg-teal-700 transition-colors flex items-center"
        >
          Continue
          <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
          </svg>
        </button>
      </div>
    </div>
  );
}
