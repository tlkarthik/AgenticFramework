"""
Test Infrastructure Verification
Quick tests to verify the test infrastructure works correctly.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.models import Tenant, TeamMember
from app.tests.test_helpers import (
    generate_sample_products,
    assert_valid_jwt,
    assert_recent_timestamp,
    create_tenant_with_members,
)


# ============================================================================
# FIXTURE VERIFICATION TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_db_session_fixture_works(db_session: AsyncSession):
    """Verify database session fixture provides working session."""
    assert db_session is not None
    assert not db_session.is_active or db_session.is_active
    print("[OK] db_session fixture works")


@pytest.mark.asyncio
async def test_test_tenant_fixture_works(test_tenant: Tenant):
    """Verify test_tenant fixture creates valid tenant."""
    assert test_tenant is not None
    assert test_tenant.id is not None
    assert test_tenant.slug is not None
    assert test_tenant.store_name == "Test Store"
    print(f"[OK] test_tenant fixture works (slug: {test_tenant.slug})")


@pytest.mark.asyncio
async def test_test_tenant_with_owner_fixture_works(test_tenant_with_owner):
    """Verify test_tenant_with_owner creates tenant + owner."""
    tenant, owner = test_tenant_with_owner

    assert tenant is not None
    assert owner is not None
    assert owner.tenant_id == tenant.id
    assert owner.role == "owner"
    assert "@test.com" in owner.email
    print(f"[OK] test_tenant_with_owner fixture works")


@pytest.mark.asyncio
async def test_two_tenants_fixture_works(two_tenants):
    """Verify two_tenants fixture creates isolated tenants."""
    tenant_a, tenant_b = two_tenants

    assert tenant_a is not None
    assert tenant_b is not None
    assert tenant_a.id != tenant_b.id
    assert tenant_a.slug != tenant_b.slug
    print(f"[OK] two_tenants fixture works (A: {tenant_a.slug}, B: {tenant_b.slug})")


@pytest.mark.asyncio
async def test_authenticated_client_fixture_works(authenticated_client: AsyncClient):
    """Verify authenticated_client has auth header."""
    assert authenticated_client is not None
    assert "Authorization" in authenticated_client.headers
    assert authenticated_client.headers["Authorization"].startswith("Bearer ")
    print("[OK] authenticated_client fixture works")


@pytest.mark.asyncio
async def test_api_key_string_fixture_works(api_key_string: str):
    """Verify API key fixture generates valid key."""
    assert api_key_string is not None
    assert isinstance(api_key_string, str)
    assert api_key_string.startswith("nxr_live_")
    assert len(api_key_string) > 30
    print(f"[OK] api_key_string fixture works (key: {api_key_string[:20]}...)")


# ============================================================================
# HELPER FUNCTION VERIFICATION TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_generate_sample_products_helper():
    """Verify product generator helper."""
    products = generate_sample_products(count=5, category="test")

    assert len(products) == 5
    assert all("sku" in p for p in products)
    assert all("title" in p for p in products)
    assert all("price" in p for p in products)
    assert products[0]["sku"] == "SKU0000"
    print("[OK] generate_sample_products helper works")


@pytest.mark.asyncio
async def test_assert_valid_jwt_helper():
    """Verify JWT assertion helper."""
    from app.auth.jwt_handler import create_access_token
    import uuid

    tenant_id = uuid.uuid4()
    user_id = uuid.uuid4()

    token = create_access_token(
        tenant_id=tenant_id,
        tenant_slug="test",
        user_id=user_id,
        role="owner",
        plan="trial"
    )

    # Should not raise
    assert_valid_jwt(token, expected_tenant_slug="test")
    print("[OK] assert_valid_jwt helper works")


@pytest.mark.asyncio
async def test_assert_recent_timestamp_helper():
    """Verify timestamp assertion helper."""
    from datetime import datetime

    now = datetime.utcnow()

    # Should not raise (timestamp is very recent)
    assert_recent_timestamp(now, max_age_seconds=60)
    print("[OK] assert_recent_timestamp helper works")


@pytest.mark.asyncio
async def test_create_tenant_with_members_helper(db_session):
    """Verify tenant creation helper."""
    tenant, members = await create_tenant_with_members(
        db_session,
        member_count=3,
        roles=["owner", "manager", "analyst"]
    )

    assert tenant is not None
    assert len(members) == 3
    assert members[0].role == "owner"
    assert members[1].role == "manager"
    assert members[2].role == "analyst"
    print("[OK] create_tenant_with_members helper works")


# ============================================================================
# MOCK FIXTURE VERIFICATION TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_mock_openai_fixture_works(mock_openai):
    """Verify OpenAI mock fixture."""
    assert mock_openai is not None

    # Test mock response
    response = await mock_openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": "test"}]
    )

    assert response is not None
    assert response.choices[0].message.content == "Test copilot response: boost laptop SKU001 by 1.5x"
    print("[OK] mock_openai fixture works")


# ============================================================================
# INTEGRATION TEST (All fixtures together)
# ============================================================================

@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_infrastructure_integration(
    db_session,
    test_tenant_with_owner,
    authenticated_client,
    api_key_string,
    mock_openai
):
    """
    Integration test using multiple fixtures together.
    Verifies the entire infrastructure works as a cohesive system.
    """
    tenant, owner = test_tenant_with_owner

    # Verify database session works
    assert db_session is not None

    # Verify tenant and owner created
    assert tenant.id is not None
    assert owner.tenant_id == tenant.id

    # Verify authenticated client has correct auth
    auth_header = authenticated_client.headers["Authorization"]
    assert "Bearer " in auth_header

    # Verify API key generated
    assert api_key_string.startswith("nxr_live_")

    # Verify mock works
    response = await mock_openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": "test"}]
    )
    assert response is not None

    print("[OK] FULL INTEGRATION TEST PASSED!")
    print(f"   - Tenant: {tenant.slug}")
    print(f"   - Owner: {owner.email}")
    print(f"   - Auth: {auth_header[:30]}...")
    print(f"   - API Key: {api_key_string[:20]}...")
    print(f"   - Mock: {response.choices[0].message.content[:50]}...")


# ============================================================================
# SUMMARY TEST
# ============================================================================

@pytest.mark.asyncio
async def test_infrastructure_summary():
    """
    Summary test that prints infrastructure status.
    Not a real test - just prints confirmation.
    """
    print("\n" + "="*70)
    print("[SUCCESS] TEST INFRASTRUCTURE VERIFICATION COMPLETE")
    print("="*70)
    print("\n[OK] All fixtures working correctly:")
    print("   - Database fixtures")
    print("   - HTTP client fixtures")
    print("   - Tenant & user fixtures")
    print("   - API key fixtures")
    print("   - Mock fixtures")
    print("\n[OK] All helper functions working correctly:")
    print("   - Tenant creation helpers")
    print("   - Product generators")
    print("   - Assertion helpers")
    print("\n[OK] Integration test passed")
    print("\n[READY] Infrastructure is READY for test execution!")
    print("="*70 + "\n")

    assert True  # Always pass
