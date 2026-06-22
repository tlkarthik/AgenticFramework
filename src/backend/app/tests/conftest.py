"""
Nexora Production - Complete Test Infrastructure
Provides fixtures and utilities for all test types.
"""

import asyncio
import os
import uuid
from datetime import datetime, timedelta
from typing import AsyncGenerator, Optional
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

# Import app modules
from app.main import app
from app.core.database import Base, get_db, set_tenant_context
from app.core.models import Tenant, TeamMember, APIKey, SearchEvent, ClickEvent
from app.auth.jwt_handler import create_access_token
from app.auth.api_keys import APIKeyManager


# ============================================================================
# PYTEST CONFIGURATION
# ============================================================================

pytest_plugins = ("pytest_asyncio",)


def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


# ============================================================================
# DATABASE FIXTURES
# ============================================================================

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://nexora:nexora_dev_password@localhost:5432/nexora_test"
)


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,  # Disable connection pooling for tests
        echo=False
    )

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Drop all tables after tests
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    Provide a clean database session for each test.
    Uses transaction rollback for fast cleanup.
    """
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with async_session() as session:
        # Start a transaction
        async with session.begin():
            yield session
            # Rollback transaction after test
            await session.rollback()


@pytest_asyncio.fixture
async def override_get_db(db_session):
    """Override the get_db dependency with test session."""
    async def _override_get_db():
        yield db_session

    # Override dependency
    app.dependency_overrides[get_db] = _override_get_db

    yield

    # Clean up
    app.dependency_overrides.clear()


# ============================================================================
# HTTP CLIENT FIXTURES
# ============================================================================

@pytest_asyncio.fixture
async def client(override_get_db) -> AsyncGenerator[AsyncClient, None]:
    """
    Async HTTP client for API testing.
    No authentication - use for public endpoints or manual auth.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def authenticated_client(
    client: AsyncClient,
    test_tenant_with_owner
) -> AsyncClient:
    """
    Pre-authenticated HTTP client (owner role).
    Ready to call protected endpoints.
    """
    tenant, owner = test_tenant_with_owner

    # Create JWT token
    token = create_access_token(
        tenant_id=str(tenant.id),
        tenant_slug=tenant.slug,
        user_id=str(owner.id),
        role=owner.role,
        plan=tenant.plan
    )

    # Add authorization header
    client.headers["Authorization"] = f"Bearer {token}"

    return client


@pytest_asyncio.fixture
async def owner_client(authenticated_client: AsyncClient) -> AsyncClient:
    """Client authenticated as owner role (alias for clarity)."""
    return authenticated_client


@pytest_asyncio.fixture
async def manager_client(
    client: AsyncClient,
    test_tenant_with_manager
) -> AsyncClient:
    """Client authenticated as manager role."""
    tenant, manager = test_tenant_with_manager

    token = create_access_token(
        tenant_id=str(tenant.id),
        tenant_slug=tenant.slug,
        user_id=str(manager.id),
        role=manager.role,
        plan=tenant.plan
    )

    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest_asyncio.fixture
async def analyst_client(
    client: AsyncClient,
    test_tenant_with_analyst
) -> AsyncClient:
    """Client authenticated as analyst role (read-only)."""
    tenant, analyst = test_tenant_with_analyst

    token = create_access_token(
        tenant_id=str(tenant.id),
        tenant_slug=tenant.slug,
        user_id=str(analyst.id),
        role=analyst.role,
        plan=tenant.plan
    )

    client.headers["Authorization"] = f"Bearer {token}"
    return client


# ============================================================================
# TENANT & USER FIXTURES
# ============================================================================

@pytest_asyncio.fixture
async def test_tenant(db_session: AsyncSession) -> Tenant:
    """
    Create a test tenant with default settings.
    """
    tenant = Tenant(
        slug=f"test_tenant_{uuid.uuid4().hex[:8]}",
        store_name="Test Store",
        industry="fashion",
        region="mumbai",
        language="en",
        plan="trial",
        onboarding_state="signup",
        monthly_search_quota=10000,
        qdrant_collection_name=f"test_{uuid.uuid4().hex[:8]}_products"
    )

    db_session.add(tenant)
    await db_session.flush()

    return tenant


