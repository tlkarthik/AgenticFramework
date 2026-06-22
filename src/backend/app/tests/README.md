# 🧪 Nexora Test Infrastructure

**Complete test infrastructure with fixtures, helpers, and utilities.**

---

## **Quick Start**

### **Run All Tests**

```bash
cd e:/Nexrora/Nexora/src/backend
pytest app/tests/ -v
```

### **Run Specific Test Categories**

```bash
# Security tests only
pytest app/tests/ -v -m security

# Integration tests only
pytest app/tests/ -v -m integration

# Unit tests only
pytest app/tests/ -v -m unit

# Skip slow tests
pytest app/tests/ -v -m "not slow"
```

### **Run with Coverage**

```bash
pytest app/tests/ -v --cov=app --cov-report=html
# Open htmlcov/index.html to see coverage report
```

### **Run Single Test File**

```bash
pytest app/tests/test_tenant_isolation.py -v
```

### **Run Single Test Function**

```bash
pytest app/tests/test_authentication.py::test_jwt_contains_tenant_context -v
```

---

## **Test Infrastructure Components**

### **1. Fixtures (conftest.py)**

#### **Database Fixtures**

```python
@pytest.fixture
async def db_session() -> AsyncSession:
    """
    Clean database session with automatic rollback.
    Each test gets isolated database state.
    """
```

#### **HTTP Client Fixtures**

| Fixture | Description | Authentication | Use For |
|---------|-------------|----------------|---------|
| `client` | Basic HTTP client | None | Public endpoints, manual auth |
| `authenticated_client` | Pre-authenticated client | Owner JWT | Protected endpoints |
| `owner_client` | Owner role client | Owner JWT | Admin operations |
| `manager_client` | Manager role client | Manager JWT | Team management tests |
| `analyst_client` | Analyst role client | Analyst JWT | Read-only tests |
| `widget_client` | API key authenticated | API Key + Consent | Search widget tests |

**Example:**

```python
async def test_get_analytics(authenticated_client):
    response = await authenticated_client.get("/api/analytics/overview")
    assert response.status_code == 200
```

#### **Tenant & User Fixtures**

| Fixture | Description | Returns |
|---------|-------------|---------|
| `test_tenant` | Basic tenant | `Tenant` |
| `test_tenant_with_owner` | Tenant + owner | `(Tenant, TeamMember)` |
| `test_tenant_with_manager` | Tenant + manager | `(Tenant, TeamMember)` |
| `test_tenant_with_analyst` | Tenant + analyst | `(Tenant, TeamMember)` |
| `two_tenants` | Two isolated tenants | `(Tenant, Tenant)` |

**Example:**

```python
async def test_tenant_isolation(two_tenants, db_session):
    tenant_a, tenant_b = two_tenants
    
    # Create data for tenant A
    event = SearchEvent(tenant_id=tenant_a.id, query="test")
    db_session.add(event)
    await db_session.commit()
    
    # Verify tenant B can't see it
    await set_tenant_context(db_session, tenant_b.id)
    events = await get_search_events(db_session)
    assert len(events) == 0  # Isolated!
```

#### **API Key Fixtures**

```python
@pytest.fixture
async def test_api_key() -> tuple[str, str]:
    """
    Returns: (full_key, key_prefix)
    """

@pytest.fixture
async def api_key_string() -> str:
    """
    Just the key string for headers.
    """
```

#### **Data Seeding Fixtures**

```python
@pytest.fixture
async def tenant_with_search_events(db_session, test_tenant) -> Tenant:
    """
    Tenant with 10 sample search events.
    Ready for analytics testing.
    """

@pytest.fixture
async def tenant_with_click_events(db_session, test_tenant) -> Tenant:
    """
    Tenant with 3 sample click events.
    """
```

#### **Mock Fixtures**

```python
@pytest.fixture
def mock_openai():
    """Mock OpenAI API (no real API calls)."""

@pytest.fixture
def mock_shopify_api():
    """Mock Shopify API."""

@pytest.fixture
def mock_qdrant_client():
    """Mock Qdrant vector search."""
```

---

### **2. Helper Functions (test_helpers.py)**

#### **Tenant Creation**

```python
from app.tests.test_helpers import create_tenant_with_members

async def test_something(db_session):
    tenant, members = await create_tenant_with_members(
        db_session,
        member_count=3,
        roles=["owner", "manager", "analyst"]
    )
    
    owner = members[0]
    assert owner.role == "owner"
```

#### **Data Seeding**

```python
from app.tests.test_helpers import seed_search_and_click_events

async def test_ctr_calculation(db_session, test_tenant):
    # Seed 10 searches, 3 clicks
    stats = await seed_search_and_click_events(
        db_session,
        test_tenant.id,
        search_count=10,
        click_count=3
    )
    
    assert stats["ctr"] == 30.0  # 3/10 * 100
```

#### **Analytics Scenarios**

