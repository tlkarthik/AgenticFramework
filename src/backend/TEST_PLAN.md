# 🧪 **Nexora Production - Comprehensive Test Plan**

**Version:** 1.0  
**Date:** June 13, 2026  
**Status:** Draft - Awaiting Approval  
**Target:** 100+ tests for production readiness

---

## **Executive Summary**

### **Current State:**
- ✅ **30 tests written** (tenant isolation, auth, RBAC)
- ❌ **0 tests executed**
- ❌ **No integration tests**
- ❌ **Core features untested**

### **Target State:**
- ✅ **85 total tests** (30 existing + 55 new)
- ✅ **All tests passing**
- ✅ **All API endpoints validated**
- ✅ **Core user flows tested**
- ✅ **Production ready**

### **Timeline:**
- **Phase 1 (Day 1):** Run existing 30 tests, fix failures
- **Phase 2 (Day 2-3):** Add critical integration tests (25 tests)
- **Phase 3 (Day 4-5):** Add feature tests (30 tests)
- **Phase 4 (Day 6):** Performance & security tests
- **Phase 5 (Day 7):** Final validation & sign-off

---

## **Test Organization**

### **Test Categories:**

| Category | Priority | Tests Existing | Tests Needed | Total | Status |
|----------|----------|----------------|--------------|-------|--------|
| **Security Foundation** | P0 | 30 | 0 | 30 | ✍️ Written |
| **API Integration** | P0 | 0 | 34 | 34 | ❌ Missing |
| **Core Features** | P0 | 0 | 15 | 15 | ❌ Missing |
| **User Flows** | P1 | 0 | 6 | 6 | ❌ Missing |
| **Error Handling** | P1 | 0 | 10 | 10 | ❌ Missing |
| **Performance** | P2 | 0 | 5 | 5 | ❌ Missing |
| **TOTAL** | - | **30** | **70** | **100** | 30% Done |

---

## **Phase 1: Validate Existing Tests (Day 1)**

### **Objective:** Ensure foundation is solid

### **Tests to Execute:**

#### **1.1 Tenant Isolation Tests (9 tests)**

**File:** `test_tenant_isolation.py`

| # | Test Name | What It Tests | Pass Criteria |
|---|-----------|---------------|---------------|
| 1 | `test_search_events_never_cross_tenants` | Tenant A can't see Tenant B's searches | ✅ Only own events visible |
| 2 | `test_click_events_never_cross_tenants` | Tenant A can't see Tenant B's clicks | ✅ Only own clicks visible |
| 3 | `test_team_members_never_cross_tenants` | Tenant A can't see Tenant B's team | ✅ Only own team visible |
| 4 | `test_api_keys_scoped_to_tenant` | API key maps to correct tenant | ✅ Keys isolated |
| 5 | `test_cache_never_crosses_tenants` | Redis cache isolated | ✅ No cache leakage |
| 6 | `test_rls_blocks_queries_without_tenant_context` | RLS blocks when context not set | ✅ Returns 0 rows |
| 7 | `test_api_request_respects_tenant_isolation` | End-to-end API isolation | ✅ HTTP requests isolated |
| 8 | `test_qdrant_collections_isolated` | Vector DB per tenant | ⚠️ TO ADD |
| 9 | `test_cross_tenant_sql_injection_blocked` | SQL injection blocked | ⚠️ TO ADD |

**Commands:**
```bash
cd e:/Nexrora/Nexora/src/backend
pytest app/tests/test_tenant_isolation.py -v --tb=short
```

**Expected Outcome:** 7/9 tests pass (2 need to be added)

---

#### **1.2 Authentication Tests (11 tests)**

**File:** `test_authentication.py`

| # | Test Name | What It Tests | Pass Criteria |
|---|-----------|---------------|---------------|
| 1 | `test_jwt_contains_tenant_context` | JWT has tenant_id, slug, role, plan | ✅ All fields present |
| 2 | `test_jwt_expiry_validation` | Expired tokens rejected | ✅ 401 Unauthorized |
| 3 | `test_refresh_token_type_validation` | Access vs refresh tokens | ✅ Types correct |
| 4 | `test_extract_tenant_context_from_jwt` | TenantContext extraction | ✅ Object created |
| 5 | `test_password_hashing_is_bcrypt` | Passwords hashed | ✅ bcrypt used |
| 6 | `test_passwords_are_salted` | Same password → different hash | ✅ Unique hashes |
| 7 | `test_api_key_generation` | Keys generated securely | ✅ Format correct |
| 8 | `test_api_key_validation` | Key validation works | ✅ Valid keys pass |
| 9 | `test_api_key_revocation` | Revoked keys fail | ✅ Blocked |
| 10 | `test_api_key_expiry` | Expired keys fail | ✅ Blocked |
| 11 | `test_tenant_context_permission_helpers` | Permission methods work | ✅ Logic correct |

