# 🏗️ **What is Test Infrastructure?**

**Simple Answer:** The "setup code" and "helper tools" that make writing tests easier and avoid repetition.

---

## **Analogy: Building a House vs Testing**

### **Building Without Infrastructure:**
```
Every time you build a house:
❌ Mix your own concrete from scratch
❌ Cut every board individually
❌ Make your own nails
❌ Build scaffolding each time

Result: Takes forever, lots of repetition
```

### **Building WITH Infrastructure:**
```
You have:
✅ Ready-mix concrete (just add water)
✅ Pre-cut lumber (standard sizes)
✅ Box of nails (reusable)
✅ Reusable scaffolding

Result: Build faster, focus on the house
```

---

## **Testing Without Infrastructure**

### **Every Test Repeats Setup:**

```python
# test_signup.py
async def test_signup_creates_tenant():
    # Setup database connection (repeated)
    engine = create_async_engine(DATABASE_URL)
    async with AsyncSession(engine) as db:
        
        # Setup HTTP client (repeated)
        async with AsyncClient(app=app, base_url="http://test") as client:
            
            # Cleanup old data (repeated)
            await db.execute("DELETE FROM tenants WHERE email = 'test@example.com'")
            
            # Finally, the actual test
            response = await client.post("/api/auth/signup", json={...})
            assert response.status_code == 201


# test_login.py
async def test_login_works():
    # Setup database connection (REPEATED AGAIN!)
    engine = create_async_engine(DATABASE_URL)
    async with AsyncSession(engine) as db:
        
        # Setup HTTP client (REPEATED AGAIN!)
        async with AsyncClient(app=app, base_url="http://test") as client:
            
            # Create test user (REPEATED AGAIN!)
            await db.execute("INSERT INTO tenants ...")
            
            # Finally, the actual test
            response = await client.post("/api/auth/login", json={...})
            assert response.status_code == 200


# test_analytics.py
async def test_analytics_works():
    # Setup database connection (REPEATED AGAIN!!!)
    # Setup HTTP client (REPEATED AGAIN!!!)
    # Create test tenant (REPEATED AGAIN!!!)
    # Create test user (REPEATED AGAIN!!!)
    # ... MORE REPETITION
```

**Problem:** 
- 90% of code is setup, 10% is actual test
- If database URL changes, update 100 places
- If tenant creation logic changes, update 100 places

---

## **Testing WITH Infrastructure**

### **Setup Once, Use Everywhere:**

```python
# conftest.py (Test Infrastructure File)
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.fixture
async def db_session():
    """Reusable database connection"""
    async with AsyncSessionLocal() as session:
        yield session
        await session.rollback()  # Auto cleanup


@pytest.fixture
async def client():
    """Reusable HTTP client"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
async def test_tenant(db_session):
    """Reusable test tenant with owner"""
    tenant = Tenant(slug="test", store_name="Test Store")
    db_session.add(tenant)
    await db_session.flush()
    
    owner = TeamMember(tenant_id=tenant.id, email="owner@test.com", role="owner")
    db_session.add(owner)
    await db_session.commit()
    
    return tenant, owner


@pytest.fixture
async def authenticated_client(client, test_tenant):
    """Pre-authenticated HTTP client (ready to use!)"""
    tenant, owner = test_tenant
    token = create_access_token(tenant_id=tenant.id, user_id=owner.id, role="owner")
    client.headers["Authorization"] = f"Bearer {token}"
    return client


# NOW YOUR TESTS ARE CLEAN:

# test_signup.py
async def test_signup_creates_tenant(client):  # ← Just ask for what you need!
    response = await client.post("/api/auth/signup", json={...})
    assert response.status_code == 201


# test_login.py
async def test_login_works(client, test_tenant):  # ← Tenant auto-created!
    response = await client.post("/api/auth/login", json={...})
    assert response.status_code == 200


# test_analytics.py
async def test_analytics_works(authenticated_client):  # ← Already logged in!
    response = await authenticated_client.get("/api/analytics/overview")
    assert response.status_code == 200
```

**Benefits:**
- 10% setup, 90% actual test
- Change database URL once (in conftest.py)
- Change tenant creation once (in fixture)
- Tests focus on WHAT they're testing, not HOW to set it up

---

## **What Test Infrastructure Includes**

### **1. Fixtures (Reusable Setup)**

**What:** Python functions decorated with `@pytest.fixture` that provide ready-to-use objects

**Examples from Our Plan:**

