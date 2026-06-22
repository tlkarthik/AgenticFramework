"""
Nexora Production - Settings API
Workspace settings and API key management.
"""

from datetime import datetime
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, set_tenant_context
from app.core.models import Tenant, APIKey
from app.auth.dependencies import get_current_tenant, require_owner
from app.auth.jwt_handler import TenantContext
from app.auth.api_keys import APIKeyManager, clear_api_key_cache

router = APIRouter(tags=["Settings"])


# ============================================================================
# PYDANTIC MODELS
# ============================================================================


class WorkspaceSettingsResponse(BaseModel):
    """Workspace settings for display and editing."""

    store_name: str = Field(..., description="Store display name")
    industry: Optional[str] = Field(None, description="Industry category")
    region: Optional[str] = Field(None, description="Primary region (IN, UAE, SA)")
    language: str = Field(..., description="Default language (ISO 639-1)")
    timezone: str = Field(..., description="Timezone (IANA format)")
    plan: str = Field(..., description="Subscription plan")
    monthly_search_quota: int = Field(..., description="Monthly search quota")
    slug: str = Field(..., description="Workspace URL slug")

    class Config:
        json_schema_extra = {
            "example": {
                "store_name": "LG Electronics India",
                "industry": "consumer_electronics",
                "region": "IN",
                "language": "en",
                "timezone": "Asia/Kolkata",
                "plan": "enterprise",
                "monthly_search_quota": 100000,
                "slug": "lg_electronics"
            }
        }


class UpdateWorkspaceRequest(BaseModel):
    """Request to update workspace settings."""

    store_name: Optional[str] = Field(None, description="Store display name")
    industry: Optional[str] = Field(None, description="Industry category")
    region: Optional[str] = Field(None, description="Primary region")
    language: Optional[str] = Field(None, description="Default language")
    timezone: Optional[str] = Field(None, description="Timezone")

    class Config:
        json_schema_extra = {
            "example": {
                "store_name": "LG Electronics UAE",
                "region": "AE"
            }
        }


class APIKeyResponse(BaseModel):
    """API key details for dashboard display."""

    id: uuid.UUID = Field(..., description="API key UUID")
    name: str = Field(..., description="User-provided name")
    key_prefix: str = Field(..., description="First 12 chars (nxr_live_xxx)")
    scope: str = Field(..., description="Scope (search, analytics, admin)")
    created_at: datetime = Field(..., description="When key was created")
    last_used_at: Optional[datetime] = Field(None, description="Last usage timestamp")
    expires_at: Optional[datetime] = Field(None, description="Expiry timestamp (None = no expiry)")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "Production Storefront",
                "key_prefix": "nxr_live_8a7",
                "scope": "search",
                "created_at": "2026-05-01T10:00:00Z",
                "last_used_at": "2026-06-13T08:30:00Z",
                "expires_at": None
            }
        }


class APIKeysListResponse(BaseModel):
    """List of API keys."""

    keys: List[APIKeyResponse] = Field(..., description="API keys")
    total: int = Field(..., description="Total count")


class CreateAPIKeyRequest(BaseModel):
    """Request to create new API key."""

    name: str = Field(..., description="User-provided name for this key")
    scope: str = Field(..., description="Scope (search, analytics, admin)")
    expires_days: Optional[int] = Field(None, description="Auto-expire after N days (None = no expiry)")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Staging Environment",
                "scope": "search",
                "expires_days": 90
            }
        }


class CreateAPIKeyResponse(BaseModel):
    """Response after creating API key."""

    key: str = Field(..., description="FULL API KEY - shown ONCE only")
    key_prefix: str = Field(..., description="First 12 chars for future reference")
    id: uuid.UUID = Field(..., description="API key UUID")
    warning: str = Field(..., description="Warning to save the key")

    class Config:
        json_schema_extra = {
            "example": {
                "key": "nxr_live_8a7f9b2c4e1d6f3a5b8c9d0e1f2a3b4c",
                "key_prefix": "nxr_live_8a7",
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "warning": "Save this key now! It will not be shown again."
            }
        }


class RevokeAPIKeyResponse(BaseModel):
    """Response after revoking API key."""

    success: bool = Field(..., description="Whether revocation succeeded")
    message: str = Field(..., description="Confirmation message")


# ============================================================================
# ENDPOINTS
# ============================================================================


@router.get("/workspace", response_model=WorkspaceSettingsResponse)
async def get_workspace_settings(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Get workspace settings.

    Returns tenant configuration including store name, region, language, etc.
    Available to all authenticated users.

    Args:
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        WorkspaceSettingsResponse with workspace settings

    Raises:
        401: Unauthorized - missing or invalid auth
        404: Tenant not found
        500: Database error

    Example:
        GET /api/settings/workspace
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Query tenant record
    stmt = select(Tenant).where(Tenant.id == tenant.tenant_id)
    result = await db.execute(stmt)
    tenant_record = result.scalar_one_or_none()

    if not tenant_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tenant {tenant.tenant_id} not found"
        )

    return WorkspaceSettingsResponse(
        store_name=tenant_record.store_name,
        industry=tenant_record.industry,
        region=tenant_record.region,
        language=tenant_record.language,
        timezone=tenant_record.timezone,
        plan=tenant_record.plan,
        monthly_search_quota=tenant_record.monthly_search_quota,
        slug=tenant_record.slug,
    )


