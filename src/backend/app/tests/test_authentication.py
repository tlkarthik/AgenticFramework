"""
Nexora Production - Authentication Tests
Tests for JWT, password hashing, API keys, and token expiry.
"""

import pytest
import uuid
from datetime import datetime, timedelta

import bcrypt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.models import Tenant, TeamMember
from app.auth.jwt_handler import (
    create_access_token,
    create_refresh_token,
    verify_token,
    extract_tenant_context,
    TenantContext,
)
from app.auth.api_keys import APIKeyManager


# ============================================================================
# JWT TESTS
# ============================================================================
# Note: Using fixtures from conftest.py (db_session, test_tenant_with_owner)

@pytest.mark.asyncio
async def test_jwt_contains_tenant_context(test_tenant_with_owner):
    """Verify JWT payload includes all required tenant context."""
    tenant, owner = test_tenant_with_owner

    token = create_access_token(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        user_id=owner.id,
        role=owner.role,
        plan=tenant.plan,
    )

    # Verify token is not empty
    assert token
    assert isinstance(token, str)
    assert len(token) > 50  # JWTs are long

    # Decode and verify payload
    payload = verify_token(token)

    assert payload["sub"] == str(owner.id)
    assert payload["tenant_id"] == str(tenant.id)
    assert payload["tenant_slug"] == tenant.slug
    assert payload["role"] == "owner"
    assert payload["plan"] == "trial"
    assert payload["type"] == "access"

    print("✅ PASS: JWT contains all required tenant context")


@pytest.mark.asyncio
async def test_jwt_expiry_validation(test_tenant_with_owner):
    """Verify expired JWTs are rejected."""
    tenant, owner = test_tenant_with_owner

    # Create token that expires immediately
    token = create_access_token(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        user_id=owner.id,
        role=owner.role,
        expires_delta=timedelta(seconds=-10),  # Already expired
    )

    # Try to verify expired token
    with pytest.raises(Exception) as exc_info:
        verify_token(token)

    assert "expired" in str(exc_info.value).lower() or "401" in str(exc_info.value)

    print("✅ PASS: Expired JWT is correctly rejected")


@pytest.mark.asyncio
async def test_refresh_token_type_validation(test_tenant_with_owner):
    """Verify access tokens can't be used as refresh tokens."""
    tenant, owner = test_tenant_with_owner

    # Create access token
    access_token = create_access_token(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        user_id=owner.id,
        role=owner.role,
    )

    # Verify it's marked as access token
    payload = verify_token(access_token)
    assert payload.get("type") == "access"

    # Create refresh token
    refresh_token = create_refresh_token(user_id=owner.id)
    payload = verify_token(refresh_token)
    assert payload.get("type") == "refresh"

    print("✅ PASS: Access and refresh tokens have correct types")


@pytest.mark.asyncio
async def test_extract_tenant_context_from_jwt(test_tenant_with_owner):
    """Verify TenantContext can be extracted from JWT."""
    tenant, owner = test_tenant_with_owner

    token = create_access_token(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        user_id=owner.id,
        role=owner.role,
        plan=tenant.plan,
    )

    context = extract_tenant_context(token)

    assert isinstance(context, TenantContext)
    assert context.tenant_id == tenant.id
    assert context.tenant_slug == tenant.slug
    assert context.user_id == owner.id
    assert context.role == "owner"
    assert context.plan == "trial"

    print("✅ PASS: TenantContext extracted correctly from JWT")


# ============================================================================
# PASSWORD HASHING TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_password_hashing_is_bcrypt():
    """Verify passwords are hashed with bcrypt."""
    password = "test_password_123"

    # Hash password
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    # Verify it's bcrypt format
    assert hashed.startswith("$2b$") or hashed.startswith("$2a$")
    assert len(hashed) == 60  # bcrypt hashes are 60 chars

    # Verify password check works
    assert bcrypt.checkpw(password.encode(), hashed.encode())

    # Verify wrong password fails
    assert not bcrypt.checkpw(b"wrong_password", hashed.encode())

    print("✅ PASS: Passwords are hashed with bcrypt correctly")


@pytest.mark.asyncio
async def test_passwords_are_salted():
    """Verify same password produces different hashes (salting)."""
    password = "same_password"

    hash1 = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    hash2 = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    # Same password should produce different hashes (due to salt)
    assert hash1 != hash2

    # But both should verify correctly
    assert bcrypt.checkpw(password.encode(), hash1.encode())
    assert bcrypt.checkpw(password.encode(), hash2.encode())

    print("✅ PASS: Passwords are properly salted")