```python
@pytest.fixture
async def client():
    """HTTP client for API calls"""
    pass

@pytest.fixture
async def db_session():
    """Database connection"""
    pass

@pytest.fixture
async def authenticated_client():
    """Client already logged in"""
    pass

@pytest.fixture
async def test_tenant():
    """Tenant with sample data"""
    pass

@pytest.fixture
async def api_key():
    """Valid API key for widget"""
    pass

@pytest.fixture
async def tenant_with_products():
    """Tenant with 10 products indexed in Qdrant"""
    pass
```

---

### **2. Test Database Setup**

**What:** Automatic database creation, migration, and cleanup

**Example:**

```python
# conftest.py
@pytest.fixture(scope="session")
async def setup_test_database():
    """
    Create test database once at start of test session
    Run migrations
    Drop database when tests complete
    """
    # Create test database
    await create_test_db("nexora_test")
    
    # Run migrations
    await run_migrations()
    
    yield  # Tests run here
    
    # Cleanup
    await drop_test_db("nexora_test")
```

**Without This:** Every developer has to manually create test DB

**With This:** `pytest` auto-creates and cleans up

---

### **3. Mock Objects (Fake External Services)**

**What:** Fake versions of external APIs (OpenAI, Shopify, etc.)

**Why:** Don't want tests calling real APIs (costs money, slow, unpredictable)

**Example:**

```python
@pytest.fixture
def mock_openai():
    """Fake OpenAI API that returns canned responses"""
    from unittest.mock import AsyncMock
    
    mock = AsyncMock()
    mock.chat.completions.create.return_value = {
        "choices": [{
            "message": {"content": "Test copilot response"}
        }]
    }
    return mock


# Now in your test:
async def test_copilot_chat(authenticated_client, mock_openai):
    response = await authenticated_client.post("/api/copilot/chat", 
        json={"message": "help me"})
    
    # OpenAI was NOT called (fake response used)
    # Test still works!
    # Fast, free, predictable
```

---

### **4. Helper Functions**

**What:** Utility functions used across multiple tests

**Example:**

```python
# test_helpers.py

def create_sample_products(count=10):
    """Generate sample product data"""
    return [
        {
            "sku": f"SKU{i:03d}",
            "title": f"Product {i}",
            "price": i * 100
        }
        for i in range(count)
    ]


async def seed_search_events(db_session, tenant_id, count=20):
    """Create fake search history for testing analytics"""
    for i in range(count):
        event = SearchEvent(
            tenant_id=tenant_id,
            query=f"query {i}",
            result_count=5
        )
        db_session.add(event)
    await db_session.commit()
```

---

### **5. Test Configuration**

**What:** Settings that control how tests run

**File:** `pytest.ini`

```ini
[pytest]
# Test Infrastructure Config

# Use async tests automatically
asyncio_mode = auto

# Where to find tests
testpaths = app/tests

# Markers for organizing tests
markers =
    slow: Tests that take >5 seconds
    integration: Tests that call real APIs
    unit: Fast isolated tests

# Output format
addopts = 
    -v                    # Verbose
    --tb=short            # Short tracebacks
    --strict-markers      # Fail on unknown markers
```

---

## **Real Example: Before vs After**

### **Before Infrastructure (Messy):**

```python
# test_analytics_overview.py

async def test_analytics_calculates_ctr():
    # 30 lines of setup...
    engine = create_async_engine(DATABASE_URL)
    async with AsyncSession(engine) as db:
        # Create tenant
        tenant = Tenant(slug="test", store_name="Test")
        db.add(tenant)
        await db.flush()
        
        # Create owner
        owner = TeamMember(tenant_id=tenant.id, email="test@test.com")
        db.add(owner)
        await db.commit()
        
        # Set RLS context
        await set_tenant_context(db, tenant.id)
        
        # Create 10 search events
        for i in range(10):
            event = SearchEvent(tenant_id=tenant.id, query=f"test {i}")
            db.add(event)
        
        # Create 3 click events
        for i in range(3):
            click = ClickEvent(tenant_id=tenant.id, clicked_sku=f"SKU{i}")
            db.add(click)
        
        await db.commit()
        
        # Create JWT
        token = create_access_token(tenant_id=tenant.id, user_id=owner.id)
        
        # Create HTTP client
        async with AsyncClient(app=app) as client:
            # FINALLY the actual test (2 lines)
            response = await client.get("/api/analytics/overview",
                headers={"Authorization": f"Bearer {token}"})
            
            assert response.json()["ctr"] == 30.0  # 3 clicks / 10 searches
```

**Total:** 40 lines, 95% setup, 5% test

---

### **After Infrastructure (Clean):**