```python
from app.tests.test_helpers import create_analytics_scenario

async def test_low_ctr_detection(db_session, test_tenant):
    scenario = await create_analytics_scenario(
        db_session,
        test_tenant.id,
        scenario="low_ctr"  # 100 searches, 3 clicks
    )
    
    # Now test analytics endpoint
    analytics = await get_analytics(test_tenant.id)
    assert analytics["ctr"] < 5.0
```

**Available Scenarios:**
- `"healthy"`: Good CTR, few zero-results
- `"low_ctr"`: Many searches, few clicks
- `"high_zero_results"`: 50% zero-result rate
- `"no_activity"`: No searches or clicks

#### **Product Generators**

```python
from app.tests.test_helpers import generate_sample_products

async def test_search(widget_client):
    # Generate 20 products for testing
    products = generate_sample_products(count=20, category="electronics")
    
    # Ingest into Qdrant
    await ingest_products(products)
    
    # Test search
    response = await widget_client.post("/v1/search", json={"query": "electronics"})
    assert response.status_code == 200
```

#### **Assertion Helpers**

```python
from app.tests.test_helpers import (
    assert_tenant_isolation,
    assert_valid_jwt,
    assert_valid_api_key_format,
    assert_recent_timestamp
)

# Test tenant isolation
assert_tenant_isolation(tenant_a_data, tenant_b_data, "Search events leaked!")

# Test JWT structure
token = create_access_token(...)
assert_valid_jwt(token, expected_tenant_slug="lg_electronics")

# Test API key format
key = await generate_api_key(...)
assert_valid_api_key_format(key)

# Test timestamps
assert_recent_timestamp(tenant.created_at, max_age_seconds=60)
```

---

## **Writing Tests**

### **Test File Template**

```python
"""
Test module for [feature name].
"""

import pytest
from httpx import AsyncClient

from app.core.models import Tenant


@pytest.mark.asyncio
async def test_feature_works(authenticated_client: AsyncClient, test_tenant: Tenant):
    """
    Test that [feature] works as expected.
    
    Given: [preconditions]
    When: [action]
    Then: [expected result]
    """
    # Arrange
    # ... setup
    
    # Act
    response = await authenticated_client.get("/api/endpoint")
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "expected_field" in data
```

### **Test Naming Convention**

```python
# Good test names (descriptive, clear what's being tested)
async def test_signup_creates_tenant_and_returns_jwt():
    pass

async def test_search_without_api_key_fails_with_401():
    pass

async def test_analyst_cannot_invite_team_members():
    pass

# Bad test names (vague, unclear)
async def test_signup():
    pass

async def test_search():
    pass

async def test_team():
    pass
```

### **Test Markers**

```python
# Mark slow tests (>5 seconds)
@pytest.mark.slow
async def test_large_csv_upload():
    pass

# Mark integration tests
@pytest.mark.integration
async def test_shopify_oauth_flow():
    pass

# Mark security-critical tests
@pytest.mark.security
async def test_tenant_isolation():
    pass
```

### **Testing Async Code**

All tests must use `@pytest.mark.asyncio` decorator:

```python
@pytest.mark.asyncio
async def test_async_endpoint(authenticated_client):
    response = await authenticated_client.get("/api/analytics/overview")
    assert response.status_code == 200
```

### **Testing Protected Endpoints**

```python
@pytest.mark.asyncio
async def test_protected_endpoint_requires_auth(client: AsyncClient):
    """Test that endpoint blocks unauthenticated requests."""
    # Without auth header
    response = await client.get("/api/analytics/overview")
    assert response.status_code == 401
```

```python
@pytest.mark.asyncio
async def test_protected_endpoint_allows_authenticated(authenticated_client: AsyncClient):
    """Test that endpoint allows authenticated requests."""
    # With auth header (from fixture)
    response = await authenticated_client.get("/api/analytics/overview")
    assert response.status_code == 200
```

### **Testing RBAC**

```python
@pytest.mark.asyncio
async def test_analyst_cannot_invite_team(analyst_client: AsyncClient):
    """Test that analyst role (read-only) cannot invite team members."""
    response = await analyst_client.post(
        "/api/team/invite",
        json={"email": "new@test.com", "role": "manager"}
    )
    
    assert response.status_code == 403  # Forbidden
```

### **Testing Tenant Isolation**

```python
@pytest.mark.security
@pytest.mark.asyncio
async def test_search_never_crosses_tenants(two_tenants, db_session):
    """
    CRITICAL: Verify tenant A cannot search tenant B's products.
    """
    tenant_a, tenant_b = two_tenants
    
    # Setup: Ingest products for tenant B
    await ingest_products(tenant_b.id, [{"sku": "B001", "title": "Secret Product"}])
    
    # Test: Search as tenant A
    await set_tenant_context(db_session, tenant_a.id)
    results = await search_products("Secret Product")
    
    # Assert: No results (tenant B's product not visible)
    assert len(results) == 0, "Tenant isolation violated!"
```

---

## **Common Test Patterns**

### **Pattern 1: Test CRUD Operations**

