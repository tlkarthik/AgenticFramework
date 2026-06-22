'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function ConnectDataPage() {
  const router = useRouter();
  const [selectedMethod, setSelectedMethod] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const handleShopifyConnect = () => {
    setSelectedMethod('shopify');
    // In production, this would redirect to Shopify OAuth
    alert('Shopify OAuth integration will be implemented in production');
  };

  const handleCSVUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setSelectedMethod('csv');
    setUploading(true);

    // Simulate upload progress
    for (let i = 0; i <= 100; i += 10) {
      await new Promise((resolve) => setTimeout(resolve, 200));
      setUploadProgress(i);
    }

    setUploading(false);
    localStorage.setItem('onboarding_catalog_uploaded', 'true');
  };

  const handleSkip = () => {
    router.push('/onboarding/features');
  };

  const handleContinue = () => {
    if (selectedMethod) {
      router.push('/onboarding/features');
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Connect Your Product Catalog</h1>
        <p className="text-gray-600">
          Choose how you want to import your products. You can always add more data sources later.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Shopify Option */}
        <div
          className={`p-6 border-2 rounded-xl cursor-pointer transition-all ${
            selectedMethod === 'shopify'
              ? 'border-teal-600 bg-teal-50'
              : 'border-gray-200 hover:border-teal-300 hover:bg-gray-50'
          }`}
          onClick={handleShopifyConnect}
        >
          <div className="flex items-start justify-between mb-4">
            <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
              <svg className="w-8 h-8 text-green-600" fill="currentColor" viewBox="0 0 24 24">
                <path d="M16.5 3c-.54 0-1.05.08-1.5.24V2h-1.5v3.47c-.45.16-.88.38-1.26.66L11 5.5v1.76c-.45.44-.82.96-1.08 1.54L8.5 8.5v2.26c-.08.54-.12 1.1-.12 1.67 0 3.58 2.92 6.5 6.5 6.5s6.5-2.92 6.5-6.5S18.58 3 14.88 3zm0 11c-2.48 0-4.5-2.02-4.5-4.5S12.4 5 14.88 5s4.5 2.02 4.5 4.5-2.02 4.5-4.5 4.5z" />
              </svg>
            </div>
            {selectedMethod === 'shopify' && (
              <div className="w-6 h-6 bg-teal-600 rounded-full flex items-center justify-center">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            )}
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Connect Shopify</h3>
          <p className="text-sm text-gray-600 mb-4">
            Automatically sync your Shopify products. Updates in real-time whenever you add or change products.
          </p>
          <div className="flex items-center text-sm text-green-600 font-medium">
            <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            Recommended • Auto-sync
          </div>
        </div>

        {/* CSV Upload Option */}
        <div
          className={`p-6 border-2 rounded-xl transition-all ${
            selectedMethod === 'csv'
              ? 'border-teal-600 bg-teal-50'
              : 'border-gray-200 hover:border-teal-300 hover:bg-gray-50'
          }`}
        >
          <div className="flex items-start justify-between mb-4">
            <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
              <svg className="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                />
              </svg>
            </div>
            {selectedMethod === 'csv' && (
              <div className="w-6 h-6 bg-teal-600 rounded-full flex items-center justify-center">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            )}
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Upload CSV</h3>
          <p className="text-sm text-gray-600 mb-4">
            Upload a CSV file with your products. We'll process and embed them for search. Manual updates required.
          </p>

          {!uploading && !selectedMethod && (
            <label className="block">
              <input
                type="file"
                accept=".csv"
                onChange={handleCSVUpload}
                className="hidden"
              />
              <div className="cursor-pointer px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors text-center">
                Choose CSV File
              </div>
            </label>
          )}

          {uploading && (
            <div>
              <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
                <div
                  className="bg-blue-600 h-2 rounded-full transition-all"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
              <p className="text-sm text-gray-600">{uploadProgress}% - Embedding products...</p>
            </div>
          )}

          {selectedMethod === 'csv' && !uploading && (
            <div className="flex items-center text-sm text-green-600 font-medium">
              <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              Upload complete
            </div>
          )}
        </div>

        {/* Other Options Preview */}
        <div className="p-6 border-2 border-gray-200 rounded-xl opacity-60">
          <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mb-4">
            <svg className="w-8 h-8 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"
              />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">REST API</h3>
          <p className="text-sm text-gray-600 mb-4">
            Connect via REST API for custom integrations.
          </p>
          <div className="text-sm text-gray-500">Coming soon</div>
        </div>

        <div className="p-6 border-2 border-gray-200 rounded-xl opacity-60">
          <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center mb-4">
            <svg className="w-8 h-8 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M3 15a4 4 0 004 4h9a5 5 0 10-.1-9.999 5.002 5.002 0 10-9.78 2.096A4.001 4.001 0 003 15z"
              />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Google Merchant</h3>
          <p className="text-sm text-gray-600 mb-4">
            Sync from Google Merchant Center feed.
          </p>
          <div className="text-sm text-gray-500">Coming soon</div>
        </div>
      </div>

      {/* Info Box */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-8">
        <div className="flex items-start">
          <svg className="w-5 h-5 text-blue-600 mr-3 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
          <div>
            <p className="text-sm font-medium text-blue-900 mb-1">Required CSV Format</p>
            <p className="text-sm text-blue-800">
              Your CSV should include: <code className="bg-blue-100 px-1 py-0.5 rounded">sku</code>,{' '}
              <code className="bg-blue-100 px-1 py-0.5 rounded">title</code>,{' '}
              <code className="bg-blue-100 px-1 py-0.5 rounded">description</code>,{' '}
              <code className="bg-blue-100 px-1 py-0.5 rounded">price</code>,{' '}
              <code className="bg-blue-100 px-1 py-0.5 rounded">category</code>
            </p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <div className="flex items-center justify-between pt-6 border-t border-gray-200">
        <button
          onClick={handleSkip}
          className="px-4 py-2 text-gray-600 hover:text-gray-900 font-medium"
        >
          Skip for now
        </button>
        <button
          onClick={handleContinue}
          disabled={!selectedMethod}
          className={`px-6 py-3 font-medium rounded-lg transition-colors flex items-center ${
            selectedMethod
              ? 'bg-teal-600 text-white hover:bg-teal-700'
              : 'bg-gray-300 text-gray-500 cursor-not-allowed'
          }`}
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