@pytest_asyncio.fixture
async def test_tenant_with_owner(db_session: AsyncSession) -> tuple[Tenant, TeamMember]:
    """
    Create a test tenant with an owner team member.
    Returns: (tenant, owner)
    """
    # Create tenant
    tenant = Tenant(
        slug=f"test_tenant_{uuid.uuid4().hex[:8]}",
        store_name="Test Store",
        industry="fashion",
        region="mumbai",
        language="en",
        plan="trial",
        onboarding_state="signup"
    )
    db_session.add(tenant)
    await db_session.flush()

    # Create owner
    owner = TeamMember(
        tenant_id=tenant.id,
        email=f"owner_{uuid.uuid4().hex[:8]}@test.com",
        password_hash="$2b$12$dummy_hash_for_testing",
        role="owner",
        accepted_at=datetime.utcnow()
    )
    db_session.add(owner)
    await db_session.flush()

    return tenant, owner


@pytest_asyncio.fixture
async def test_tenant_with_manager(db_session: AsyncSession) -> tuple[Tenant, TeamMember]:
    """Create tenant with manager role member."""
    tenant = Tenant(
        slug=f"test_tenant_{uuid.uuid4().hex[:8]}",
        store_name="Test Store",
        plan="trial"
    )
    db_session.add(tenant)
    await db_session.flush()

    manager = TeamMember(
        tenant_id=tenant.id,
        email=f"manager_{uuid.uuid4().hex[:8]}@test.com",
        password_hash="$2b$12$dummy_hash",
        role="manager",
        accepted_at=datetime.utcnow()
    )
    db_session.add(manager)
    await db_session.flush()


    return tenant, manager


@pytest_asyncio.fixture
async def test_tenant_with_analyst(db_session: AsyncSession) -> tuple[Tenant, TeamMember]:
    """Create tenant with analyst role member (read-only)."""
    tenant = Tenant(
        slug=f"test_tenant_{uuid.uuid4().hex[:8]}",
        store_name="Test Store",
        plan="trial"
    )
    db_session.add(tenant)
    await db_session.flush()

    analyst = TeamMember(
        tenant_id=tenant.id,
        email=f"analyst_{uuid.uuid4().hex[:8]}@test.com",
        password_hash="$2b$12$dummy_hash",
        role="analyst",
        accepted_at=datetime.utcnow()
    )
    db_session.add(analyst)
    await db_session.flush()


    return tenant, analyst


@pytest_asyncio.fixture
async def two_tenants(db_session: AsyncSession) -> tuple[Tenant, Tenant]:
    """
    Create two isolated tenants for cross-tenant isolation tests.
    Returns: (tenant_a, tenant_b)
    """
    tenant_a = Tenant(
        slug=f"tenant_a_{uuid.uuid4().hex[:8]}",
        store_name="Tenant A Store",
        industry="fashion",
        region="mumbai",
        plan="trial"
    )

    tenant_b = Tenant(
        slug=f"tenant_b_{uuid.uuid4().hex[:8]}",
        store_name="Tenant B Store",
        industry="electronics",
        region="dubai",
        plan="trial"
    )

    db_session.add_all([tenant_a, tenant_b])
    await db_session.flush()


    return tenant_a, tenant_b


# ============================================================================
# API KEY FIXTURES
# ============================================================================

@pytest_asyncio.fixture
async def test_api_key(db_session: AsyncSession, test_tenant: Tenant) -> tuple[str, str]:
    """
    Create a valid API key for widget testing.
    Returns: (full_key_string, key_prefix)
    """
    manager = APIKeyManager(db_session)

    full_key, key_prefix = await manager.generate_key(
        tenant_id=test_tenant.id,
        name="Test Widget Key",
        scope="search",
        created_by=None
    )

    return full_key, key_prefix


@pytest_asyncio.fixture
async def api_key_string(test_api_key: tuple[str, str]) -> str:
    """Just the API key string (for headers)."""
    full_key, _ = test_api_key
    return full_key


@pytest_asyncio.fixture
async def widget_client(client: AsyncClient, api_key_string: str) -> AsyncClient:
    """
    HTTP client with API key authentication (for widget/search tests).
    """
    client.headers["X-API-Key"] = api_key_string
    client.headers["X-Consent-Token"] = "test_consent_token"  # DPDP compliance
    return client


# ============================================================================
# DATA SEEDING FIXTURES
# ============================================================================

@pytest_asyncio.fixture
async def tenant_with_search_events(
    db_session: AsyncSession,
    test_tenant: Tenant
) -> Tenant:
    """
    Create tenant with sample search events for analytics testing.
    """
    # Set tenant context for RLS
    await set_tenant_context(db_session, test_tenant.id)

    # Create 10 search events
    for i in range(10):
        event = SearchEvent(
            tenant_id=test_tenant.id,
            session_id=f"session_{i % 3}",  # 3 unique sessions
            query=f"laptop {i}",
            result_count=5,
            latency_ms=150.0,
            timestamp=datetime.utcnow() - timedelta(hours=i)
        )
        db_session.add(event)

    await db_session.flush()
    return test_tenant


