/**
 * Nexora Dashboard - Authentication Utilities
 */

export interface User {
  id: string;
  email: string;
  role: string;
}

export interface Tenant {
  id: string;
  slug: string;
  store_name: string;
  plan: string;
  onboarding_state: string;
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated(): boolean {
  if (typeof window === 'undefined') return false;
  return !!localStorage.getItem('access_token');
}

/**
 * Get current user from token
 */
export function getCurrentUser(): { user: User; tenant: Tenant } | null {
  if (typeof window === 'undefined') return null;

  const token = localStorage.getItem('access_token');
  if (!token) return null;

  try {
    // Decode JWT (simple base64 decode, no verification needed client-side)
    const payload = JSON.parse(atob(token.split('.')[1]));

    return {
      user: {
        id: payload.sub,
        email: payload.email || '',
        role: payload.role,
      },
      tenant: {
        id: payload.tenant_id,
        slug: payload.tenant_slug,
        store_name: '',
        plan: payload.plan,
        onboarding_state: '',
      },
    };
  } catch (error) {
    return null;
  }
}

/**
 * Check if user has required role
 */
export function hasRole(requiredRoles: string[]): boolean {
  const current = getCurrentUser();
  if (!current) return false;

  return requiredRoles.includes(current.user.role);
}

/**
 * Check if onboarding is complete
 */
export function isOnboardingComplete(): boolean {
  const current = getCurrentUser();
  if (!current) return false;

  // Onboarding states: signup, workspace, catalog, features, complete
  return current.tenant.onboarding_state === 'complete';
}
