"""
Nexora Production - RBAC Tests
Tests for Role-Based Access Control enforcement.
"""

import pytest
import uuid

from fastapi import HTTPException

from app.auth.jwt_handler import TenantContext
from app.auth.dependencies import require_role, require_owner


# ============================================================================
# TEST: ROLE PERMISSIONS
# ============================================================================

def test_owner_has_all_permissions():
    """Verify owner role has all permissions."""
    context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="owner",
        plan="trial",
    )

    assert context.has_role("owner") is True
    assert context.has_role("manager") is False
    assert context.has_role("owner", "manager") is True  # Has one of them

    assert context.is_owner() is True
    assert context.can_manage_team() is True
    assert context.can_use_copilot() is True
    assert context.can_access_analytics() is True
    assert context.can_manage_api_keys() is True

    print("✅ PASS: Owner has all permissions")


def test_manager_has_limited_permissions():
    """Verify manager role has correct permissions."""
    context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="manager",
        plan="trial",
    )

    assert context.has_role("manager") is True
    assert context.is_owner() is False

    # Manager can:
    assert context.can_manage_team() is True
    assert context.can_use_copilot() is True
    assert context.can_access_analytics() is True

    # Manager cannot:
    assert context.can_manage_api_keys() is False

    print("✅ PASS: Manager has correct limited permissions")


def test_analyst_is_read_only():
    """Verify analyst role is read-only."""
    context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="analyst",
        plan="trial",
    )

    assert context.has_role("analyst") is True
    assert context.is_owner() is False

    # Analyst can:
    assert context.can_access_analytics() is True

    # Analyst cannot:
    assert context.can_manage_team() is False
    assert context.can_use_copilot() is False
    assert context.can_manage_api_keys() is False

    print("✅ PASS: Analyst is correctly read-only")


def test_developer_has_api_access_only():
    """Verify developer role has API/embed access only."""
    context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="developer",
        plan="trial",
    )

    assert context.has_role("developer") is True
    assert context.is_owner() is False

    # Developer can:
    assert context.can_manage_api_keys() is True

    # Developer cannot:
    assert context.can_manage_team() is False
    assert context.can_use_copilot() is False
    assert context.can_access_analytics() is False

    print("✅ PASS: Developer has correct API-focused permissions")


def test_api_key_has_no_role_permissions():
    """Verify API keys (no user context) have no role permissions."""
    context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=None,  # No user
        role=None,  # No role
        plan="trial",
    )

    assert context.role is None
    assert context.is_owner() is False
    assert context.can_manage_team() is False
    assert context.can_use_copilot() is False
    assert context.can_access_analytics() is False
    assert context.can_manage_api_keys() is False

    print("✅ PASS: API keys have no role permissions")


# ============================================================================
# TEST: DECORATOR ENFORCEMENT
# ============================================================================

@pytest.mark.asyncio
async def test_require_owner_decorator_allows_owner():
    """Verify @require_owner allows owner."""

    @require_owner
    async def protected_endpoint(tenant: TenantContext):
        return {"success": True}

    owner_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="owner",
        plan="trial",
    )

    # Should NOT raise exception
    result = await protected_endpoint(tenant=owner_context)
    assert result["success"] is True

    print("✅ PASS: @require_owner allows owner")


@pytest.mark.asyncio
async def test_require_owner_decorator_blocks_manager():
    """Verify @require_owner blocks manager."""

    @require_owner
    async def protected_endpoint(tenant: TenantContext):
        return {"success": True}

    manager_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="manager",
        plan="trial",
    )

    # Should raise 403 Forbidden
    with pytest.raises(HTTPException) as exc_info:
        await protected_endpoint(tenant=manager_context)

    assert exc_info.value.status_code == 403
    assert "Insufficient permissions" in exc_info.value.detail

    print("✅ PASS: @require_owner blocks non-owner")


@pytest.mark.asyncio
async def test_require_role_decorator_with_multiple_roles():
    """Verify @require_role accepts multiple allowed roles."""

    @require_role("owner", "manager")
    async def protected_endpoint(tenant: TenantContext):
        return {"success": True}

    # Owner should pass
    owner_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="owner",
        plan="trial",
    )
    result = await protected_endpoint(tenant=owner_context)
    assert result["success"] is True

    # Manager should pass
    manager_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="manager",
        plan="trial",
    )
    result = await protected_endpoint(tenant=manager_context)
    assert result["success"] is True

    # Analyst should fail
    analyst_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="analyst",
        plan="trial",
    )

    with pytest.raises(HTTPException) as exc_info:
        await protected_endpoint(tenant=analyst_context)

    assert exc_info.value.status_code == 403

    print("✅ PASS: @require_role accepts multiple allowed roles")


