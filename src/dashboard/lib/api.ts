/**
 * Nexora Dashboard - API Client
 * Handles all communication with backend API
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  tenant: {
    id: string;
    slug: string;
    store_name: string;
    plan: string;
    onboarding_state: string;
  };
  user: {
    id: string;
    email: string;
    role: string;
  };
}

export interface ApiError {
  detail: string;
}

/**
 * API Client with automatic token management
 */
class ApiClient {
  private getToken(): string | null {
    if (typeof window === 'undefined') return null;
    const token = localStorage.getItem('access_token');
    console.log('🔑 Getting token:', token ? token.substring(0, 20) + '...' : 'NO TOKEN FOUND');
    return token;
  }

  private setToken(token: string) {
    if (typeof window === 'undefined') return;
    localStorage.setItem('access_token', token);
    console.log('✅ Token saved to localStorage:', token.substring(0, 20) + '...');
  }

  private clearToken() {
    if (typeof window === 'undefined') return;
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  /**
   * Generic fetch wrapper with auth
   */
  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const token = this.getToken();

    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    // Add auth header if token exists
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
    });

    // Parse response
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      // Only clear token and redirect on auth endpoints (not data fetch)
      if (response.status === 401 && (endpoint.includes('/auth/') || endpoint.includes('/login'))) {
        this.clearToken();
        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
      }
      throw new Error(data.detail || 'Request failed');
    }

    return data;
  }

  /**
   * Authentication
   */
  async signup(email: string, password: string, storeName: string): Promise<AuthResponse> {
    // Don't use this.request() to avoid auth header issues
    const response = await fetch(`${API_URL}/api/auth/signup`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        email,
        password,
        store_name: storeName,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Signup failed');
    }

    console.log('📝 Signup response:', { hasToken: !!data.access_token, email: data.user?.email });

    this.setToken(data.access_token);
    if (typeof window !== 'undefined') {
      localStorage.setItem('refresh_token', data.refresh_token);
    }

    return data;
  }

  async login(email: string, password: string): Promise<AuthResponse> {
    // Don't use this.request() to avoid auth header issues
    const response = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Login failed');
    }

    this.setToken(data.access_token);
    if (typeof window !== 'undefined') {
      localStorage.setItem('refresh_token', data.refresh_token);
    }

    return data;
  }

  logout() {
    this.clearToken();
    if (typeof window !== 'undefined') {
      window.location.href = '/login';
    }
  }

  /**
   * Analytics
   */
  async getOverview() {
    return this.request('/api/analytics/overview');
  }

  async getTraffic(startDate: string, endDate: string) {
    return this.request(
      `/api/analytics/traffic?start_date=${startDate}&end_date=${endDate}`
    );
  }

  async getTopQueries(limit: number = 10, period: string = '7d') {
    return this.request(`/api/analytics/top-queries?limit=${limit}&period=${period}`);
  }

  async getZeroResultQueries(limit: number = 10) {
    return this.request(`/api/analytics/zero-results?limit=${limit}`);
  }

  async getFunnel() {
    return this.request('/api/analytics/funnel');
  }

  /**
   * Settings
   */
  async getWorkspace() {
    return this.request('/api/settings/workspace');
  }

  async getApiKeys() {
    return this.request('/api/settings/api-keys');
  }

  async createApiKey(name: string, scopes: string[]) {
    return this.request('/api/settings/api-keys', {
      method: 'POST',
      body: JSON.stringify({ name, scopes }),
    });
  }

  /**
   * Team
   */
  async getTeamMembers() {
    return this.request('/api/team/members');
  }

  async inviteTeamMember(email: string, role: string) {
    return this.request('/api/team/invite', {
      method: 'POST',
      body: JSON.stringify({ email, role }),
    });
  }
}

export const api = new ApiClient();
