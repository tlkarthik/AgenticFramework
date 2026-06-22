"""
Nexora Production - JWT Authentication
Token generation and verification with tenant context.
"""

from datetime import datetime, timedelta
from typing import Optional
import uuid

from jose import jwt, JWTError
from fastapi import HTTPException, status

from app.core.config import get_settings

settings = get_settings()


class TenantContext:
    """
    Tenant context extracted from JWT or API key.

    Passed through every request handler via dependency injection.
    """

    def __init__(
        self,
        tenant_id: uuid.UUID,
        tenant_slug: str,
        user_id: Optional[uuid.UUID] = None,
        role: Optional[str] = None,
        plan: str = "trial",
    ):
        self.tenant_id = tenant_id
        self.tenant_slug = tenant_slug
        self.user_id = user_id
        self.role = role
        self.plan = plan

    def has_role(self, *allowed_roles: str) -> bool:
        """Check if user has one of the allowed roles."""
        return self.role in allowed_roles

    def is_owner(self) -> bool:
        """Check if user is tenant owner."""
        return self.role == "owner"

    def can_manage_team(self) -> bool:
        """Check if user can invite/remove team members."""
        return self.role in ("owner", "manager")

    def can_use_copilot(self) -> bool:
        """Check if user has copilot access."""
        return self.role in ("owner", "manager")

    def can_access_analytics(self) -> bool:
        """Check if user can view analytics."""
        return self.role in ("owner", "manager", "analyst")

    def can_manage_api_keys(self) -> bool:
        """Check if user can create/revoke API keys."""
        return self.role in ("owner", "developer")


def create_access_token(
    tenant_id: uuid.UUID,
    tenant_slug: str,
    user_id: uuid.UUID,
    role: str,
    plan: str = "trial",
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create JWT access token with tenant context.

    Args:
        tenant_id: Tenant UUID
        tenant_slug: Tenant URL slug
        user_id: Team member UUID
        role: User role (owner, manager, analyst, developer)
        plan: Subscription plan
        expires_delta: Custom expiry (default: from config)

    Returns:
        JWT token string

    Token payload:
        {
            "sub": "user_uuid",
            "tenant_id": "tenant_uuid",
            "tenant_slug": "lg_electronics",
            "role": "owner",
            "plan": "enterprise",
            "exp": 1735689600
        }
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    expire = datetime.utcnow() + expires_delta

    payload = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "tenant_slug": tenant_slug,
        "role": role,
        "plan": plan,
        "exp": expire.timestamp(),
        "iat": datetime.utcnow().timestamp(),
        "type": "access",
    }

    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token


def create_refresh_token(user_id: uuid.UUID) -> str:
    """
    Create JWT refresh token for long-lived sessions.

    Refresh tokens are used to generate new access tokens without re-login.
    They contain minimal information for security.
    """
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)

    payload = {
        "sub": str(user_id),
        "exp": expire.timestamp(),
        "iat": datetime.utcnow().timestamp(),
        "type": "refresh",
    }

    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token


def verify_token(token: str) -> dict:
    """
    Verify and decode JWT token.

    Args:
        token: JWT string

    Returns:
        Decoded payload dict

    Raises:
        HTTPException: If token is invalid, expired, or malformed
    """
    try:
        # Decode JWT with options
        # Note: python-jose validates expiry automatically
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        # Validate required fields
        if "sub" not in payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing subject",
            )

        return payload

    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
        )


def extract_tenant_context(token: str) -> TenantContext:
    """
    Extract tenant context from JWT.

    Args:
        token: JWT string (without "Bearer " prefix)

    Returns:
        TenantContext object with tenant_id, slug, role, etc.

    Raises:
        HTTPException: If token is invalid or missing tenant info
    """
    payload = verify_token(token)

    # Validate tenant fields
    tenant_id = payload.get("tenant_id")
    tenant_slug = payload.get("tenant_slug")

    if not tenant_id or not tenant_slug:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing tenant context",
        )

    return TenantContext(
        tenant_id=uuid.UUID(tenant_id),
        tenant_slug=tenant_slug,
        user_id=uuid.UUID(payload["sub"]),
        role=payload.get("role"),
        plan=payload.get("plan", "trial"),
    )