**Commands:**
```bash
pytest app/tests/test_authentication.py -v
```

**Expected Outcome:** 11/11 tests pass

---

#### **1.3 RBAC Tests (10 tests)**

**File:** `test_rbac.py`

| # | Test Name | What It Tests | Pass Criteria |
|---|-----------|---------------|---------------|
| 1 | `test_owner_has_all_permissions` | Owner role permissions | ✅ All true |
| 2 | `test_manager_has_limited_permissions` | Manager permissions | ✅ Correct subset |
| 3 | `test_analyst_is_read_only` | Analyst read-only | ✅ No write perms |
| 4 | `test_developer_has_api_access_only` | Developer perms | ✅ API keys only |
| 5 | `test_api_key_has_no_role_permissions` | API keys no roles | ✅ All false |
| 6 | `test_require_owner_decorator_allows_owner` | Decorator allows | ✅ No exception |
| 7 | `test_require_owner_decorator_blocks_manager` | Decorator blocks | ✅ 403 raised |
| 8 | `test_require_role_decorator_with_multiple_roles` | Multiple roles | ✅ Works |
| 9 | `test_decorator_blocks_api_keys` | API keys blocked | ✅ Exception |
| 10 | `test_rbac_permission_matrix` | Full matrix | ✅ All correct |

**Commands:**
```bash
pytest app/tests/test_rbac.py -v
```

**Expected Outcome:** 10/10 tests pass

---

### **Phase 1 Success Criteria:**

```
✅ All 30 existing tests pass
✅ No critical failures
✅ Test infrastructure works
✅ Database, Redis, Qdrant connections work

If ANY test fails → STOP, fix immediately
```

**Estimated Time:** 2-4 hours (including fixing any failures)

---

## **Phase 2: Critical Integration Tests (Day 2-3)**

### **Objective:** Validate actual API endpoints work

### **2.1 Authentication API Tests (6 tests)**

**New File:** `test_api_authentication.py`

```python
"""
Integration tests for authentication API endpoints.
Tests actual HTTP API calls via FastAPI test client.
"""

import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_signup_creates_tenant_and_returns_jwt(client: AsyncClient):
    """
    Test: POST /api/auth/signup
    
    Given: Valid email, password, store_name
    When: Signup request sent
    Then: 
      - Status 201 Created
      - Response has access_token, refresh_token
      - Tenant created in database
      - Owner team member created
      - JWT contains tenant context
    """
    response = await client.post("/api/auth/signup", json={
        "email": "newretailer@test.com",
        "password": "SecurePass123!",
        "store_name": "New Retail Store"
    })
    
    assert response.status_code == 201
    data = response.json()
    
    assert "access_token" in data
    assert "refresh_token" in data
    assert "tenant" in data
    assert data["tenant"]["slug"] == "new_retail_store"
    assert data["user"]["role"] == "owner"


@pytest.mark.asyncio
async def test_signup_with_duplicate_email_fails(client: AsyncClient):
    """
    Test: POST /api/auth/signup with existing email
    
    Given: Email already exists
    When: Signup with same email
    Then: 400 Bad Request with clear error message
    """
    # First signup
    await client.post("/api/auth/signup", json={
        "email": "duplicate@test.com",
        "password": "Pass123!",
        "store_name": "Store One"
    })
    
    # Duplicate signup
    response = await client.post("/api/auth/signup", json={
        "email": "duplicate@test.com",
        "password": "DifferentPass123!",
        "store_name": "Store Two"
    })
    
    assert response.status_code == 400
    assert "email" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_with_correct_credentials_returns_jwt(client: AsyncClient):
    """
    Test: POST /api/auth/login
    
    Given: Existing user with valid credentials
    When: Login request sent
    Then: 200 OK with JWT tokens
    """
    # Setup: Create user
    signup_response = await client.post("/api/auth/signup", json={
        "email": "login@test.com",
        "password": "LoginPass123!",
        "store_name": "Login Store"
    })
    
    # Test: Login
    response = await client.post("/api/auth/login", json={
        "email": "login@test.com",
        "password": "LoginPass123!"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "login@test.com"


@pytest.mark.asyncio
async def test_login_with_wrong_password_fails(client: AsyncClient):
    """
    Test: POST /api/auth/login with incorrect password
    
    Given: Existing user
    When: Login with wrong password
    Then: 401 Unauthorized
    """
    # Setup
    await client.post("/api/auth/signup", json={
        "email": "wrongpass@test.com",
        "password": "CorrectPass123!",
        "store_name": "Store"
    })
    
    # Test: Wrong password
    response = await client.post("/api/auth/login", json={
        "email": "wrongpass@test.com",
        "password": "WrongPass123!"
    })
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token_returns_new_access_token(client: AsyncClient):
    """
    Test: POST /api/auth/refresh
    
    Given: Valid refresh token
    When: Refresh request sent
    Then: New access token returned
    """
    # Setup: Signup to get tokens
    signup_response = await client.post("/api/auth/signup", json={
        "email": "refresh@test.com",
        "password": "Pass123!",
        "store_name": "Store"
    })
    refresh_token = signup_response.json()["refresh_token"]
    
    # Test: Refresh
    response = await client.post("/api/auth/refresh", json={
        "refresh_token": refresh_token
    })
    
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_protected_endpoint_requires_authentication(client: AsyncClient):
    """
    Test: GET /api/analytics/overview without auth
    
    Given: No authentication header
    When: Protected endpoint accessed
    Then: 401 Unauthorized
    """
    response = await client.get("/api/analytics/overview")
    assert response.status_code == 401
```