@router.patch("/workspace", response_model=WorkspaceSettingsResponse)
@require_owner
async def update_workspace_settings(
    body: UpdateWorkspaceRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Update workspace settings.

    Allows owner to change store name, industry, region, language, timezone.
    Only updates fields that are provided (partial update).

    Only tenant owners can update workspace settings.

    Args:
        body: Settings to update (all optional)
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        WorkspaceSettingsResponse with updated settings

    Raises:
        403: Forbidden - only owners can update settings
        404: Tenant not found
        500: Database error

    Example:
        PATCH /api/settings/workspace
        {
            "store_name": "LG Electronics UAE",
            "region": "AE"
        }
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Query tenant record
    stmt = select(Tenant).where(Tenant.id == tenant.tenant_id)
    result = await db.execute(stmt)
    tenant_record = result.scalar_one_or_none()

    if not tenant_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tenant {tenant.tenant_id} not found"
        )

    # Update fields that are provided
    if body.store_name is not None:
        tenant_record.store_name = body.store_name
    if body.industry is not None:
        tenant_record.industry = body.industry
    if body.region is not None:
        tenant_record.region = body.region
    if body.language is not None:
        tenant_record.language = body.language
    if body.timezone is not None:
        tenant_record.timezone = body.timezone

    # updated_at is automatically set by SQLAlchemy onupdate
    await db.commit()
    await db.refresh(tenant_record)

    return WorkspaceSettingsResponse(
        store_name=tenant_record.store_name,
        industry=tenant_record.industry,
        region=tenant_record.region,
        language=tenant_record.language,
        timezone=tenant_record.timezone,
        plan=tenant_record.plan,
        monthly_search_quota=tenant_record.monthly_search_quota,
        slug=tenant_record.slug,
    )


@router.get("/api-keys", response_model=APIKeysListResponse)
async def list_api_keys(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    List all API keys for this tenant.

    Returns API keys with metadata (NOT the full key).
    Shows only active (non-revoked) keys.

    Available to all authenticated users (to see their workspace's keys).
    Creating/revoking keys requires owner or developer role.

    Args:
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        APIKeysListResponse with list of API keys

    Raises:
        401: Unauthorized - missing or invalid auth
        500: Database error

    Example:
        GET /api/settings/api-keys
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Use APIKeyManager to list keys
    manager = APIKeyManager(db)
    keys_data = await manager.list_keys(tenant.tenant_id)

    # Convert to Pydantic models
    keys = [
        APIKeyResponse(
            id=uuid.UUID(key["id"]),
            name=key["name"],
            key_prefix=key["key_prefix"],
            scope=key["scope"],
            created_at=datetime.fromisoformat(key["created_at"]),
            last_used_at=(
                datetime.fromisoformat(key["last_used_at"])
                if key["last_used_at"]
                else None
            ),
            expires_at=(
                datetime.fromisoformat(key["expires_at"])
                if key["expires_at"]
                else None
            ),
        )
        for key in keys_data
    ]

    return APIKeysListResponse(
        keys=keys,
        total=len(keys),
    )


@router.post("/api-keys", response_model=CreateAPIKeyResponse)
@require_owner
async def create_api_key(
    body: CreateAPIKeyRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Create new API key.

    Generates a new API key for widget authentication.
    Returns the FULL key ONCE - it cannot be retrieved again.

    Scopes:
    - search: Widget search and click tracking
    - analytics: Read-only analytics API
    - admin: Full admin API access (use with caution)

    Only tenant owners can create API keys.

    Args:
        body: Key name, scope, and optional expiry
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        CreateAPIKeyResponse with full key and warning

    Raises:
        400: Invalid scope
        403: Forbidden - only owners can create keys
        500: Database error

    Example:
        POST /api/settings/api-keys
        {
            "name": "Production Storefront",
            "scope": "search",
            "expires_days": null
        }
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Validate scope
    valid_scopes = ["search", "analytics", "admin"]
    if body.scope not in valid_scopes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid scope. Must be one of: {', '.join(valid_scopes)}"
        )

    # Generate key using APIKeyManager
    manager = APIKeyManager(db)
    full_key, key_prefix = await manager.generate_key(
        tenant_id=tenant.tenant_id,
        name=body.name,
        scope=body.scope,
        created_by=tenant.user_id,
        expires_days=body.expires_days,
    )

    # Get the created key ID
    stmt = select(APIKey).where(APIKey.key_prefix == key_prefix).order_by(APIKey.created_at.desc())
    result = await db.execute(stmt)
    api_key = result.scalar_one()

    return CreateAPIKeyResponse(
        key=full_key,
        key_prefix=key_prefix,
        id=api_key.id,
        warning="Save this key now! It will not be shown again.",
    )


@router.delete("/api-keys/{key_id}", response_model=RevokeAPIKeyResponse)
@require_owner
async def revoke_api_key(
    key_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Revoke API key.

    Soft deletes the key (sets revoked_at timestamp).
    Immediately invalidates the key - any subsequent requests will fail.

    Only tenant owners can revoke API keys.

    Args:
        key_id: API key UUID to revoke
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        RevokeAPIKeyResponse with success confirmation

    Raises:
        403: Forbidden - only owners can revoke keys
        404: API key not found or already revoked
        500: Database error

    Example:
        DELETE /api/settings/api-keys/123e4567-e89b-12d3-a456-426614174000
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Revoke key using APIKeyManager
    manager = APIKeyManager(db)
    success = await manager.revoke_key(key_id, tenant.tenant_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"API key {key_id} not found or already revoked"
        )

    # Clear API key validation cache to immediately invalidate
    clear_api_key_cache()

    return RevokeAPIKeyResponse(
        success=True,
        message=f"API key {key_id} revoked successfully",
    )