```python
@pytest.mark.asyncio
async def test_create_update_delete_tenant(db_session):
    # Create
    tenant = Tenant(slug="test", store_name="Test Store")
    db_session.add(tenant)
    await db_session.commit()
    
    # Read
    result = await db_session.get(Tenant, tenant.id)
    assert result is not None
    
    # Update
    result.store_name = "Updated Store"
    await db_session.commit()
    
    # Delete
    await db_session.delete(result)
    await db_session.commit()
```

### **Pattern 2: Test API Endpoint**

```python
@pytest.mark.integration
@pytest.mark.asyncio
async def test_api_endpoint_full_flow(authenticated_client, test_tenant):
    # POST request
    response = await authenticated_client.post(
        "/api/team/invite",
        json={"email": "new@test.com", "role": "manager"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "invite_token" in data
    
    # GET request to verify
    response = await authenticated_client.get("/api/team/members")
    assert response.status_code == 200
    members = response.json()["members"]
    assert any(m["email"] == "new@test.com" for m in members)
```

### **Pattern 3: Test Error Handling**

```python
@pytest.mark.asyncio
async def test_invalid_input_returns_422(authenticated_client):
    """Test validation errors."""
    response = await authenticated_client.post(
        "/api/auth/signup",
        json={
            "email": "not-an-email",  # Invalid email
            "password": "short",       # Too short
            "store_name": ""           # Empty
        }
    )
    
    assert response.status_code == 422  # Validation Error
    errors = response.json()["detail"]
    assert len(errors) >= 3  # 3 validation errors
```

### **Pattern 4: Test Pagination**

```python
@pytest.mark.asyncio
async def test_pagination_works(authenticated_client, db_session, test_tenant):
    # Create 25 search events
    for i in range(25):
        event = SearchEvent(tenant_id=test_tenant.id, query=f"query {i}")
        db_session.add(event)
    await db_session.commit()
    
    # Test page 1
    response = await authenticated_client.get("/api/analytics/searches?page=1&limit=10")
    assert len(response.json()["results"]) == 10
    
    # Test page 2
    response = await authenticated_client.get("/api/analytics/searches?page=2&limit=10")
    assert len(response.json()["results"]) == 10
    
    # Test page 3
    response = await authenticated_client.get("/api/analytics/searches?page=3&limit=10")
    assert len(response.json()["results"]) == 5  # Remaining
```

---

## **Running Tests in CI/CD**

### **GitHub Actions Workflow**

```yaml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_DB: nexora_test
          POSTGRES_USER: nexora
          POSTGRES_PASSWORD: nexora_dev_password
        ports:
          - 5432:5432
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      
      - name: Run tests
        run: |
          pytest app/tests/ -v --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

---

## **Troubleshooting**

### **Issue: Tests hang**

**Cause:** Async fixtures not awaited properly.

**Fix:** Ensure all async fixtures use `@pytest_asyncio.fixture`:

```python
# Wrong
@pytest.fixture
async def my_fixture():
    pass

# Correct
@pytest_asyncio.fixture
async def my_fixture():
    pass
```

### **Issue: Database connection errors**

**Cause:** Test database not created.

**Fix:** Create test database:

```bash
psql -U nexora -c "CREATE DATABASE nexora_test;"
```

Or use Docker:

```bash
docker run -d \
  -e POSTGRES_DB=nexora_test \
  -e POSTGRES_USER=nexora \
  -e POSTGRES_PASSWORD=nexora_dev_password \
  -p 5432:5432 \
  postgres:15
```

### **Issue: Fixtures not found**

**Cause:** conftest.py not in correct location.

**Fix:** Ensure `conftest.py` is in `app/tests/` directory.

### **Issue: Tests fail with "RuntimeError: Event loop is closed"**

**Cause:** Event loop not configured correctly.

**Fix:** Ensure `event_loop` fixture is in conftest.py (already included).

---

## **Best Practices**

✅ **DO:**

- Use descriptive test names
- Test one thing per test
- Use fixtures for common setup
- Clean up test data (automatic with rollback)
- Test both success and failure cases
- Test edge cases
- Use markers to organize tests
- Keep tests fast (<1s each)

❌ **DON'T:**

- Test multiple things in one test
- Use sleep() (use proper async/await)
- Hard-code tenant IDs
- Skip security tests
- Commit commented-out tests
- Use production database for tests

---

## **Coverage Goals**

| Category | Target Coverage | Current |
|----------|-----------------|---------|
| **Core models** | >90% | TBD |
| **API endpoints** | >80% | TBD |
| **Authentication** | 100% | TBD |
| **Tenant isolation** | 100% | TBD |
| **RBAC** | 100% | TBD |
| **Overall** | >80% | TBD |

---

## **Next Steps**

1. ✅ **Run existing 30 tests:**
   ```bash
   pytest app/tests/ -v
   ```

2. ✅ **Add integration tests** (Phase 2 of test plan)

3. ✅ **Add feature tests** (Phase 3 of test plan)

4. ✅ **Achieve 80% coverage**

5. ✅ **Production ready!** 🚀

---

## **Questions?**

Check the [Test Plan](../../TEST_PLAN.md) for the full roadmap (85 tests).

Happy testing! 🧪