**Priority:** 🔴 P0 - Critical  
**Estimated Time:** 3 hours

---

### **2.2 Onboarding API Tests (7 tests)**

**New File:** `test_api_onboarding.py`

```python
"""
Integration tests for onboarding flow.
"""

@pytest.mark.asyncio
async def test_onboarding_flow_complete_journey(
    client: AsyncClient,
    authenticated_client: AsyncClient
):
    """
    Test: Complete 4-step onboarding flow
    
    Flow:
      1. Signup → state = "signup"
      2. PATCH /api/onboard/workspace → state = "workspace"
      3. POST /api/onboard/csv → state = "catalog"
      4. POST /api/onboard/features → state = "features"
      5. POST /api/onboard/complete → state = "complete"
    """
    # Step 1: Signup
    signup_response = await client.post("/api/auth/signup", json={
        "email": "onboard@test.com",
        "password": "Pass123!",
        "store_name": "Onboard Store"
    })
    token = signup_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Verify initial state
    assert signup_response.json()["tenant"]["onboarding_state"] == "signup"
    
    # Step 2: Workspace
    response = await client.patch(
        "/api/onboard/workspace",
        headers=headers,
        json={
            "industry": "fashion",
            "region": "mumbai",
            "language": "en"
        }
    )
    assert response.status_code == 200
    # TODO: Verify state changed to "workspace"
    
    # Step 3: CSV Upload
    csv_content = b"sku,title,price\nSKU001,Product 1,999\nSKU002,Product 2,1999"
    response = await client.post(
        "/api/onboard/csv",
        headers=headers,
        files={"file": ("products.csv", csv_content, "text/csv")}
    )
    assert response.status_code == 200
    assert "job_id" in response.json()
    
    # Step 4: Features
    response = await client.post(
        "/api/onboard/features",
        headers=headers,
        json={
            "hybrid_search": True,
            "recommendations": True,
            "voice_search": False
        }
    )
    assert response.status_code == 200
    
    # Step 5: Complete
    response = await client.post(
        "/api/onboard/complete",
        headers=headers
    )
    assert response.status_code == 200
    # TODO: Verify state = "complete"


@pytest.mark.asyncio
async def test_csv_upload_validation_rejects_invalid_format(
    authenticated_client: AsyncClient
):
    """
    Test: POST /api/onboard/csv with invalid CSV
    
    Given: CSV missing required columns
    When: Upload attempted
    Then: 422 Validation Error with details
    """
    # Missing 'sku' column
    csv_content = b"title,price\nProduct,999"
    
    response = await authenticated_client.post(
        "/api/onboard/csv",
        files={"file": ("bad.csv", csv_content, "text/csv")}
    )
    
    assert response.status_code == 422
    error = response.json()["detail"]
    assert "sku" in error.lower()


@pytest.mark.asyncio
async def test_csv_upload_progress_tracking(
    authenticated_client: AsyncClient
):
    """
    Test: GET /api/onboard/progress/{job_id}
    
    Given: CSV upload in progress
    When: Progress endpoint polled
    Then: Returns progress percentage and status
    """
    # Upload CSV
    csv_content = b"sku,title,price\n" + b"\n".join(
        f"SKU{i:03d},Product {i},{i*100}".encode() 
        for i in range(100)
    )
    
    upload_response = await authenticated_client.post(
        "/api/onboard/csv",
        files={"file": ("products.csv", csv_content, "text/csv")}
    )
    job_id = upload_response.json()["job_id"]
    
    # Check progress
    response = await authenticated_client.get(
        f"/api/onboard/progress/{job_id}"
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "progress" in data  # 0-100
    assert "status" in data    # pending/processing/complete/failed
    assert data["progress"] >= 0 and data["progress"] <= 100
```

**Priority:** 🔴 P0 - Critical  
**Estimated Time:** 4 hours

---

### **2.3 Search API Tests (5 tests)**

**New File:** `test_api_search.py`