@pytest_asyncio.fixture
async def tenant_with_click_events(
    db_session: AsyncSession,
    test_tenant: Tenant
) -> Tenant:
    """
    Create tenant with sample click events for analytics testing.
    """
    await set_tenant_context(db_session, test_tenant.id)

    # Create 3 click events
    for i in range(3):
        event = ClickEvent(
            tenant_id=test_tenant.id,
            session_id=f"session_{i}",
            query=f"laptop {i}",
            clicked_sku=f"LAP{i:03d}",
            rank=1,
            timestamp=datetime.utcnow() - timedelta(hours=i)
        )
        db_session.add(event)

    await db_session.flush()
    return test_tenant


# ============================================================================
# MOCK FIXTURES (External Services)
# ============================================================================

@pytest.fixture
def mock_openai():
    """
    Mock OpenAI API for copilot tests.
    Returns canned responses without real API calls.
    """
    mock = AsyncMock()
    mock.chat.completions.create = AsyncMock(return_value=MagicMock(
        choices=[MagicMock(
            message=MagicMock(
                content="Test copilot response: boost laptop SKU001 by 1.5x"
            )
        )],
        usage=MagicMock(
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150
        )
    ))
    return mock


@pytest.fixture
def mock_shopify_api():
    """
    Mock Shopify API for OAuth and sync tests.
    """
    mock = MagicMock()
    mock.get_products = AsyncMock(return_value=[
        {
            "id": 1,
            "title": "Test Product",
            "variants": [{"sku": "TEST001", "price": "99.99"}]
        }
    ])
    return mock


@pytest.fixture
def mock_qdrant_client():
    """
    Mock Qdrant client for vector search tests.
    """
    mock = MagicMock()
    mock.search = AsyncMock(return_value=[
        MagicMock(
            id="LAP001",
            score=0.95,
            payload={
                "sku": "LAP001",
                "title": "Dell Laptop",
                "price": 89999,
                "category": "electronics"
            }
        )
    ])
    return mock


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

async def create_sample_products(count: int = 10) -> list[dict]:
    """
    Generate sample product data for testing.
    """
    return [
        {
            "sku": f"SKU{i:03d}",
            "title": f"Product {i}",
            "description": f"Test product description {i}",
            "price": i * 1000,
            "category": "test_category",
            "in_stock": True,
            "image_url": f"https://example.com/product{i}.jpg"
        }
        for i in range(count)
    ]


async def seed_search_events(
    db_session: AsyncSession,
    tenant_id: uuid.UUID,
    count: int = 20
) -> None:
    """
    Create fake search history for testing analytics.
    """
    await set_tenant_context(db_session, tenant_id)

    for i in range(count):
        event = SearchEvent(
            tenant_id=tenant_id,
            session_id=f"session_{i % 5}",
            query=f"query {i}",
            result_count=5 if i % 10 != 0 else 0,  # 10% zero results
            latency_ms=150.0 + (i * 10),
            timestamp=datetime.utcnow() - timedelta(hours=count - i)
        )
        db_session.add(event)

    await db_session.flush()


async def seed_analytics_data(
    db_session: AsyncSession,
    tenant_id: uuid.UUID,
    searches: int = 10,
    clicks: int = 3
) -> None:
    """
    Create sample analytics data with specified searches and clicks.
    Useful for testing CTR calculations.
    """
    await set_tenant_context(db_session, tenant_id)

    # Create search events
    for i in range(searches):
        event = SearchEvent(
            tenant_id=tenant_id,
            session_id=f"session_{i % 3}",
            query=f"laptop",
            result_count=10,
            latency_ms=150.0,
            timestamp=datetime.utcnow() - timedelta(minutes=i)
        )
        db_session.add(event)

    # Create click events
    for i in range(clicks):
        event = ClickEvent(
            tenant_id=tenant_id,
            session_id=f"session_{i}",
            query="laptop",
            clicked_sku=f"LAP{i:03d}",
            rank=i + 1,
            timestamp=datetime.utcnow() - timedelta(minutes=i)
        )
        db_session.add(event)

    await db_session.flush()


# Export helper functions for use in tests
__all__ = [
    "create_sample_products",
    "seed_search_events",
    "seed_analytics_data",
]
