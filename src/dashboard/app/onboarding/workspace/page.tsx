'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function WorkspacePage() {
  const router = useRouter();
  const [formData, setFormData] = useState({
    store_name: '',
    industry: 'electronics',
    region: 'mumbai',
    language: 'en',
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    // Save to localStorage for now (in production, this would be a backend call)
    localStorage.setItem('onboarding_workspace', JSON.stringify(formData));

    // Navigate to next step
    router.push('/onboarding/connect');
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Create Your Workspace</h1>
        <p className="text-gray-600">
          Let's start by setting up your store information. This helps us customize the search experience for your customers.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Store Name */}
        <div>
          <label htmlFor="store_name" className="block text-sm font-medium text-gray-700 mb-2">
            Store Name *
          </label>
          <input
            type="text"
            id="store_name"
            required
            value={formData.store_name}
            onChange={(e) => setFormData({ ...formData, store_name: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-transparent"
            placeholder="e.g., LG Electronics India"
          />
          <p className="mt-1 text-sm text-gray-500">
            This will be displayed on your dashboard and in communications.
          </p>
        </div>

        {/* Industry */}
        <div>
          <label htmlFor="industry" className="block text-sm font-medium text-gray-700 mb-2">
            Industry *
          </label>
          <select
            id="industry"
            value={formData.industry}
            onChange={(e) => setFormData({ ...formData, industry: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-transparent"
          >
            <option value="electronics">Electronics & Appliances</option>
            <option value="fashion">Fashion & Apparel</option>
            <option value="home">Home & Living</option>
            <option value="beauty">Beauty & Personal Care</option>
            <option value="sports">Sports & Fitness</option>
            <option value="books">Books & Media</option>
            <option value="grocery">Grocery & Food</option>
            <option value="other">Other</option>
          </select>
          <p className="mt-1 text-sm text-gray-500">
            We'll optimize search algorithms based on your industry.
          </p>
        </div>

        {/* Region */}
        <div>
          <label htmlFor="region" className="block text-sm font-medium text-gray-700 mb-2">
            Primary Region *
          </label>
          <select
            id="region"
            value={formData.region}
            onChange={(e) => setFormData({ ...formData, region: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-transparent"
          >
            <option value="mumbai">India (Mumbai)</option>
            <option value="dubai">UAE (Dubai)</option>
            <option value="riyadh">Saudi Arabia (Riyadh)</option>
            <option value="singapore">Singapore</option>
            <option value="bangalore">India (Bangalore)</option>
            <option value="delhi">India (Delhi)</option>
          </select>
          <p className="mt-1 text-sm text-gray-500">
            This affects data residency, currency, and local language support.
          </p>
        </div>

        {/* Language */}
        <div>
          <label htmlFor="language" className="block text-sm font-medium text-gray-700 mb-2">
            Primary Language *
          </label>
          <select
            id="language"
            value={formData.language}
            onChange={(e) => setFormData({ ...formData, language: e.target.value })}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-transparent"
          >
            <option value="en">English</option>
            <option value="hi">Hindi (हिन्दी)</option>
            <option value="ar">Arabic (العربية)</option>
            <option value="ta">Tamil (தமிழ்)</option>
            <option value="te">Telugu (తెలుగు)</option>
            <option value="mr">Marathi (मराठी)</option>
          </select>
          <p className="mt-1 text-sm text-gray-500">
            You can add more languages later. This is your default.
          </p>
        </div>

        {/* Submit Button */}
        <div className="flex items-center justify-between pt-6 border-t border-gray-200">
          <div className="text-sm text-gray-500">
            <svg className="inline w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"
              />
            </svg>
            Your data is encrypted and secure
          </div>
          <button
            type="submit"
            className="px-6 py-3 bg-teal-600 text-white font-medium rounded-lg hover:bg-teal-700 transition-colors flex items-center"
          >
            Continue
            <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </button>
        </div>
      </form>
    </div>
  );
}