```python
"""
Integration tests for search API (widget endpoints).
"""

@pytest.mark.asyncio
async def test_search_with_valid_api_key_returns_results(
    client: AsyncClient,
    tenant_with_products,
    api_key
):
    """
    Test: POST /v1/search
    
    Given: Valid API key and products indexed
    When: Search request sent
    Then: Returns matching products
    """
    response = await client.post(
        "/v1/search",
        headers={
            "X-API-Key": api_key,
            "X-Consent-Token": "test_consent"
        },
        json={
            "query": "laptop",
            "top_k": 10
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "results" in data
    assert "total_found" in data
    assert "latency_ms" in data
    assert isinstance(data["results"], list)


@pytest.mark.asyncio
async def test_search_without_api_key_fails(client: AsyncClient):
    """
    Test: POST /v1/search without X-API-Key
    
    Given: No API key header
    When: Search attempted
    Then: 401 Unauthorized
    """
    response = await client.post(
        "/v1/search",
        json={"query": "laptop"}
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_search_without_consent_token_fails(
    client: AsyncClient,
    api_key
):
    """
    Test: POST /v1/search without X-Consent-Token (DPDP compliance)
    
    Given: API key but no consent
    When: Search attempted
    Then: 451 Unavailable For Legal Reasons
    """
    response = await client.post(
        "/v1/search",
        headers={"X-API-Key": api_key},
        json={"query": "laptop"}
    )
    
    assert response.status_code == 451


@pytest.mark.asyncio
async def test_search_respects_rate_limit(
    client: AsyncClient,
    api_key
):
    """
    Test: Rate limiting (100 req/min per tenant)
    
    Given: Valid API key
    When: >100 requests in 1 minute
    Then: 429 Too Many Requests
    """
    headers = {
        "X-API-Key": api_key,
        "X-Consent-Token": "test"
    }
    
    # Send 101 requests
    for i in range(101):
        response = await client.post(
            "/v1/search",
            headers=headers,
            json={"query": f"test {i}"}
        )
        
        if i < 100:
            assert response.status_code in [200, 404]
        else:
            # 101st request should be rate limited
            assert response.status_code == 429


@pytest.mark.asyncio
async def test_search_click_tracking_works(
    client: AsyncClient,
    api_key
):
    """
    Test: POST /v1/click
    
    Given: Search session
    When: Click event sent
    Then: 204 No Content, event logged
    """
    response = await client.post(
        "/v1/click",
        headers={
            "X-API-Key": api_key,
            "X-Consent-Token": "test"
        },
        json={
            "session_id": "test_session",
            "query": "laptop",
            "clicked_sku": "LAP001",
            "rank": 1
        }
    )
    
    assert response.status_code == 204
```

**Priority:** 🔴 P0 - Critical (core product feature!)  
**Estimated Time:** 3 hours

---

### **2.4 Analytics API Tests (5 tests)**

**New File:** `test_api_analytics.py`

```python
"""
Integration tests for analytics API.
"""

@pytest.mark.asyncio
async def test_analytics_overview_returns_kpis(
    authenticated_client: AsyncClient
):
    """
    Test: GET /api/analytics/overview
    
    Given: Authenticated user with search history
    When: Overview requested
    Then: Returns KPIs (searches, sessions, CTR, revenue)
    """
    response = await authenticated_client.get("/api/analytics/overview")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "searches_today" in data
    assert "sessions_today" in data
    assert "ctr" in data
    assert "revenue_attributed" in data
    
    assert isinstance(data["searches_today"], int)
    assert data["ctr"] >= 0 and data["ctr"] <= 100


@pytest.mark.asyncio
async def test_analytics_traffic_returns_timeseries(
    authenticated_client: AsyncClient
):
    """
    Test: GET /api/analytics/traffic
    
    Given: Date range parameters
    When: Traffic data requested
    Then: Returns time series data
    """
    from datetime import date, timedelta
    
    start_date = (date.today() - timedelta(days=7)).isoformat()
    end_date = date.today().isoformat()
    
    response = await authenticated_client.get(
        f"/api/analytics/traffic?start_date={start_date}&end_date={end_date}"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "timeseries" in data
    assert isinstance(data["timeseries"], list)


@pytest.mark.asyncio
async def test_analytics_top_queries_aggregates_correctly(
    authenticated_client: AsyncClient,
    db_session
):
    """
    Test: GET /api/analytics/top-queries
    
    Given: Search events in database
    When: Top queries requested
    Then: Returns sorted list with counts
    """
    # TODO: Seed test data
    # - Query "laptop" searched 10 times
    # - Query "phone" searched 5 times
    # - Query "tv" searched 2 times
    
    response = await authenticated_client.get("/api/analytics/top-queries")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "queries" in data
    # TODO: Verify ordering (laptop > phone > tv)


@pytest.mark.asyncio
async def test_analytics_zero_results_detection(
    authenticated_client: AsyncClient
):
    """
    Test: GET /api/analytics/zero-results
    
    Given: Searches with 0 results
    When: Zero-results endpoint called
    Then: Returns list of queries that found nothing
    """
    response = await authenticated_client.get("/api/analytics/zero-results")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "queries" in data
    assert isinstance(data["queries"], list)


@pytest.mark.asyncio
async def test_analytics_respects_tenant_isolation(
    client: AsyncClient,
    tenant_a_token,
    tenant_b_token
):
    """
    Test: Analytics data isolated between tenants
    
    Given: 2 tenants with different search history
    When: Each queries analytics
    Then: Only see their own data
    """
    # Query as Tenant A
    response_a = await client.get(
        "/api/analytics/overview",
        headers={"Authorization": f"Bearer {tenant_a_token}"}
    )
    
    # Query as Tenant B
    response_b = await client.get(
        "/api/analytics/overview",
        headers={"Authorization": f"Bearer {tenant_b_token}"}
    )
    
    # Should have different data
    assert response_a.json() != response_b.json()
```

