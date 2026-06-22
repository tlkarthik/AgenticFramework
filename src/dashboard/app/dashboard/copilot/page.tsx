'use client';

import { useEffect, useState, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { isAuthenticated } from '@/lib/auth';
import { api } from '@/lib/api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface ActiveAdjustment {
  id: string;
  type: string;
  description: string;
  impact: string;
  created_at: string;
}

export default function CopilotPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [sending, setSending] = useState(false);
  const [activeAdjustments, setActiveAdjustments] = useState<ActiveAdjustment[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const suggestedPrompts = [
    "Boost 'OLED TV' products in search results",
    "Add synonym: 'fridge' → 'refrigerator'",
    "Show trending products from last 7 days",
  ];

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    // Initialize with welcome message
    setMessages([
      {
        id: '1',
        role: 'assistant',
        content: "Hi! I'm your AI search assistant. I can help you optimize search results, add synonyms, boost products, and analyze user behavior. What would you like to do?",
        timestamp: new Date(),
      },
    ]);

    setActiveAdjustments([
      {
        id: '1',
        type: 'boost',
        description: 'Boost "OLED TV" products by 2x',
        impact: '+45% CTR on OLED queries',
        created_at: '2 days ago',
      },
      {
        id: '2',
        type: 'synonym',
        description: 'Added synonym: "AC" → "air conditioner"',
        impact: '12 more searches handled',
        created_at: '1 week ago',
      },
    ]);

    setLoading(false);
  }, [router]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMessage.trim() || sending) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: inputMessage,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputMessage('');
    setSending(true);

    // Simulate AI response
    setTimeout(() => {
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: generateResponse(inputMessage),
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, assistantMessage]);
      setSending(false);
    }, 1500);
  };

  const generateResponse = (input: string): string => {
    const lowerInput = input.toLowerCase();

    if (lowerInput.includes('boost') || lowerInput.includes('promote')) {
      return "I'll boost those products in search results. This will increase their ranking by 2x for the next 7 days. The change will affect approximately 120 searches per day. Would you like me to apply this?";
    }

    if (lowerInput.includes('synonym')) {
      return "I've added that synonym mapping. Users searching for either term will now see the same results. This should improve search coverage by about 8-12%.";
    }

    if (lowerInput.includes('trending') || lowerInput.includes('popular')) {
      return "Here are the top trending products from the last 7 days:\n\n1. OLED TV 55-inch (124 searches, +45% vs prev week)\n2. Front-load Washing Machine (98 searches, +32%)\n3. Double Door Refrigerator (87 searches, +28%)\n\nWould you like me to create a 'Trending Now' collection?";
    }

    if (lowerInput.includes('zero') || lowerInput.includes('no result')) {
      return "I found 3 queries with zero results in the last 7 days:\n\n1. 'smart fridge with camera' (12 searches)\n2. 'portable AC under 20000' (8 searches)\n3. 'dishwasher compact size' (6 searches)\n\nThese represent product gaps in your catalog. Would you like suggestions for similar products to add?";
    }

    return "I understand you want to optimize search. Could you be more specific? For example:\n\n• 'Boost [product name]' - increase product ranking\n• 'Add synonym [word] → [word]' - map search terms\n• 'Show trending products' - see what's popular\n• 'Fix zero-result queries' - address search gaps";
  };

  const handleSuggestedPrompt = (prompt: string) => {
    setInputMessage(prompt);
  };

  const handleLogout = () => {
    api.logout();
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-teal-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading copilot...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 flex-shrink-0">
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
              <h1 className="text-2xl font-bold text-gray-900">AI Copilot</h1>
              <p className="text-sm text-gray-600">Natural language commands to tune your search</p>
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
      <div className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 flex gap-8">
        {/* Chat Area */}
        <div className="flex-1 flex flex-col bg-white rounded-lg shadow">
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] rounded-lg p-4 ${
                    message.role === 'user'
                      ? 'bg-teal-600 text-white'
                      : 'bg-gray-100 text-gray-900'
                  }`}
                >
                  {message.role === 'assistant' && (
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-6 h-6 bg-teal-600 rounded-full flex items-center justify-center">
                        <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                          />
                        </svg>
                      </div>
                      <span className="text-xs font-medium text-gray-600">AI Copilot</span>
                    </div>
                  )}
                  <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                  <p
                    className={`text-xs mt-2 ${
                      message.role === 'user' ? 'text-teal-100' : 'text-gray-500'
                    }`}
                  >
                    {message.timestamp.toLocaleTimeString()}
                  </p>
                </div>
              </div>
            ))}

            {sending && (
              <div className="flex justify-start">
                <div className="bg-gray-100 rounded-lg p-4">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="border-t border-gray-200 p-4">
            {/* Suggested Prompts */}
            {messages.length <= 1 && (
              <div className="mb-4">
                <p className="text-xs text-gray-500 mb-2">Suggested prompts:</p>
                <div className="flex flex-wrap gap-2">
                  {suggestedPrompts.map((prompt, index) => (
                    <button
                      key={index}
                      onClick={() => handleSuggestedPrompt(prompt)}
                      className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-700 text-sm rounded-full transition-colors"
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Input Form */}
            <form onSubmit={handleSendMessage} className="flex gap-2">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="Type a command or ask a question..."
                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-transparent"
                disabled={sending}
              />
              <button
                type="submit"
                disabled={sending || !inputMessage.trim()}
                className="px-6 py-3 bg-teal-600 text-white font-medium rounded-lg hover:bg-teal-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
                  />
                </svg>
              </button>
            </form>
          </div>
        </div>

        {/* Sidebar - Active Adjustments */}
        <div className="w-80 flex-shrink-0">
          <div className="bg-white rounded-lg shadow p-6 sticky top-8">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Active Adjustments</h3>

            {activeAdjustments.length === 0 ? (
              <div className="text-center py-8">
                <svg
                  className="w-12 h-12 text-gray-300 mx-auto mb-3"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                  />
                </svg>
                <p className="text-sm text-gray-600">No active adjustments</p>
                <p className="text-xs text-gray-500 mt-1">Use Copilot to create rules</p>
              </div>
            ) : (
              <div className="space-y-3">
                {activeAdjustments.map((adjustment) => (
                  <div key={adjustment.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-start justify-between mb-2">
                      <span
                        className={`text-xs font-medium px-2 py-1 rounded ${
                          adjustment.type === 'boost'
                            ? 'bg-purple-100 text-purple-800'
                            : 'bg-blue-100 text-blue-800'
                        }`}
                      >
                        {adjustment.type}
                      </span>
                      <button className="text-gray-400 hover:text-gray-600">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      </button>
                    </div>
                    <p className="text-sm text-gray-900 mb-1">{adjustment.description}</p>
                    <p className="text-xs text-green-600 mb-2">{adjustment.impact}</p>
                    <p className="text-xs text-gray-500">{adjustment.created_at}</p>
                  </div>
                ))}
              </div>
            )}

            {/* Quick Actions */}
            <div className="mt-6 pt-6 border-t border-gray-200">
              <p className="text-sm font-medium text-gray-700 mb-3">Quick Actions</p>
              <div className="space-y-2">
                <button
                  onClick={() => setInputMessage('Show trending products from last 7 days')}
                  className="w-full text-left px-3 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  📈 View trending products
                </button>
                <button
                  onClick={() => setInputMessage('Show zero-result queries')}
                  className="w-full text-left px-3 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  🔍 Fix zero-result queries
                </button>
                <button
                  onClick={() => setInputMessage('Analyze search performance')}
                  className="w-full text-left px-3 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  📊 Analyze performance
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
