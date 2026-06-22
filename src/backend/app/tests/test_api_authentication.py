"""
Nexora Production - API Authentication Integration Tests
Tests for signup, login, and auth endpoints via HTTP.
"""

import pytest
from httpx import AsyncClient


# ============================================================================
# SIGNUP TESTS
# ============================================================================

@pytest.mark.integration
@pytest.mark.asyncio
async def test_signup_creates_tenant_and_returns_jwt(client: AsyncClient):
    """
    Test POST /api/auth/signup

    Given: Valid email, password, store_name
    When: Signup request sent
    Then: 201 Created with JWT tokens and tenant info
    """
    response = await client.post(
        "/api/auth/signup",
        json={
            "email": "newretailer@test.com",
            "password": "SecurePass123!",
            "store_name": "New Retail Store"
        }
    )

    assert response.status_code == 201
    data = response.json()

    assert "access_token" in data
    assert "refresh_token" in data
    assert "tenant" in data
    assert data["tenant"]["slug"] == "new_retail_store"
    assert data["user"]["role"] == "owner"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_signup_with_duplicate_email_fails(client: AsyncClient):
    """
    Test POST /api/auth/signup with existing email

    Given: Email already exists
    When: Signup with same email
    Then: 400 Bad Request
    """
    # First signup
    await client.post(
        "/api/auth/signup",
        json={
            "email": "duplicate@test.com",
            "password": "Pass123!",
            "store_name": "Store One"
        }
    )

    # Duplicate signup
    response = await client.post(
        "/api/auth/signup",
        json={
            "email": "duplicate@test.com",
            "password": "DifferentPass123!",
            "store_name": "Store Two"
        }
    )

    assert response.status_code == 400


# ============================================================================
# LOGIN TESTS
# ============================================================================

@pytest.mark.integration
@pytest.mark.asyncio
async def test_login_with_correct_credentials_returns_jwt(client: AsyncClient):
    """
    Test POST /api/auth/login

    Given: Existing user with valid credentials
    When: Login request sent
    Then: 200 OK with JWT tokens
    """
    # Setup: Create user
    signup_response = await client.post(
        "/api/auth/signup",
        json={
            "email": "login@test.com",
            "password": "LoginPass123!",
            "store_name": "Login Store"
        }
    )

    # Test: Login
    response = await client.post(
        "/api/auth/login",
        json={
            "email": "login@test.com",
            "password": "LoginPass123!"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "login@test.com"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_login_with_wrong_password_fails(client: AsyncClient):
    """
    Test POST /api/auth/login with incorrect password

    Given: Existing user
    When: Login with wrong password
    Then: 401 Unauthorized
    """
    # Setup
    await client.post(
        "/api/auth/signup",
        json={
            "email": "wrongpass@test.com",
            "password": "CorrectPass123!",
            "store_name": "Store"
        }
    )

    # Test: Wrong password
    response = await client.post(
        "/api/auth/login",
        json={
            "email": "wrongpass@test.com",
            "password": "WrongPass123!"
        }
    )

    assert response.status_code == 401


# ============================================================================
# TOKEN TESTS
# ============================================================================

@pytest.mark.integration
@pytest.mark.asyncio
async def test_refresh_token_returns_new_access_token(client: AsyncClient):
    """
    Test POST /api/auth/refresh

    Given: Valid refresh token
    When: Refresh request sent
    Then: New access token returned
    """
    # Setup: Signup to get tokens
    signup_response = await client.post(
        "/api/auth/signup",
        json={
            "email": "refresh@test.com",
            "password": "Pass123!",
            "store_name": "Store"
        }
    )
    refresh_token = signup_response.json()["refresh_token"]

    # Test: Refresh
    response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_protected_endpoint_requires_authentication(client: AsyncClient):
    """
    Test GET /api/analytics/overview without auth

    Given: No authentication header
    When: Protected endpoint accessed
    Then: 401 Unauthorized
    """
    response = await client.get("/api/analytics/overview")
    assert response.status_code == 401
