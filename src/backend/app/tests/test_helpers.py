"""
Nexora Production - Test Helper Utilities
Common functions used across multiple test files.
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.models import Tenant, TeamMember, SearchEvent, ClickEvent, APIKey
from app.core.database import set_tenant_context
from app.auth.api_keys import APIKeyManager


# ============================================================================
# TENANT CREATION HELPERS
# ============================================================================

async def create_tenant_with_members(
    db_session: AsyncSession,
    slug: Optional[str] = None,
    member_count: int = 3,
    roles: Optional[list[str]] = None
) -> tuple[Tenant, list[TeamMember]]:
    """
    Create a tenant with multiple team members.

    Args:
        db_session: Database session
        slug: Custom slug (default: auto-generated)
        member_count: Number of team members to create
        roles: List of roles (default: ["owner", "manager", "analyst"])

    Returns:
        (tenant, list_of_team_members)
    """
    if slug is None:
        slug = f"test_tenant_{uuid.uuid4().hex[:8]}"

    if roles is None:
        roles = ["owner", "manager", "analyst"]

    # Create tenant
    tenant = Tenant(
        slug=slug,
        store_name=f"Test Store {slug}",
        industry="fashion",
        region="mumbai",
        plan="trial"
    )
    db_session.add(tenant)
    await db_session.flush()

    # Create team members
    members = []
    for i in range(min(member_count, len(roles))):
        member = TeamMember(
            tenant_id=tenant.id,
            email=f"{roles[i]}{i}_{uuid.uuid4().hex[:6]}@test.com",
            password_hash="$2b$12$dummy_hash_for_testing",
            role=roles[i],
            accepted_at=datetime.utcnow()
        )
        db_session.add(member)
        members.append(member)

    await db_session.flush()
    await db_session.refresh(tenant)
    for member in members:
        await db_session.refresh(member)

    return tenant, members


# ============================================================================
# DATA SEEDING HELPERS
# ============================================================================

async def seed_search_and_click_events(
    db_session: AsyncSession,
    tenant_id: uuid.UUID,
    search_count: int = 10,
    click_count: int = 3,
    hours_ago: int = 24
) -> dict:
    """
    Create sample search and click events for analytics testing.

    Args:
        db_session: Database session
        tenant_id: Tenant UUID
        search_count: Number of search events to create
        click_count: Number of click events to create
        hours_ago: How many hours back to start events

    Returns:
        Dict with created events metadata
    """
    await set_tenant_context(db_session, tenant_id)

    searches = []
    clicks = []
    session_ids = [f"session_{i}" for i in range(3)]  # 3 unique sessions

    # Create search events
    for i in range(search_count):
        event = SearchEvent(
            tenant_id=tenant_id,
            session_id=session_ids[i % 3],
            query=f"test query {i}",
            result_count=10 if i % 5 != 0 else 0,  # 20% zero-result rate
            latency_ms=150.0 + (i * 10),
            timestamp=datetime.utcnow() - timedelta(hours=hours_ago) + timedelta(hours=i)
        )
        db_session.add(event)
        searches.append(event)

    # Create click events
    for i in range(click_count):
        event = ClickEvent(
            tenant_id=tenant_id,
            session_id=session_ids[i % 3],
            query=f"test query {i}",
            clicked_sku=f"SKU{i:03d}",
            rank=i + 1,
            timestamp=datetime.utcnow() - timedelta(hours=hours_ago) + timedelta(hours=i)
        )
        db_session.add(event)
        clicks.append(event)

    await db_session.flush()

    return {
        "search_count": len(searches),
        "click_count": len(clicks),
        "ctr": (len(clicks) / len(searches) * 100) if searches else 0,
        "sessions": len(set(session_ids[:search_count]))
    }


async def create_analytics_scenario(
    db_session: AsyncSession,
    tenant_id: uuid.UUID,
    scenario: str = "healthy"
) -> dict:
    """
    Create pre-defined analytics scenarios for testing.

    Scenarios:
        - "healthy": Good CTR, few zero-results
        - "low_ctr": Many searches, few clicks
        - "high_zero_results": 50% zero-result rate
        - "no_activity": No searches or clicks

    Returns:
        Dict with scenario metadata
    """
    await set_tenant_context(db_session, tenant_id)

    scenarios_map = {
        "healthy": {"searches": 100, "clicks": 25, "zero_result_rate": 0.05},
        "low_ctr": {"searches": 100, "clicks": 3, "zero_result_rate": 0.10},
        "high_zero_results": {"searches": 50, "clicks": 5, "zero_result_rate": 0.50},
        "no_activity": {"searches": 0, "clicks": 0, "zero_result_rate": 0.0},
    }

    config = scenarios_map.get(scenario, scenarios_map["healthy"])

    # Create searches
    for i in range(config["searches"]):
        has_results = (i / config["searches"]) > config["zero_result_rate"]
        event = SearchEvent(
            tenant_id=tenant_id,
            session_id=f"session_{i % 10}",
            query=f"query_{i % 20}",  # Repeated queries for top-queries test
            result_count=10 if has_results else 0,
            latency_ms=150.0,
            timestamp=datetime.utcnow() - timedelta(hours=i)
        )
        db_session.add(event)

    # Create clicks
    for i in range(config["clicks"]):
        event = ClickEvent(
            tenant_id=tenant_id,
            session_id=f"session_{i % 5}",
            query=f"query_{i % 10}",
            clicked_sku=f"SKU{i:03d}",
            rank=1,
            timestamp=datetime.utcnow() - timedelta(hours=i)
        )
        db_session.add(event)

    await db_session.flush()

    return {
        "scenario": scenario,
        "searches": config["searches"],
        "clicks": config["clicks"],
        "expected_ctr": (config["clicks"] / config["searches"] * 100) if config["searches"] > 0 else 0,
        "expected_zero_result_rate": config["zero_result_rate"] * 100
    }


# ============================================================================
# PRODUCT DATA GENERATORS
# ============================================================================

def generate_sample_products(count: int = 10, category: str = "electronics") -> list[dict]:
    """
    Generate sample product data for search testing.

    Returns:
        List of product dicts ready for Qdrant ingestion
    """
    products = []

    for i in range(count):
        product = {
            "sku": f"SKU{i:04d}",
            "title": f"Test {category.title()} Product {i}",
            "description": f"High quality {category} product with amazing features. Model: TP{i:04d}",
            "price": (i + 1) * 1000,
            "category": category,
            "subcategory": f"{category}_sub_{i % 3}",
            "brand": f"Brand_{i % 5}",
            "in_stock": i % 4 != 0,  # 75% in stock
            "stock_quantity": (i + 1) * 10 if i % 4 != 0 else 0,
            "rating": round(3.5 + (i % 3) * 0.5, 1),
            "review_count": i * 10,
            "image_url": f"https://example.com/product{i}.jpg",
            "tags": [category, f"tag_{i % 3}", "featured" if i % 5 == 0 else "regular"],
        }
        products.append(product)

    return products


def generate_indian_fashion_products(count: int = 20) -> list[dict]:
    """Generate Indian fashion products for realistic testing."""
    categories = ["sarees", "kurtas", "lehengas", "salwar_kameez"]
    fabrics = ["silk", "cotton", "georgette", "chiffon", "velvet"]
    colors = ["red", "blue", "green", "gold", "maroon", "pink"]

    products = []

    for i in range(count):
        product = {
            "sku": f"FSH{i:04d}",
            "title": f"{colors[i % len(colors)].title()} {fabrics[i % len(fabrics)].title()} {categories[i % len(categories)].title()}",
            "description": f"Beautiful {colors[i % len(colors)]} {categories[i % len(categories)]} made from premium {fabrics[i % len(fabrics)]}",
            "price": 2000 + (i * 500),
            "category": "fashion",
            "subcategory": categories[i % len(categories)],
            "fabric": fabrics[i % len(fabrics)],
            "color": colors[i % len(colors)],
            "brand": f"Designer_{i % 3}",
            "in_stock": True,
            "occasion": ["wedding", "party", "casual"][i % 3],
            "size": ["S", "M", "L", "XL"][i % 4],
            "rating": 4.0 + (i % 10) / 10,
            "image_url": f"https://example.com/fashion{i}.jpg",
        }
        products.append(product)

    return products


# ============================================================================
# ASSERTION HELPERS
# ============================================================================

def assert_tenant_isolation(
    tenant_a_data: list,
    tenant_b_data: list,
    message: str = "Tenant data leaked across boundaries"
):
    """
    Assert that two tenant datasets have no overlap.

    Raises AssertionError if any data crosses tenant boundaries.
    """
    # Extract IDs from both datasets
    if tenant_a_data and hasattr(tenant_a_data[0], 'id'):
        a_ids = {str(item.id) for item in tenant_a_data}
        b_ids = {str(item.id) for item in tenant_b_data}
    elif tenant_a_data and isinstance(tenant_a_data[0], dict):
        a_ids = {item.get('id') or item.get('sku') for item in tenant_a_data}
        b_ids = {item.get('id') or item.get('sku') for item in tenant_b_data}
    else:
        # Fallback: convert to strings
        a_ids = {str(item) for item in tenant_a_data}
        b_ids = {str(item) for item in tenant_b_data}

    overlap = a_ids & b_ids

    assert not overlap, f"{message}. Overlapping IDs: {overlap}"


def assert_valid_jwt(token: str, expected_tenant_slug: str = None):
    """
    Assert that a JWT token is valid and optionally check tenant.

    Raises AssertionError if token is invalid or tenant doesn't match.
    """
    from app.auth.jwt_handler import verify_token

    payload = verify_token(token)

    assert "sub" in payload, "JWT missing 'sub' claim"
    assert "tenant_id" in payload, "JWT missing 'tenant_id' claim"
    assert "tenant_slug" in payload, "JWT missing 'tenant_slug' claim"
    assert "role" in payload, "JWT missing 'role' claim"

    if expected_tenant_slug:
        assert payload["tenant_slug"] == expected_tenant_slug, \
            f"Expected tenant '{expected_tenant_slug}', got '{payload['tenant_slug']}'"


def assert_valid_api_key_format(key: str):
    """
    Assert that an API key has the correct format.

    Format: nxr_live_<32chars>
    """
    from app.core.config import get_settings

    settings = get_settings()
    prefix = settings.API_KEY_PREFIX + "live_"

    assert key.startswith(prefix), f"API key must start with '{prefix}'"
    assert len(key) >= len(prefix) + 20, "API key too short"
    assert "_" not in key[len(prefix):], "API key contains invalid characters"


# ============================================================================
# TIME HELPERS
# ============================================================================

def assert_recent_timestamp(timestamp: datetime, max_age_seconds: int = 60):
    """
    Assert that a timestamp is recent (within max_age_seconds).

    Useful for testing created_at, updated_at fields.
    """
    now = datetime.utcnow()
    age = (now - timestamp).total_seconds()

    assert age <= max_age_seconds, \
        f"Timestamp too old: {age:.1f}s ago (max: {max_age_seconds}s)"
    assert age >= -5, \
        f"Timestamp is in the future: {age:.1f}s from now"


# ============================================================================
# CLEANUP HELPERS
# ============================================================================

async def cleanup_tenant_data(
    db_session: AsyncSession,
    tenant_id: uuid.UUID
):
    """
    Delete all data for a tenant (cascade delete).

    Use in cleanup fixtures or when testing data deletion.
    """
    from app.core.models import Tenant
    from sqlalchemy import select, delete

    # Just delete the tenant - cascade will handle rest
    stmt = delete(Tenant).where(Tenant.id == tenant_id)
    await db_session.execute(stmt)
    await db_session.flush()


# ============================================================================
# EXPORT ALL HELPERS
# ============================================================================

__all__ = [
    # Tenant creation
    "create_tenant_with_members",

    # Data seeding
    "seed_search_and_click_events",
    "create_analytics_scenario",

    # Product generators
    "generate_sample_products",
    "generate_indian_fashion_products",

    # Assertions
    "assert_tenant_isolation",
    "assert_valid_jwt",
    "assert_valid_api_key_format",
    "assert_recent_timestamp",

    # Cleanup
    "cleanup_tenant_data",
]