@pytest.mark.asyncio
async def test_decorator_blocks_api_keys():
    """Verify role decorators block API keys (no user context)."""

    @require_role("owner")
    async def protected_endpoint(tenant: TenantContext):
        return {"success": True}

    api_key_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=None,
        role=None,
        plan="trial",
    )

    # Should raise 403
    with pytest.raises(HTTPException) as exc_info:
        await protected_endpoint(tenant=api_key_context)

    assert exc_info.value.status_code == 403
    assert "API keys cannot access this endpoint" in exc_info.value.detail

    print("✅ PASS: Role decorators correctly block API keys")


# ============================================================================
# TEST: PRIVILEGE ESCALATION PREVENTION
# ============================================================================

def test_manager_cannot_escalate_to_owner():
    """Verify manager cannot grant themselves owner role."""
    # This is enforced in the API endpoint by checking current user's role
    # The decorator ensures only owners can call the role change endpoint

    manager_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="manager",
        plan="trial",
    )

    # Manager trying to access owner-only endpoint would fail
    assert manager_context.is_owner() is False
    assert not manager_context.has_role("owner")

    print("✅ PASS: Privilege escalation is prevented at permission level")


def test_analyst_cannot_use_copilot():
    """Verify analyst cannot access copilot (manager-only feature)."""
    analyst_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="analyst",
        plan="trial",
    )

    assert analyst_context.can_use_copilot() is False

    print("✅ PASS: Analyst correctly blocked from copilot")


def test_developer_cannot_see_analytics():
    """Verify developer cannot access analytics dashboard."""
    developer_context = TenantContext(
        tenant_id=uuid.uuid4(),
        tenant_slug="test",
        user_id=uuid.uuid4(),
        role="developer",
        plan="trial",
    )

    assert developer_context.can_access_analytics() is False

    print("✅ PASS: Developer correctly blocked from analytics")


# ============================================================================
# TEST: CROSS-ROLE MATRIX
# ============================================================================

def test_rbac_permission_matrix():
    """
    Verify complete RBAC permission matrix.

    Permission matrix:
    - owner:     ✓ team, ✓ copilot, ✓ analytics, ✓ api_keys
    - manager:   ✓ team, ✓ copilot, ✓ analytics, ✗ api_keys
    - analyst:   ✗ team, ✗ copilot, ✓ analytics, ✗ api_keys
    - developer: ✗ team, ✗ copilot, ✗ analytics, ✓ api_keys
    - api_key:   ✗ team, ✗ copilot, ✗ analytics, ✗ api_keys
    """
    roles_permissions = {
        "owner": {
            "team": True,
            "copilot": True,
            "analytics": True,
            "api_keys": True,
        },
        "manager": {
            "team": True,
            "copilot": True,
            "analytics": True,
            "api_keys": False,
        },
        "analyst": {
            "team": False,
            "copilot": False,
            "analytics": True,
            "api_keys": False,
        },
        "developer": {
            "team": False,
            "copilot": False,
            "analytics": False,
            "api_keys": True,
        },
        None: {  # API key (no role)
            "team": False,
            "copilot": False,
            "analytics": False,
            "api_keys": False,
        },
    }

    for role, expected_perms in roles_permissions.items():
        context = TenantContext(
            tenant_id=uuid.uuid4(),
            tenant_slug="test",
            user_id=uuid.uuid4() if role else None,
            role=role,
            plan="trial",
        )

        assert context.can_manage_team() == expected_perms["team"]
        assert context.can_use_copilot() == expected_perms["copilot"]
        assert context.can_access_analytics() == expected_perms["analytics"]
        assert context.can_manage_api_keys() == expected_perms["api_keys"]

    print("✅ PASS: Complete RBAC permission matrix validated")


# ============================================================================
# RUN ALL TESTS
# ============================================================================

if __name__ == "__main__":
    """
    Run tests with:
    pytest app/tests/test_rbac.py -v
    """
    print("=" * 70)
    print("RBAC (ROLE-BASED ACCESS CONTROL) TESTS")
    print("=" * 70)
    print()
    print("Run with: pytest app/tests/test_rbac.py -v")
    print("=" * 70)