**Priority:** 🟡 P1 - High  
**Estimated Time:** 3 hours

---

### **2.5 Team Management API Tests (4 tests)**

**New File:** `test_api_team.py`

```python
"""
Integration tests for team management API.
"""

@pytest.mark.asyncio
async def test_invite_team_member_as_owner(
    owner_client: AsyncClient
):
    """
    Test: POST /api/team/invite
    
    Given: Authenticated as owner
    When: Invite request sent
    Then: Invitation created with token
    """
    response = await owner_client.post(
        "/api/team/invite",
        json={
            "email": "newmember@test.com",
            "role": "manager"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "invite_token" in data
    assert "invite_url" in data


@pytest.mark.asyncio
async def test_invite_team_member_as_analyst_fails(
    analyst_client: AsyncClient
):
    """
    Test: POST /api/team/invite as analyst (RBAC)
    
    Given: Authenticated as analyst (read-only)
    When: Invite attempted
    Then: 403 Forbidden
    """
    response = await analyst_client.post(
        "/api/team/invite",
        json={
            "email": "newmember@test.com",
            "role": "analyst"
        }
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_team_members_shows_only_own_team(
    owner_client: AsyncClient,
    tenant_b_client: AsyncClient
):
    """
    Test: GET /api/team/members (tenant isolation)
    
    Given: 2 tenants with different teams
    When: Each lists members
    Then: Only see their own team
    """
    # Tenant A lists members
    response_a = await owner_client.get("/api/team/members")
    members_a = response_a.json()["members"]
    
    # Tenant B lists members
    response_b = await tenant_b_client.get("/api/team/members")
    members_b = response_b.json()["members"]
    
    # No overlap
    emails_a = {m["email"] for m in members_a}
    emails_b = {m["email"] for m in members_b}
    assert emails_a.isdisjoint(emails_b)


@pytest.mark.asyncio
async def test_change_member_role_as_owner(
    owner_client: AsyncClient,
    db_session
):
    """
    Test: PATCH /api/team/member/{id}/role
    
    Given: Team member exists
    When: Owner changes their role
    Then: Role updated successfully
    """
    # TODO: Create test member
    member_id = "test-member-id"
    
    response = await owner_client.patch(
        f"/api/team/member/{member_id}/role",
        json={"role": "analyst"}
    )
    
    assert response.status_code == 200
```

**Priority:** 🟡 P1 - High  
**Estimated Time:** 2 hours

---

### **2.6 Settings API Tests (4 tests)**

**New File:** `test_api_settings.py`

