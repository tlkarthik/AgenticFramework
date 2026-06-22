"""
Nexora Production - API Key Authentication
For consumer widget authentication (stateless, no user context).
"""

import secrets
import uuid
from typing import Optional
from datetime import datetime, timedelta

import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.auth.jwt_handler import TenantContext

settings = get_settings()


class APIKeyManager:
    """Manage API key creation, validation, and revocation."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_key(
        self,
        tenant_id: uuid.UUID,
        name: str,
        scope: str = "search",
        created_by: Optional[uuid.UUID] = None,
        expires_days: Optional[int] = None,
    ) -> tuple[str, str]:
        """
        Generate new API key for tenant.

        Args:
            tenant_id: Tenant UUID
            name: User-provided name (e.g., "Production storefront")
            scope: search | analytics | admin
            created_by: Team member who created this key
            expires_days: Optional expiry in days

        Returns:
            (full_key, key_prefix) tuple
            - full_key: Complete key to show user ONCE
            - key_prefix: First 8 chars for UI display

        Key format: nxr_live_<32_random_chars>
        Example: nxr_live_8a7f9b2c4e1d6f3a5b8c9d0e1f2a3b4c
        """
        # Generate random key
        random_part = secrets.token_urlsafe(24)  # 32 chars after encoding
        full_key = f"{settings.API_KEY_PREFIX}live_{random_part}"
        key_prefix = full_key[:12]  # "nxr_live_8a7"

        # Hash for storage
        key_hash = bcrypt.hashpw(full_key.encode(), bcrypt.gensalt()).decode()

        # Calculate expiry
        expires_at = None
        if expires_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_days)

        # Store in database
        from app.core.models import APIKey

        api_key = APIKey(
            tenant_id=tenant_id,
            key_hash=key_hash,
            key_prefix=key_prefix,
            name=name,
            scope=scope,
            created_by=created_by,
            expires_at=expires_at,
        )

        self.db.add(api_key)
        await self.db.flush()

        return full_key, key_prefix

    async def validate_key(self, key: str) -> Optional[TenantContext]:
        """
        Validate API key and return tenant context.

        Args:
            key: Full API key from X-API-Key header

        Returns:
            TenantContext if valid, None if invalid/revoked/expired

        This is called on EVERY widget search request, so it's cached.
        """
        if not key.startswith(settings.API_KEY_PREFIX):
            return None

        # Query database for matching key
        from app.core.models import APIKey, Tenant

        stmt = (
            select(APIKey, Tenant)
            .join(Tenant, APIKey.tenant_id == Tenant.id)
            .where(APIKey.revoked_at.is_(None))
            .where(
                (APIKey.expires_at.is_(None))
                | (APIKey.expires_at > datetime.utcnow())
            )
        )

        result = await self.db.execute(stmt)
        rows = result.all()

        # Check each key with bcrypt (slow, but cached at API layer)
        for api_key, tenant in rows:
            if bcrypt.checkpw(key.encode(), api_key.key_hash.encode()):
                # Update last_used_at (async, non-blocking)
                api_key.last_used_at = datetime.utcnow()
                await self.db.flush()

                return TenantContext(
                    tenant_id=tenant.id,
                    tenant_slug=tenant.slug,
                    user_id=None,  # API keys have no user context
                    role=None,
                    plan=tenant.plan,
                )

        return None

    async def revoke_key(self, key_id: uuid.UUID, tenant_id: uuid.UUID) -> bool:
        """
        Revoke API key (soft delete).

        Args:
            key_id: API key UUID
            tenant_id: Tenant UUID (for authorization check)

        Returns:
            True if revoked, False if not found or unauthorized
        """
        from app.core.models import APIKey

        stmt = select(APIKey).where(
            APIKey.id == key_id,
            APIKey.tenant_id == tenant_id,
            APIKey.revoked_at.is_(None),
        )

        result = await self.db.execute(stmt)
        api_key = result.scalar_one_or_none()

        if not api_key:
            return False

        api_key.revoked_at = datetime.utcnow()
        await self.db.flush()
        return True

    async def list_keys(self, tenant_id: uuid.UUID) -> list[dict]:
        """
        List all API keys for a tenant (for dashboard display).

        Returns:
            List of dicts with key metadata (NOT the full key)
        """
        from app.core.models import APIKey

        stmt = (
            select(APIKey)
            .where(APIKey.tenant_id == tenant_id)
            .where(APIKey.revoked_at.is_(None))
            .order_by(APIKey.created_at.desc())
        )

        result = await self.db.execute(stmt)
        keys = result.scalars().all()

        return [
            {
                "id": str(key.id),
                "name": key.name,
                "key_prefix": key.key_prefix,
                "scope": key.scope,
                "created_at": key.created_at.isoformat(),
                "last_used_at": (
                    key.last_used_at.isoformat() if key.last_used_at else None
                ),
                "expires_at": (
                    key.expires_at.isoformat() if key.expires_at else None
                ),
            }
            for key in keys
        ]


# ============================================================================
# Cache API key validation (avoid bcrypt on every request)
# ============================================================================

from functools import lru_cache
from datetime import timedelta

# In-memory cache of validated API keys (TTL: 5 minutes)
# Structure: {key_hash: (tenant_context, expires_at)}
_api_key_cache: dict[str, tuple[TenantContext, datetime]] = {}


async def validate_api_key_cached(
    key: str, db: AsyncSession
) -> Optional[TenantContext]:
    """
    Validate API key with in-memory caching.

    Avoids bcrypt overhead on every widget search request.
    Cache TTL: 5 minutes
    """
    import hashlib

    key_hash = hashlib.sha256(key.encode()).hexdigest()

    # Check cache
    if key_hash in _api_key_cache:
        tenant_context, expires_at = _api_key_cache[key_hash]
        if datetime.utcnow() < expires_at:
            return tenant_context
        else:
            # Expired, remove from cache
            del _api_key_cache[key_hash]

    # Not in cache, validate with database
    manager = APIKeyManager(db)
    tenant_context = await manager.validate_key(key)

    if tenant_context:
        # Cache for 5 minutes
        expires_at = datetime.utcnow() + timedelta(minutes=5)
        _api_key_cache[key_hash] = (tenant_context, expires_at)

    return tenant_context


def clear_api_key_cache():
    """Clear API key validation cache (called on key revocation)."""
    global _api_key_cache
    _api_key_cache.clear()
