"""
Nexora Production - Consumer Widget Search API
Public endpoints for embedded search widget.
"""

from typing import Optional
import uuid
import time

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from openai import OpenAI
from qdrant_client import QdrantClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db, set_tenant_context
from app.core.models import SearchEvent
from app.auth.dependencies import (
    get_current_tenant,
    verify_dpdp_consent,
    check_rate_limit,
)
from app.auth.jwt_handler import TenantContext
from app.cache.redis_client import get_cache, TenantScopedCache
from app.search.engine import SearchEngine, SearchRequest

settings = get_settings()
router = APIRouter()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class SearchRequestBody(BaseModel):
    """Search request from widget."""
    query: str = Field(..., min_length=1, max_length=500, description="Search query")
    top_k: int = Field(default=10, ge=1, le=50, description="Number of results")
    language: str = Field(default="en", description="Query language (en, hi, ar)")
    session_id: Optional[str] = Field(None, description="Anonymous session UUID")
    filters: Optional[dict] = Field(None, description="Additional filters")


class ProductResult(BaseModel):
    """Single product in search results."""
    sku: str
    title: str
    price: float
    image_url: Optional[str]
    category: Optional[str]
    brand: str
    score: float
    rank: int


class SearchResponseBody(BaseModel):
    """Search response to widget."""
    results: list[ProductResult]
    query_understanding: dict
    total_found: int
    latency_ms: float
    session_id: str  # Echoed back to widget


# ============================================================================
# SEARCH ENDPOINT
# ============================================================================

@router.post("/search", response_model=SearchResponseBody)
async def search_products(
    body: SearchRequestBody,
    tenant: TenantContext = Depends(get_current_tenant),
    consent: bool = Depends(verify_dpdp_consent),
    rate_limit: bool = Depends(check_rate_limit),
    cache: TenantScopedCache = Depends(get_cache),
    db: AsyncSession = Depends(get_db),
):
    """
    Semantic search for products.

    **Authentication:** X-API-Key header (from widget embed code)
    **DPDP Compliance:** X-Consent-Token header required
    **Rate Limit:** 100 requests per minute per tenant

    Args:
        body: Search request (query, top_k, filters)
        tenant: Extracted from API key
        consent: DPDP consent verification
        rate_limit: Rate limit check
        cache: Redis cache
        db: Database session

    Returns:
        SearchResponseBody with results and metadata
    """
    start_time = time.time()

    # Set tenant context for RLS
    await set_tenant_context(db, tenant.tenant_id)

    # Generate session ID if not provided
    session_id = body.session_id or str(uuid.uuid4())

    try:
        # Initialize search engine
        qdrant_client = QdrantClient(url=settings.QDRANT_URL)
        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        search_engine = SearchEngine(
            tenant_slug=tenant.tenant_slug,
            qdrant_client=qdrant_client,
            openai_client=openai_client,
            cache=cache,
        )

        # Get active copilot rules for this tenant
        copilot_rules = await _get_active_copilot_rules(db, tenant.tenant_id)

        # Execute search
        search_request = SearchRequest(
            query=body.query,
            top_k=body.top_k,
            language=body.language,
            session_id=session_id,
            filters=body.filters,
        )

        search_response = await search_engine.search(
            request=search_request,
            copilot_rules=copilot_rules,
        )

        # Log search event (analytics)
        await _log_search_event(
            db=db,
            tenant_id=tenant.tenant_id,
            session_id=session_id,
            query=body.query,
            result_count=search_response.total_found,
            latency_ms=search_response.latency_ms,
        )

        # Convert to response model
        results = [
            ProductResult(
                sku=r.sku,
                title=r.title,
                price=r.price,
                image_url=r.image_url,
                category=r.category,
                brand=r.brand,
                score=r.score,
                rank=r.rank,
            )
            for r in search_response.results
        ]

        return SearchResponseBody(
            results=results,
            query_understanding=search_response.query_understanding,
            total_found=search_response.total_found,
            latency_ms=search_response.latency_ms,
            session_id=session_id,
        )

    except Exception as e:
        # Log error but don't expose internals to widget
        print(f"Search error for tenant {tenant.tenant_slug}: {e}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Search failed. Please try again.",
        )


# ============================================================================
# CLICK TRACKING ENDPOINT
# ============================================================================

class ClickEventBody(BaseModel):
    """Click event from widget."""
    session_id: str
    query: str
    clicked_sku: str
    rank: int = Field(..., ge=1, description="Position in results (1-indexed)")


@router.post("/click", status_code=status.HTTP_204_NO_CONTENT)
async def track_click(
    body: ClickEventBody,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Track product click for analytics.

    **Authentication:** X-API-Key header
    **No DPDP consent required:** Anonymous click tracking

    Args:
        body: Click event (session_id, query, clicked_sku, rank)
        tenant: Extracted from API key
        db: Database session
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Import here to avoid circular dependency
    from app.core.models import ClickEvent

    click_event = ClickEvent(
        tenant_id=tenant.tenant_id,
        session_id=body.session_id,
        query=body.query,
        clicked_sku=body.clicked_sku,
        rank=body.rank,
    )

    db.add(click_event)
    await db.commit()

    return None  # 204 No Content


# ============================================================================
# HEALTH CHECK (Widget Status)
# ============================================================================

@router.get("/health")
async def widget_health():
    """
    Widget health check (no auth required).

    Used by widget to verify API connectivity.
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "region": settings.REGION,
    }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

async def _get_active_copilot_rules(db: AsyncSession, tenant_id: uuid.UUID) -> list[dict]:
    """
    Get active copilot rules for tenant.

    Queries copilot_actions table for non-reverted, non-expired rules.
    """
    from sqlalchemy import select, and_
    from app.core.models import CopilotAction
    from datetime import datetime

    stmt = select(CopilotAction).where(
        and_(
            CopilotAction.tenant_id == tenant_id,
            CopilotAction.reverted_at.is_(None),
            (CopilotAction.expires_at.is_(None)) | (CopilotAction.expires_at > datetime.utcnow()),
        )
    )

    result = await db.execute(stmt)
    actions = result.scalars().all()

    return [
        {
            "id": str(action.id),
            "action_type": action.action_type,
            "parameters": action.parameters,
            "affected_skus": action.affected_skus or [],
        }
        for action in actions
    ]


async def _log_search_event(
    db: AsyncSession,
    tenant_id: uuid.UUID,
    session_id: str,
    query: str,
    result_count: int,
    latency_ms: float,
):
    """
    Log search event to analytics database.

    Args:
        db: Database session
        tenant_id: Tenant UUID
        session_id: Anonymous session ID
        query: Search query
        result_count: Number of results returned
        latency_ms: Search latency in milliseconds
    """
    from app.core.models import SearchEvent

    event = SearchEvent(
        tenant_id=tenant_id,
        session_id=session_id,
        query=query,
        result_count=result_count,
        latency_ms=int(latency_ms),
    )

    db.add(event)
    await db.commit()
