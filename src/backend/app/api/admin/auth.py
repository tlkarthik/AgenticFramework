"""
Nexora Production - Authentication API
Login, signup, OAuth for dashboard users.
"""

from typing import Optional
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.models import Tenant, TeamMember
from app.auth.jwt_handler import (
    create_access_token,
    create_refresh_token,
    verify_token,
    TenantContext,
)

settings = get_settings()
router = APIRouter()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class SignupRequest(BaseModel):
    """Signup request body."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    store_name: str = Field(..., min_length=2, max_length=100)
    industry: Optional[str] = None
    region: str = Field(default="mumbai", description="mumbai, dubai, riyadh")


class LoginRequest(BaseModel):
    """Login request body."""
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Authentication response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    tenant: dict
    user: dict


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


# ============================================================================
# SIGNUP ENDPOINT
# ============================================================================

@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    body: SignupRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Create new tenant account (self-service signup).

    Creates:
    1. New tenant with slug derived from store name
    2. Owner team member with provided credentials
    3. JWT tokens for immediate login

    Args:
        body: Signup details (email, password, store name)
        db: Database session

    Returns:
        AuthResponse with tokens and tenant/user info

    Raises:
        409: Email already registered
    """
    # Check if email already exists
    stmt = select(TeamMember).where(TeamMember.email == body.email)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # Generate tenant slug from store name
    slug = _generate_slug(body.store_name)

    # Check if slug already taken
    stmt = select(Tenant).where(Tenant.slug == slug)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        # Add random suffix to make unique
        import random
        slug = f"{slug}_{random.randint(1000, 9999)}"

    # Create tenant
    from app.core.config import get_collection_name

    tenant = Tenant(
        slug=slug,
        store_name=body.store_name,
        industry=body.industry,
        region=body.region,
        onboarding_state="signup",
        plan="trial",
        qdrant_collection_name=get_collection_name(slug),
    )
    db.add(tenant)
    await db.flush()  # Get tenant.id

    # Hash password
    password_hash = bcrypt.hashpw(body.password.encode(), bcrypt.gensalt()).decode()

    # Create owner team member
    team_member = TeamMember(
        tenant_id=tenant.id,
        email=body.email,
        password_hash=password_hash,
        role="owner",
        accepted_at=datetime.utcnow(),
    )
    db.add(team_member)
    await db.commit()

    # Generate tokens
    access_token = create_access_token(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        user_id=team_member.id,
        role="owner",
        plan=tenant.plan,
    )

    refresh_token = create_refresh_token(user_id=team_member.id)

    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        tenant={
            "id": str(tenant.id),
            "slug": tenant.slug,
            "store_name": tenant.store_name,
            "plan": tenant.plan,
            "onboarding_state": tenant.onboarding_state,
        },
        user={
            "id": str(team_member.id),
            "email": team_member.email,
            "role": team_member.role,
        },
    )


# ============================================================================
# LOGIN ENDPOINT
# ============================================================================

@router.post("/login", response_model=AuthResponse)
async def login(
    body: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Login with email and password.

    Args:
        body: Login credentials
        db: Database session

    Returns:
        AuthResponse with tokens and tenant/user info

    Raises:
        401: Invalid credentials
    """
    # Find user by email
    stmt = (
        select(TeamMember, Tenant)
        .join(Tenant, TeamMember.tenant_id == Tenant.id)
        .where(TeamMember.email == body.email)
    )
    result = await db.execute(stmt)
    row = result.first()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    team_member, tenant = row

    # Verify password
    if not team_member.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="This account uses OAuth. Please login with Google.",
        )

    if not bcrypt.checkpw(body.password.encode(), team_member.password_hash.encode()):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Update last login
    team_member.last_login_at = datetime.utcnow()
    await db.commit()

    # Generate tokens
    access_token = create_access_token(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        user_id=team_member.id,
        role=team_member.role,
        plan=tenant.plan,
    )

    refresh_token = create_refresh_token(user_id=team_member.id)

    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        tenant={
            "id": str(tenant.id),
            "slug": tenant.slug,
            "store_name": tenant.store_name,
            "plan": tenant.plan,
            "onboarding_state": tenant.onboarding_state,
        },
        user={
            "id": str(team_member.id),
            "email": team_member.email,
            "role": team_member.role,
        },
    )


# ============================================================================
# REFRESH TOKEN ENDPOINT
# ============================================================================

@router.post("/refresh", response_model=AuthResponse)
async def refresh_access_token(
    body: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Refresh access token using refresh token.

    Args:
        body: Refresh token
        db: Database session

    Returns:
        New AuthResponse with fresh tokens

    Raises:
        401: Invalid or expired refresh token
    """
    # Verify refresh token
    payload = verify_token(body.refresh_token)

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    user_id = uuid.UUID(payload["sub"])

    # Get user and tenant
    stmt = (
        select(TeamMember, Tenant)
        .join(Tenant, TeamMember.tenant_id == Tenant.id)
        .where(TeamMember.id == user_id)
    )
    result = await db.execute(stmt)
    row = result.first()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    team_member, tenant = row

    # Generate new tokens
    access_token = create_access_token(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        user_id=team_member.id,
        role=team_member.role,
        plan=tenant.plan,
    )

    new_refresh_token = create_refresh_token(user_id=team_member.id)

    return AuthResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        tenant={
            "id": str(tenant.id),
            "slug": tenant.slug,
            "store_name": tenant.store_name,
            "plan": tenant.plan,
            "onboarding_state": tenant.onboarding_state,
        },
        user={
            "id": str(team_member.id),
            "email": team_member.email,
            "role": team_member.role,
        },
    )


# ============================================================================
# GOOGLE OAUTH (Placeholder)
# ============================================================================

@router.get("/oauth/google")
async def google_oauth_redirect():
    """
    Initiate Google OAuth flow.

    Redirects user to Google for authentication.

    TODO: Implement full OAuth flow with state parameter.
    """
    # TODO: Implement Google OAuth
    # 1. Generate state token (CSRF protection)
    # 2. Build OAuth URL with client_id, redirect_uri, scope
    # 3. Redirect user to Google

    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Google OAuth not yet implemented. Use email/password for now.",
    )


@router.get("/oauth/google/callback")
async def google_oauth_callback():
    """
    Handle Google OAuth callback.

    TODO: Implement OAuth callback handler.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Google OAuth callback not yet implemented.",
    )


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _generate_slug(store_name: str) -> str:
    """
    Generate URL-safe slug from store name.

    Args:
        store_name: Store name (e.g., "LG Electronics India")

    Returns:
        Slug (e.g., "lg_electronics_india")

    Example:
        >>> _generate_slug("Sunita's Ethnic Sarees")
        'sunitas_ethnic_sarees'
    """
    import re

    # Convert to lowercase
    slug = store_name.lower()

    # Replace spaces and special chars with underscore
    slug = re.sub(r"[^a-z0-9]+", "_", slug)

    # Remove leading/trailing underscores
    slug = slug.strip("_")

    # Limit length
    slug = slug[:50]

    return slug