```python
"""
Integration tests for settings API.
"""

@pytest.mark.asyncio
async def test_create_api_key_returns_full_key_once(
    owner_client: AsyncClient
):
    """
    Test: POST /api/settings/api-keys
    
    Given: Authenticated owner
    When: API key created
    Then: Full key returned (only time shown)
    """
    response = await owner_client.post(
        "/api/settings/api-keys",
        json={
            "name": "Production Widget",
            "scopes": ["search", "click"]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "key" in data  # Full key (only time visible)
    assert data["key"].startswith("nxr_live_")
    assert len(data["key"]) > 30
    
    # List keys - should NOT show full key
    list_response = await owner_client.get("/api/settings/api-keys")
    keys = list_response.json()["keys"]
    
    for key in keys:
        assert "key" not in key
        assert "key_prefix" in key


@pytest.mark.asyncio
async def test_revoke_api_key(
    owner_client: AsyncClient,
    test_api_key
):
    """
    Test: DELETE /api/settings/api-keys/{id}
    
    Given: Existing API key
    When: Revocation requested
    Then: Key no longer works for search
    """
    key_id, full_key = test_api_key
    
    # Revoke
    response = await owner_client.delete(
        f"/api/settings/api-keys/{key_id}"
    )
    assert response.status_code == 200
    
    # Try to use revoked key
    search_response = await owner_client.post(
        "/v1/search",
        headers={"X-API-Key": full_key},
        json={"query": "laptop"}
    )
    assert search_response.status_code == 401


@pytest.mark.asyncio
async def test_get_workspace_settings(
    owner_client: AsyncClient
):
    """
    Test: GET /api/settings/workspace
    
    Given: Authenticated user
    When: Workspace settings requested
    Then: Returns tenant settings
    """
    response = await owner_client.get("/api/settings/workspace")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "store_name" in data
    assert "industry" in data
    assert "region" in data


@pytest.mark.asyncio
async def test_update_workspace_settings(
    owner_client: AsyncClient
):
    """
    Test: PATCH /api/settings/workspace
    
    Given: New settings values
    When: Update requested
    Then: Settings updated successfully
    """
    response = await owner_client.patch(
        "/api/settings/workspace",
        json={
            "store_name": "Updated Store Name",
            "industry": "electronics"
        }
    )
    
    assert response.status_code == 200
    
    # Verify
    get_response = await owner_client.get("/api/settings/workspace")
    assert get_response.json()["store_name"] == "Updated Store Name"
```

**Priority:** 🟡 P1 - High  
**Estimated Time:** 2 hours

---

### **2.7 Copilot API Tests (3 tests)**

**New File:** `test_api_copilot.py`

```python
"""
Integration tests for AI copilot API.
"""

@pytest.mark.asyncio
async def test_copilot_chat_responds(
    owner_client: AsyncClient,
    mock_openai
):
    """
    Test: POST /api/copilot/chat
    
    Given: Authenticated user with copilot access
    When: Chat message sent
    Then: AI response returned
    """
    response = await owner_client.post(
        "/api/copilot/chat",
        json={
            "message": "How can I improve search for laptops?",
            "context": {}
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "response" in data
    assert "intent" in data
    assert isinstance(data["response"], str)


@pytest.mark.asyncio
async def test_copilot_apply_rule_creates_adjustment(
    owner_client: AsyncClient
):
    """
    Test: POST /api/copilot/apply-rule
    
    Given: Rule parameters
    When: Apply rule requested
    Then: Rule created and affects search
    """
    response = await owner_client.post(
        "/api/copilot/apply-rule",
        json={
            "rule_type": "boost_product",
            "parameters": {
                "sku": "LAP001",
                "boost_factor": 1.5
            },
            "duration": "7d"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "rule_id" in data
    assert "affected_skus" in data


@pytest.mark.asyncio
async def test_copilot_blocked_for_analyst(
    analyst_client: AsyncClient
):
    """
    Test: POST /api/copilot/chat as analyst (RBAC)
    
    Given: Authenticated as analyst
    When: Copilot access attempted
    Then: 403 Forbidden
    """
    response = await analyst_client.post(
        "/api/copilot/chat",
        json={"message": "test"}
    )
    
    assert response.status_code == 403
```

**Priority:** 🟠 P2 - Medium  
**Estimated Time:** 2 hours

---

## **Phase 2 Summary**

**New Tests:** 34 integration tests  
**Estimated Time:** 21 hours (3 days)  
**Priority:** P0-P1 (Critical to High)

**Files Created:**
- `test_api_authentication.py` (6 tests)
- `test_api_onboarding.py` (7 tests)
- `test_api_search.py` (5 tests)
- `test_api_analytics.py` (5 tests)
- `test_api_team.py` (4 tests)
- `test_api_settings.py` (4 tests)
- `test_api_copilot.py` (3 tests)

---

## **Phase 3: Error Handling & Edge Cases (Day 4-5)**

### **3.1 Validation Error Tests (5 tests)**

**New File:** `test_validation_errors.py`

```python
"""
Tests for input validation and error messages.
"""

@pytest.mark.asyncio
async def test_signup_with_invalid_email_returns_422():
    """Invalid email format"""
    pass

@pytest.mark.asyncio
async def test_signup_with_weak_password_returns_422():
    """Password too short (<8 chars)"""
    pass

@pytest.mark.asyncio
async def test_search_with_empty_query_returns_422():
    """Empty search query"""
    pass

@pytest.mark.asyncio
async def test_csv_upload_with_non_csv_file_returns_422():
    """Wrong file type"""
    pass

@pytest.mark.asyncio
async def test_api_key_with_invalid_scope_returns_422():
    """Invalid scope value"""
    pass
```

**Priority:** 🟠 P2  
**Time:** 2 hours

---

### **3.2 Security Attack Tests (5 tests)**

**New File:** `test_security_attacks.py`

