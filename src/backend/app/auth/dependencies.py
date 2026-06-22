"""
Nexora Production - FastAPI Auth Dependencies
Dependency injection for tenant context and RBAC enforcement.
"""

from typing import Optional
from functools import wraps

from fastapi import Depends, HTTPException, Header, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.auth.jwt_handler import TenantContext, extract_tenant_context
from app.auth.api_keys import validate_api_key_cached


async def get_current_tenant_jwt(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
) -> TenantContext:
    """
    Extract tenant context from JWT (Bearer token).

    Used by dashboard/admin API endpoints.

    Args:
        authorization: Authorization header "Bearer <token>"
        db: Database session

    Returns:
        TenantContext with user_id, role, tenant info

    Raises:
        401: Missing or invalid token
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract token from "Bearer <token>"
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Expected: Bearer <token>",
        )

    token = parts[1]

    try:
        tenant_context = extract_tenant_context(token)
        return tenant_context
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation failed: {str(e)}",
        )


async def get_current_tenant_api_key(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
) -> TenantContext:
    """
    Extract tenant context from API key.

    Used by consumer widget endpoints (/v1/search, /v1/click).

    Args:
        x_api_key: X-API-Key header with full key
        db: Database session

    Returns:
        TenantContext with tenant info (no user_id or role)

    Raises:
        401: Missing or invalid API key
    """
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-API-Key header",
        )

    tenant_context = await validate_api_key_cached(x_api_key, db)

    if not tenant_context:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired API key",
        )

    return tenant_context


async def get_current_tenant(
    authorization: Optional[str] = Header(None),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
) -> TenantContext:
    """
    Extract tenant context from EITHER JWT or API key.

    Try JWT first (for dashboard), fallback to API key (for widget).

    This is the universal dependency for tenant-scoped endpoints.

    Usage:
        @app.get("/api/analytics")
        async def analytics(tenant: TenantContext = Depends(get_current_tenant)):
            # tenant.tenant_id, tenant.slug, tenant.role available
    """
    # Try JWT first
    if authorization:
        try:
            return await get_current_tenant_jwt(authorization, db)
        except HTTPException:
            pass  # Try API key next

    # Try API key
    if x_api_key:
        try:
            return await get_current_tenant_api_key(x_api_key, db)
        except HTTPException:
            pass

    # Neither worked
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required. Provide either Authorization header (JWT) or X-API-Key header.",
    )


# ============================================================================
# RBAC Enforcement Decorators
# ============================================================================


def require_role(*allowed_roles: str):
    """
    Decorator to enforce role-based access control.

    Usage:
        @app.post("/team/invite")
        @require_role("owner", "manager")
        async def invite(tenant: TenantContext = Depends(get_current_tenant)):
            # Only owners and managers can reach this endpoint
    """

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, tenant: TenantContext, **kwargs):
            if not tenant.role:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="API keys cannot access this endpoint. User authentication required.",
                )

            if tenant.role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Insufficient permissions. Required roles: {', '.join(allowed_roles)}",
                )

            return await func(*args, tenant=tenant, **kwargs)

        return wrapper

    return decorator


def require_owner(func):
    """
    Decorator to enforce owner-only access.

    Usage:
        @app.delete("/workspace")
        @require_owner
        async def delete_workspace(tenant: TenantContext = Depends(get_current_tenant)):
            # Only owner can delete workspace
    """
    return require_role("owner")(func)


def require_copilot_access(func):
    """
    Decorator to enforce copilot access (owner or manager).

    Usage:
        @app.post("/copilot/chat")
        @require_copilot_access
        async def copilot_chat(tenant: TenantContext = Depends(get_current_tenant)):
            # Only owner/manager can use copilot
    """
    return require_role("owner", "manager")(func)


def require_analytics_access(func):
    """
    Decorator to enforce analytics access (owner, manager, analyst).

    Usage:
        @app.get("/analytics/traffic")
        @require_analytics_access
        async def traffic(tenant: TenantContext = Depends(get_current_tenant)):
            # Owner, manager, analyst can view analytics
    """
    return require_role("owner", "manager", "analyst")(func)


# ============================================================================
# Consent Enforcement (DPDP Compliance)
# ============================================================================


async def verify_dpdp_consent(
    x_consent_token: Optional[str] = Header(None, alias="X-Consent-Token"),
) -> bool:
    """
    Verify DPDP consent before processing search.

    Widget MUST send X-Consent-Token with consent timestamp.

    Args:
        x_consent_token: ISO datetime when user accepted consent

    Returns:
        True if consent valid

    Raises:
        451: Consent required (HTTP 451 Unavailable For Legal Reasons)
    """
    if not x_consent_token:
        raise HTTPException(
            status_code=status.HTTP_451_UNAVAILABLE_FOR_LEGAL_REASONS,
            detail="Consent required before search. User must accept DPDP notice.",
        )

    # Validate consent token format (ISO datetime)
    from datetime import datetime

    try:
        consent_date = datetime.fromisoformat(x_consent_token.replace("Z", "+00:00"))

        # Consent must be recent (within 1 year per DPDP)
        age_days = (datetime.utcnow() - consent_date).days
        if age_days > 365:
            raise HTTPException(
                status_code=status.HTTP_451_UNAVAILABLE_FOR_LEGAL_REASONS,
                detail="Consent expired. User must re-accept DPDP notice.",
            )

        return True

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid X-Consent-Token format. Expected ISO datetime.",
        )


# ============================================================================
# Rate Limiting (by tenant)
# ============================================================================

from collections import defaultdict
from datetime import datetime, timedelta

# In-memory rate limit tracking (move to Redis for production scaling)
_rate_limit_tracker: dict[str, list[datetime]] = defaultdict(list)


async def check_rate_limit(
    tenant: TenantContext = Depends(get_current_tenant),
    window_seconds: int = 60,
    max_requests: int = 100,
) -> bool:
    """
    Check tenant rate limit.

    Default: 100 requests per 60 seconds per tenant.

    Args:
        tenant: Current tenant context
        window_seconds: Time window for rate limit
        max_requests: Max requests allowed in window

    Returns:
        True if within limit

    Raises:
        429: Too many requests
    """
    tenant_key = str(tenant.tenant_id)
    now = datetime.utcnow()
    cutoff = now - timedelta(seconds=window_seconds)

    # Clean old entries
    _rate_limit_tracker[tenant_key] = [
        ts for ts in _rate_limit_tracker[tenant_key] if ts > cutoff
    ]

    # Check limit
    if len(_rate_limit_tracker[tenant_key]) >= max_requests:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Max {max_requests} requests per {window_seconds}s.",
            headers={"Retry-After": str(window_seconds)},
        )

    # Record this request
    _rate_limit_tracker[tenant_key].append(now)
    return True