```python
# test_analytics_overview.py

async def test_analytics_calculates_ctr(
    authenticated_client,      # ← Gives you pre-authenticated HTTP client
    db_session,                 # ← Gives you database connection
    test_tenant,                # ← Gives you tenant + owner
    seed_analytics_data         # ← Helper that creates sample events
):
    # Setup (using helper)
    await seed_analytics_data(
        db_session,
        test_tenant.id,
        searches=10,
        clicks=3
    )
    
    # The actual test
    response = await authenticated_client.get("/api/analytics/overview")
    
    assert response.json()["ctr"] == 30.0
```

**Total:** 10 lines, 20% setup, 80% test

---

## **What We Need to Build**

### **For Our Test Plan:**

**File: `conftest.py`** (Main Infrastructure File)

```python
"""
Test Infrastructure for Nexora
Provides fixtures and utilities for all tests
"""

# 1. Database fixtures
@pytest.fixture
async def db_session():
    """Clean database session with auto-rollback"""
    pass

# 2. HTTP client fixtures
@pytest.fixture
async def client():
    """Async HTTP client for API calls"""
    pass

@pytest.fixture
async def authenticated_client():
    """Client already logged in as owner"""
    pass

@pytest.fixture
async def owner_client():
    """Client authenticated as owner role"""
    pass

@pytest.fixture
async def analyst_client():
    """Client authenticated as analyst role (read-only)"""
    pass

# 3. Data fixtures
@pytest.fixture
async def test_tenant():
    """Tenant with owner team member"""
    pass

@pytest.fixture
async def tenant_with_products():
    """Tenant with 10 products indexed in Qdrant"""
    pass

@pytest.fixture
async def api_key():
    """Valid API key for widget testing"""
    pass

# 4. Mock fixtures
@pytest.fixture
def mock_openai():
    """Mock OpenAI API (no real calls)"""
    pass

@pytest.fixture
def mock_shopify_oauth():
    """Mock Shopify OAuth flow"""
    pass

# 5. Helper functions
async def seed_search_events(db, tenant_id, count):
    """Create sample search history"""
    pass

async def seed_analytics_data(db, tenant_id, searches, clicks):
    """Create sample analytics data"""
    pass
```

**Estimated Time to Build:** 2-3 hours  
**Benefit:** Saves 20+ hours writing actual tests

---

## **Why It Matters**

### **Without Infrastructure:**
```
Write 85 tests × 30 lines setup each = 2,550 lines of repetitive code
Time: ~40 hours
Maintenance: Change setup logic in 85 places
```

### **With Infrastructure:**
```
Write infrastructure: 200 lines (once)
Write 85 tests × 5 lines each = 425 lines
Time: ~20 hours
Maintenance: Change setup logic in 1 place
```

**Saves:** 20 hours + easier maintenance

---

## **Real-World Comparison**

### **Without Infrastructure:**
```python
# Every test looks like this (80% setup, 20% test)

async def test_something():
    # Setup database (10 lines)
    # Setup HTTP client (5 lines)
    # Create test data (15 lines)
    # Create auth token (5 lines)
    # ACTUAL TEST (5 lines)
    # Cleanup (5 lines)
```

### **With Infrastructure:**
```python
# Every test looks like this (10% setup, 90% test)

async def test_something(authenticated_client, test_data):
    # ACTUAL TEST (5 lines)
```

---

## **Summary**

**Test Infrastructure = The Plumbing**

Just like a house needs:
- ✅ Plumbing (water pipes)
- ✅ Electrical (power system)
- ✅ Foundation (concrete base)

Tests need:
- ✅ Fixtures (reusable objects)
- ✅ Mocks (fake external services)
- ✅ Helpers (utility functions)

**You build the infrastructure ONCE, then:**
- ✅ Tests are easier to write
- ✅ Tests are easier to read
- ✅ Tests run faster
- ✅ Maintenance is simpler

---

## **What We'll Build First**

**Step 1: Basic Infrastructure** (1 hour)
```python
# conftest.py
- db_session fixture
- client fixture
- test_tenant fixture
```

**Step 2: Auth Infrastructure** (30 min)
```python
- authenticated_client fixture
- owner_client fixture
- analyst_client fixture
```

**Step 3: Data Infrastructure** (1 hour)
```python
- tenant_with_products fixture
- api_key fixture
- seed_analytics_data helper
```

**Total:** 2.5 hours, then write 85 tests easily!

---

## **Next Step**

Want me to **build the test infrastructure first** (2-3 hours)?

Then all 85 tests will be easy to write! 🏗️