```python
"""
Tests for common security attacks.
"""

@pytest.mark.asyncio
async def test_sql_injection_in_search_query_blocked():
    """SQL injection attempt in search"""
    pass

@pytest.mark.asyncio
async def test_xss_in_product_name_sanitized():
    """XSS script in product name"""
    pass

@pytest.mark.asyncio
async def test_path_traversal_in_file_upload_blocked():
    """Path traversal attempt"""
    pass

@pytest.mark.asyncio
async def test_jwt_token_tampering_detected():
    """Modified JWT signature"""
    pass

@pytest.mark.asyncio
async def test_brute_force_login_rate_limited():
    """100 failed login attempts"""
    pass
```

**Priority:** 🔴 P0  
**Time:** 3 hours

---

## **Phase 4: Performance Tests (Day 6)**

### **4.1 Latency Tests (3 tests)**

**New File:** `test_performance.py`

```python
"""
Performance and latency tests.
"""

@pytest.mark.asyncio
async def test_search_warm_latency_under_200ms():
    """Cached search <200ms"""
    pass

@pytest.mark.asyncio
async def test_search_cold_latency_under_800ms():
    """Uncached search <800ms"""
    pass

@pytest.mark.asyncio
async def test_analytics_overview_under_500ms():
    """Dashboard KPIs <500ms"""
    pass
```

**Priority:** 🟠 P2  
**Time:** 2 hours

---

### **4.2 Load Tests (2 tests)**

```python
@pytest.mark.asyncio
async def test_concurrent_searches_from_same_tenant():
    """10 parallel searches work"""
    pass

@pytest.mark.asyncio
async def test_multiple_tenants_concurrent_isolation():
    """100 tenants searching simultaneously isolated"""
    pass
```

**Priority:** 🟠 P2  
**Time:** 2 hours

---

## **Phase 5: Final Validation (Day 7)**

### **5.1 End-to-End User Flows (2 tests)**

**New File:** `test_e2e_flows.py`

```python
"""
Complete user journey tests.
"""

@pytest.mark.asyncio
async def test_complete_retailer_journey():
    """
    Full flow:
    1. Signup
    2. Complete onboarding (4 steps)
    3. Create API key
    4. Search as widget
    5. View analytics
    6. Use copilot
    7. Invite team member
    """
    pass

@pytest.mark.asyncio
async def test_multi_tenant_complete_isolation():
    """
    2 retailers complete journey simultaneously
    Verify total isolation at every step
    """
    pass
```

**Priority:** 🔴 P0  
**Time:** 4 hours

---

## **Test Infrastructure Required**

### **New Fixtures (conftest.py)**

```python
"""
Shared test fixtures.
"""

import pytest
from httpx import AsyncClient
from app.main import app

@pytest.fixture
async def client():
    """Async HTTP client for API testing"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
async def authenticated_client(client: AsyncClient):
    """Pre-authenticated client (owner role)"""
    # Signup
    response = await client.post("/api/auth/signup", json={
        "email": f"test_{uuid.uuid4()}@test.com",
        "password": "TestPass123!",
        "store_name": "Test Store"
    })
    token = response.json()["access_token"]
    
    # Add auth header
    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest.fixture
async def owner_client(authenticated_client):
    """Client authenticated as owner"""
    return authenticated_client


@pytest.fixture
async def analyst_client(client: AsyncClient, db_session):
    """Client authenticated as analyst (read-only)"""
    # Create tenant + analyst user
    # ... 
    return client


@pytest.fixture
async def tenant_with_products(db_session, qdrant_client):
    """Tenant with sample products indexed"""
    tenant = create_tenant(...)
    products = [
        {"sku": "LAP001", "title": "Dell Laptop", "price": 89999},
        {"sku": "LAP002", "title": "HP Laptop", "price": 75999},
        {"sku": "PHN001", "title": "iPhone 15", "price": 99999},
    ]
    # Ingest to Qdrant
    return tenant, products


@pytest.fixture
async def api_key(db_session, tenant):
    """Generate valid API key"""
    manager = APIKeyManager(db_session)
    full_key, prefix = await manager.generate_key(
        tenant_id=tenant.id,
        name="Test Key",
        scope="search"
    )
    return full_key


@pytest.fixture
def mock_openai(monkeypatch):
    """Mock OpenAI API for copilot tests"""
    from unittest.mock import AsyncMock
    
    mock = AsyncMock()
    mock.chat.completions.create.return_value = {
        "choices": [{
            "message": {
                "content": "Test copilot response"
            }
        }]
    }
    monkeypatch.setattr("app.copilot.openai_client", mock)
    return mock
```

---

## **Complete Test Suite Summary**

### **Total Tests: 85**