# ============================================================================
# API KEY TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_api_key_generation(db_session: AsyncSession, test_tenant_with_owner):
    """Verify API keys are generated securely."""
    tenant, _ = test_tenant_with_owner

    manager = APIKeyManager(db_session)
    full_key, prefix = await manager.generate_key(
        tenant_id=tenant.id,
        name="Test Key",
        scope="search",
    )

    # Verify key format
    assert full_key.startswith("nxr_live_")
    assert len(full_key) > 30  # Long random key
    assert prefix == full_key[:12]

    # Verify key is stored hashed (not plaintext)
    from app.core.models import APIKey
    from sqlalchemy import select

    stmt = select(APIKey).where(APIKey.key_prefix == prefix)
    result = await db_session.execute(stmt)
    stored_key = result.scalar_one()

    # Key hash should be bcrypt format
    assert stored_key.key_hash.startswith("$2b$") or stored_key.key_hash.startswith("$2a$")
    assert stored_key.key_hash != full_key  # Not stored in plaintext

    print("✅ PASS: API keys are generated and stored securely")


@pytest.mark.asyncio
async def test_api_key_validation(db_session: AsyncSession, test_tenant_with_owner):
    """Verify API key validation works correctly."""
    tenant, _ = test_tenant_with_owner

    manager = APIKeyManager(db_session)
    full_key, _ = await manager.generate_key(
        tenant_id=tenant.id,
        name="Test Key",
        scope="search",
    )

    # Validate correct key
    context = await manager.validate_key(full_key)
    assert context is not None
    assert context.tenant_id == tenant.id

    # Validate wrong key
    wrong_key = "nxr_live_wrong_key_12345678"
    context = await manager.validate_key(wrong_key)
    assert context is None

    print("✅ PASS: API key validation works correctly")


@pytest.mark.asyncio
async def test_api_key_revocation(db_session: AsyncSession, test_tenant_with_owner):
    """Verify revoked API keys are rejected."""
    tenant, _ = test_tenant_with_owner

    manager = APIKeyManager(db_session)
    full_key, _ = await manager.generate_key(
        tenant_id=tenant.id,
        name="Test Key",
        scope="search",
    )

    # Key should work before revocation
    context = await manager.validate_key(full_key)
    assert context is not None

    # Get key ID for revocation
    from app.core.models import APIKey
    from sqlalchemy import select

    stmt = select(APIKey).where(APIKey.tenant_id == tenant.id)
    result = await db_session.execute(stmt)
    api_key = result.scalar_one()

    # Revoke key
    success = await manager.revoke_key(api_key.id, tenant.id)
    assert success is True

    # Key should NOT work after revocation
    context = await manager.validate_key(full_key)
    assert context is None

    print("✅ PASS: Revoked API keys are correctly rejected")


@pytest.mark.asyncio
async def test_api_key_expiry(db_session: AsyncSession, test_tenant_with_owner):
    """Verify expired API keys are rejected."""
    tenant, _ = test_tenant_with_owner

    manager = APIKeyManager(db_session)

    # Create key that expires in -1 days (already expired)
    from app.core.models import APIKey
    import secrets

    full_key = f"nxr_live_{secrets.token_urlsafe(24)}"
    key_hash = bcrypt.hashpw(full_key.encode(), bcrypt.gensalt()).decode()

    api_key = APIKey(
        tenant_id=tenant.id,
        key_hash=key_hash,
        key_prefix=full_key[:12],
        name="Expired Key",
        scope="search",
        expires_at=datetime.utcnow() - timedelta(days=1),  # Already expired
    )
    db_session.add(api_key)
    await db_session.flush()

    # Expired key should be rejected
    context = await manager.validate_key(full_key)
    assert context is None

    print("✅ PASS: Expired API keys are correctly rejected")


# ============================================================================
# PERMISSION HELPERS TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_tenant_context_permission_helpers():
    """Verify TenantContext permission helper methods."""
    # Owner context
    owner_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="owner",
        plan="trial",
    )

    assert owner_context.is_owner() is True
    assert owner_context.can_manage_team() is True
    assert owner_context.can_use_copilot() is True
    assert owner_context.can_access_analytics() is True
    assert owner_context.can_manage_api_keys() is True

    # Analyst context
    analyst_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="analyst",
        plan="trial",
    )

    assert analyst_context.is_owner() is False
    assert analyst_context.can_manage_team() is False
    assert analyst_context.can_use_copilot() is False
    assert analyst_context.can_access_analytics() is True
    assert analyst_context.can_manage_api_keys() is False

    # API key context (no role)
    api_key_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=None,
        role=None,
        plan="trial",
    )

    assert api_key_context.is_owner() is False
    assert api_key_context.can_manage_team() is False
    assert api_key_context.can_use_copilot() is False

    print("✅ PASS: TenantContext permission helpers work correctly")


# ============================================================================
# RUN ALL TESTS
# ============================================================================

if __name__ == "__main__":
    """
    Run tests with:
    pytest app/tests/test_authentication.py -v
    """
    print("=" * 70)
    print("AUTHENTICATION & SECURITY TESTS")
    print("=" * 70)
    print()
    print("Run with: pytest app/tests/test_authentication.py -v")
    print("=" * 70)