| Category | Tests | Priority | Time | Status |
|----------|-------|----------|------|--------|
| **Existing Tests** | | | | |
| Tenant Isolation | 9 | P0 | - | ✍️ Written |
| Authentication | 11 | P0 | - | ✍️ Written |
| RBAC | 10 | P0 | - | ✍️ Written |
| **New Integration Tests** | | | | |
| Auth API | 6 | P0 | 3h | ❌ TODO |
| Onboarding API | 7 | P0 | 4h | ❌ TODO |
| Search API | 5 | P0 | 3h | ❌ TODO |
| Analytics API | 5 | P1 | 3h | ❌ TODO |
| Team API | 4 | P1 | 2h | ❌ TODO |
| Settings API | 4 | P1 | 2h | ❌ TODO |
| Copilot API | 3 | P2 | 2h | ❌ TODO |
| **Error Handling** | | | | |
| Validation Errors | 5 | P2 | 2h | ❌ TODO |
| Security Attacks | 5 | P0 | 3h | ❌ TODO |
| **Performance** | | | | |
| Latency Tests | 3 | P2 | 2h | ❌ TODO |
| Load Tests | 2 | P2 | 2h | ❌ TODO |
| **End-to-End** | | | | |
| User Flows | 2 | P0 | 4h | ❌ TODO |
| **Infrastructure** | | | | |
| Fixtures | 10 | P0 | 2h | ❌ TODO |
| **TOTAL** | **85** | - | **34h** | **35% Done** |

---

## **Execution Timeline**

### **7-Day Test Implementation Plan**

```
Day 1 (Mon):
├─ Run existing 30 tests (2h)
├─ Fix any failures (2h)
├─ Add test infrastructure (2h)
└─ Status: Foundation validated

Day 2 (Tue):
├─ Auth API tests (3h)
├─ Onboarding API tests (4h)
└─ Status: 13 tests added

Day 3 (Wed):
├─ Search API tests (3h)
├─ Analytics API tests (3h)
└─ Status: 10 tests added

Day 4 (Thu):
├─ Team API tests (2h)
├─ Settings API tests (2h)
├─ Copilot API tests (2h)
└─ Status: 11 tests added

Day 5 (Fri):
├─ Validation error tests (2h)
├─ Security attack tests (3h)
└─ Status: 10 tests added

Day 6 (Sat):
├─ Performance tests (2h)
├─ Load tests (2h)
└─ Status: 5 tests added

Day 7 (Sun):
├─ E2E flow tests (4h)
├─ Full suite execution (1h)
├─ Coverage report (1h)
└─ Status: Complete

TOTAL: 85 tests, 34 hours work
```

---

## **Success Criteria**

### **Phase 1: Foundation**
```
✅ All 30 existing tests pass
✅ 0 critical failures
✅ Test infrastructure operational
```

### **Phase 2: Integration**
```
✅ All 34 API endpoints tested
✅ Core features validated (search, onboarding)
✅ Tenant isolation proven at API level
```

### **Phase 3: Robustness**
```
✅ Error handling tested
✅ Security attacks blocked
✅ Edge cases covered
```

### **Phase 4: Performance**
```
✅ Search latency <200ms (warm)
✅ Search latency <800ms (cold)
✅ Concurrent requests work
```

### **Phase 5: Production Ready**
```
✅ All 85 tests pass
✅ >80% code coverage
✅ E2E flows validated
✅ Architect sign-off obtained
```

---

## **Risk Mitigation**

### **Risk 1: Tests Fail on First Run**
**Mitigation:** Budget 4 hours on Day 1 for debugging  
**Fallback:** Stop all new development until fixed

### **Risk 2: Integration Tests Take Longer**
**Mitigation:** Prioritize P0 tests first  
**Fallback:** Ship with 65 tests minimum (P0 + P1)

### **Risk 3: Performance Tests Fail**
**Mitigation:** Profile and optimize  
**Fallback:** Document as known issue, fix in next sprint

### **Risk 4: E2E Tests Too Complex**
**Mitigation:** Start with happy path only  
**Fallback:** Manual QA for full flows

---

## **Deliverables**

### **Day 7 Outputs:**

1. ✅ **85 passing tests**
2. ✅ **Coverage report** (HTML + terminal)
3. ✅ **Test execution logs**
4. ✅ **Performance benchmarks**
5. ✅ **Architect sign-off** ✍️
6. ✅ **Production deployment approval** 🚀

---

## **Approval & Sign-Off**

```
Test Plan Author: AI Assistant
Date Created: June 13, 2026
Version: 1.0

Reviewed by: ________________
Date: ________________

Approved by: ________________ (Architect)
Date: ________________

Status: ⏳ Awaiting Approval
```

---

## **Next Steps**

**Immediate:** Get approval on this test plan  
**Then:** Execute Phase 1 (run existing 30 tests)  
**Goal:** 85 tests complete in 7 days

**Ready to start?** 🚀

