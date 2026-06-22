"""
Nexora Production - Analytics API
Multi-tenant analytics endpoints for dashboard KPIs, traffic, and insights.
"""

from datetime import datetime, timedelta, date
from typing import List, Optional, Literal
from enum import Enum

from fastapi import APIRouter, Depends, Query, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select, func, distinct, case, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, set_tenant_context
from app.core.models import SearchEvent, ClickEvent
from app.auth.dependencies import get_current_tenant
from app.auth.jwt_handler import TenantContext


router = APIRouter(tags=["Analytics"])


# ============================================================================
# PYDANTIC RESPONSE MODELS
# ============================================================================


class OverviewResponse(BaseModel):
    """KPI cards for dashboard overview."""

    searches_today: int = Field(..., description="Total searches in last 24 hours")
    sessions_today: int = Field(..., description="Unique sessions in last 24 hours")
    ctr: float = Field(..., description="Click-through rate (0-100%)")
    revenue_attributed: float = Field(..., description="Revenue attributed to search (placeholder)")

    class Config:
        json_schema_extra = {
            "example": {
                "searches_today": 1543,
                "sessions_today": 892,
                "ctr": 24.3,
                "revenue_attributed": 12450.50
            }
        }


class TrafficDataPoint(BaseModel):
    """Single data point in traffic time series."""

    timestamp: datetime = Field(..., description="Time bucket start")
    searches: int = Field(..., description="Search count in bucket")
    sessions: int = Field(..., description="Unique sessions in bucket")


class TrafficResponse(BaseModel):
    """Time series of search traffic."""

    data: List[TrafficDataPoint] = Field(..., description="Time series data points")
    granularity: str = Field(..., description="Time bucket size used")
    start_date: datetime = Field(..., description="Query start date")
    end_date: datetime = Field(..., description="Query end date")


class TopQuery(BaseModel):
    """Top searched query with metrics."""

    query: str = Field(..., description="Search query text")
    count: int = Field(..., description="Number of times searched")
    ctr: float = Field(..., description="Click-through rate (0-100%)")
    conversion_rate: float = Field(..., description="Conversion rate (placeholder, 0-100%)")


class TopQueriesResponse(BaseModel):
    """List of top queries."""

    queries: List[TopQuery] = Field(..., description="Top queries ordered by count")
    period: str = Field(..., description="Time period analyzed")
    total_count: int = Field(..., description="Total queries in period")


class FunnelResponse(BaseModel):
    """Conversion funnel metrics."""

    search_count: int = Field(..., description="Total searches")
    click_count: int = Field(..., description="Searches that resulted in click")
    conversion_count: int = Field(..., description="Clicks that converted (placeholder)")
    search_to_click_rate: float = Field(..., description="Search → Click rate (0-100%)")
    click_to_conversion_rate: float = Field(..., description="Click → Conversion rate (placeholder, 0-100%)")
    overall_conversion_rate: float = Field(..., description="Search → Conversion rate (0-100%)")


class ZeroResultQuery(BaseModel):
    """Query that returned zero results."""

    query: str = Field(..., description="Search query with no results")
    count: int = Field(..., description="Number of times searched")
    potential_value: float = Field(..., description="Estimated revenue opportunity (placeholder)")


class ZeroResultsResponse(BaseModel):
    """List of zero-result queries."""

    queries: List[ZeroResultQuery] = Field(..., description="Queries with no results")
    total_zero_result_searches: int = Field(..., description="Total zero-result search count")
    percentage_of_all_searches: float = Field(..., description="Percentage of all searches (0-100%)")


# ============================================================================
# ENUMS
# ============================================================================


class Granularity(str, Enum):
    """Time bucket granularity for traffic endpoint."""
    hour = "hour"
    day = "day"
    week = "week"


class Period(str, Enum):
    """Time period for analytics queries."""
    day_7 = "7d"
    day_30 = "30d"
    day_90 = "90d"


# ============================================================================
# ENDPOINTS
# ============================================================================


@router.get("/overview", response_model=OverviewResponse)
async def get_overview(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Get KPI overview for dashboard.

    Returns key metrics for the last 24 hours:
    - Total searches
    - Unique sessions
    - Click-through rate
    - Revenue attributed (placeholder)

    Args:
        tenant: Current tenant context from JWT/API key
        db: Database session

    Returns:
        OverviewResponse with KPI metrics

    Raises:
        401: Unauthorized - missing or invalid auth
        500: Database error
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Time range: last 24 hours
    now = datetime.utcnow()
    yesterday = now - timedelta(days=1)

    # Query 1: Total searches in last 24h
    searches_stmt = select(func.count(SearchEvent.id)).where(
        SearchEvent.timestamp >= yesterday
    )
    searches_result = await db.execute(searches_stmt)
    searches_today = searches_result.scalar() or 0

    # Query 2: Unique sessions in last 24h
    sessions_stmt = select(func.count(distinct(SearchEvent.session_id))).where(
        SearchEvent.timestamp >= yesterday
    )
    sessions_result = await db.execute(sessions_stmt)
    sessions_today = sessions_result.scalar() or 0

    # Query 3: Click-through rate
    # CTR = (searches with at least one click) / (total searches) * 100
    clicks_stmt = select(func.count(distinct(ClickEvent.session_id))).where(
        ClickEvent.timestamp >= yesterday
    )
    clicks_result = await db.execute(clicks_stmt)
    sessions_with_clicks = clicks_result.scalar() or 0

    ctr = (sessions_with_clicks / sessions_today * 100) if sessions_today > 0 else 0.0

    # Query 4: Revenue attributed (placeholder - needs order integration)
    # TODO: Join with order_events table when implemented
    revenue_attributed = 0.0

    return OverviewResponse(
        searches_today=searches_today,
        sessions_today=sessions_today,
        ctr=round(ctr, 2),
        revenue_attributed=revenue_attributed,
    )


@router.get("/traffic", response_model=TrafficResponse)
async def get_traffic(
    start_date: datetime = Query(..., description="Start date (inclusive)"),
    end_date: datetime = Query(..., description="End date (inclusive)"),
    granularity: Granularity = Query(Granularity.day, description="Time bucket size"),
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Get search traffic time series.

    Returns search and session counts grouped by time buckets.
    Useful for rendering traffic charts on dashboard.

    Args:
        start_date: Query start date (inclusive)
        end_date: Query end date (inclusive)
        granularity: Time bucket size (hour/day/week)
        tenant: Current tenant context
        db: Database session

    Returns:
        TrafficResponse with time series data

    Raises:
        400: Invalid date range
        401: Unauthorized
        500: Database error

    Example:
        GET /api/analytics/traffic?start_date=2026-06-01T00:00:00Z&end_date=2026-06-07T23:59:59Z&granularity=day
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Validate date range
    if end_date < start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_date must be after start_date"
        )

    # Limit date range to prevent huge queries
    max_days = 90
    if (end_date - start_date).days > max_days:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Date range cannot exceed {max_days} days"
        )

    # Determine date_trunc format based on granularity
    trunc_format = {
        Granularity.hour: "hour",
        Granularity.day: "day",
        Granularity.week: "week",
    }[granularity]

    # Build query with time bucket grouping
    time_bucket = func.date_trunc(trunc_format, SearchEvent.timestamp).label("time_bucket")

    stmt = select(
        time_bucket,
        func.count(SearchEvent.id).label("searches"),
        func.count(distinct(SearchEvent.session_id)).label("sessions"),
    ).where(
        and_(
            SearchEvent.timestamp >= start_date,
            SearchEvent.timestamp <= end_date,
        )
    ).group_by(
        time_bucket
    ).order_by(
        time_bucket
    )

    result = await db.execute(stmt)
    rows = result.all()

    # Build response
    data = [
        TrafficDataPoint(
            timestamp=row.time_bucket,
            searches=row.searches,
            sessions=row.sessions,
        )
        for row in rows
    ]

    return TrafficResponse(
        data=data,
        granularity=granularity.value,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/top-queries", response_model=TopQueriesResponse)
async def get_top_queries(
    limit: int = Query(10, ge=1, le=100, description="Number of queries to return"),
    period: Period = Query(Period.day_7, description="Time period to analyze"),
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Get most searched queries with metrics.

    Returns top queries ordered by search count, with CTR and conversion metrics.
    Useful for understanding what users are searching for.

    Args:
        limit: Number of queries to return (1-100, default 10)
        period: Time period to analyze (7d/30d/90d)
        tenant: Current tenant context
        db: Database session

    Returns:
        TopQueriesResponse with top queries and metrics

    Raises:
        401: Unauthorized
        500: Database error

    Example:
        GET /api/analytics/top-queries?limit=20&period=30d
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Calculate date range from period
    now = datetime.utcnow()
    period_days = {
        Period.day_7: 7,
        Period.day_30: 30,
        Period.day_90: 90,
    }[period]
    start_date = now - timedelta(days=period_days)

    # Subquery: Count clicks per query
    clicks_subq = (
        select(
            ClickEvent.query,
            func.count(ClickEvent.id).label("click_count"),
        )
        .where(ClickEvent.timestamp >= start_date)
        .group_by(ClickEvent.query)
        .subquery()
    )

    # Main query: Search counts with click data joined
    stmt = (
        select(
            SearchEvent.query,
            func.count(SearchEvent.id).label("search_count"),
            func.coalesce(clicks_subq.c.click_count, 0).label("click_count"),
        )
        .outerjoin(clicks_subq, SearchEvent.query == clicks_subq.c.query)
        .where(SearchEvent.timestamp >= start_date)
        .group_by(SearchEvent.query, clicks_subq.c.click_count)
        .order_by(func.count(SearchEvent.id).desc())
        .limit(limit)
    )

    result = await db.execute(stmt)
    rows = result.all()

    # Calculate total query count for context
    total_stmt = select(func.count(SearchEvent.id)).where(
        SearchEvent.timestamp >= start_date
    )
    total_result = await db.execute(total_stmt)
    total_count = total_result.scalar() or 0

    # Build response with calculated metrics
    queries = []
    for row in rows:
        ctr = (row.click_count / row.search_count * 100) if row.search_count > 0 else 0.0

        # Conversion rate placeholder - needs order data
        conversion_rate = 0.0

        queries.append(
            TopQuery(
                query=row.query,
                count=row.search_count,
                ctr=round(ctr, 2),
                conversion_rate=round(conversion_rate, 2),
            )
        )

    return TopQueriesResponse(
        queries=queries,
        period=period.value,
        total_count=total_count,
    )


@router.get("/funnel", response_model=FunnelResponse)
async def get_funnel(
    period: Period = Query(Period.day_7, description="Time period to analyze"),
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Get conversion funnel metrics.

    Calculates the conversion funnel:
    1. Searches → Clicks
    2. Clicks → Conversions (placeholder)
    3. Overall conversion rate

    Args:
        period: Time period to analyze (7d/30d/90d)
        tenant: Current tenant context
        db: Database session

    Returns:
        FunnelResponse with funnel metrics and rates

    Raises:
        401: Unauthorized
        500: Database error

    Example:
        GET /api/analytics/funnel?period=30d
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Calculate date range
    now = datetime.utcnow()
    period_days = {
        Period.day_7: 7,
        Period.day_30: 30,
        Period.day_90: 90,
    }[period]
    start_date = now - timedelta(days=period_days)

    # Query 1: Total search count
    search_stmt = select(func.count(SearchEvent.id)).where(
        SearchEvent.timestamp >= start_date
    )
    search_result = await db.execute(search_stmt)
    search_count = search_result.scalar() or 0

    # Query 2: Total click count
    click_stmt = select(func.count(ClickEvent.id)).where(
        ClickEvent.timestamp >= start_date
    )
    click_result = await db.execute(click_stmt)
    click_count = click_result.scalar() or 0

    # Query 3: Conversion count (placeholder - needs order integration)
    # TODO: Join with order_events table when implemented
    conversion_count = 0

    # Calculate rates
    search_to_click_rate = (click_count / search_count * 100) if search_count > 0 else 0.0
    click_to_conversion_rate = (conversion_count / click_count * 100) if click_count > 0 else 0.0
    overall_conversion_rate = (conversion_count / search_count * 100) if search_count > 0 else 0.0

    return FunnelResponse(
        search_count=search_count,
        click_count=click_count,
        conversion_count=conversion_count,
        search_to_click_rate=round(search_to_click_rate, 2),
        click_to_conversion_rate=round(click_to_conversion_rate, 2),
        overall_conversion_rate=round(overall_conversion_rate, 2),
    )


@router.get("/zero-results", response_model=ZeroResultsResponse)
async def get_zero_results(
    limit: int = Query(50, ge=1, le=200, description="Number of queries to return"),
    period: Period = Query(Period.day_7, description="Time period to analyze"),
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Get queries that returned zero results.

    Identifies queries where result_count = 0, helping merchants:
    - Find missing products/categories
    - Discover new product opportunities
    - Improve synonym configuration

    Args:
        limit: Number of queries to return (1-200, default 50)
        period: Time period to analyze (7d/30d/90d)
        tenant: Current tenant context
        db: Database session

    Returns:
        ZeroResultsResponse with zero-result queries and metrics

    Raises:
        401: Unauthorized
        500: Database error

    Example:
        GET /api/analytics/zero-results?limit=100&period=30d
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Calculate date range
    now = datetime.utcnow()
    period_days = {
        Period.day_7: 7,
        Period.day_30: 30,
        Period.day_90: 90,
    }[period]
    start_date = now - timedelta(days=period_days)

    # Query zero-result searches
    stmt = (
        select(
            SearchEvent.query,
            func.count(SearchEvent.id).label("count"),
        )
        .where(
            and_(
                SearchEvent.timestamp >= start_date,
                SearchEvent.result_count == 0,
            )
        )
        .group_by(SearchEvent.query)
        .order_by(func.count(SearchEvent.id).desc())
        .limit(limit)
    )

    result = await db.execute(stmt)
    rows = result.all()

    # Calculate total zero-result searches
    total_zero_stmt = select(func.count(SearchEvent.id)).where(
        and_(
            SearchEvent.timestamp >= start_date,
            SearchEvent.result_count == 0,
        )
    )
    total_zero_result = await db.execute(total_zero_stmt)
    total_zero_result_searches = total_zero_result.scalar() or 0

    # Calculate percentage of all searches
    total_searches_stmt = select(func.count(SearchEvent.id)).where(
        SearchEvent.timestamp >= start_date
    )
    total_searches_result = await db.execute(total_searches_stmt)
    total_searches = total_searches_result.scalar() or 0

    percentage = (total_zero_result_searches / total_searches * 100) if total_searches > 0 else 0.0

    # Build response with potential value estimates
    queries = []
    for row in rows:
        # Potential value placeholder - could estimate based on:
        # - Average order value
        # - Query frequency
        # - Similar query conversion rates
        potential_value = 0.0

        queries.append(
            ZeroResultQuery(
                query=row.query,
                count=row.count,
                potential_value=round(potential_value, 2),
            )
        )

    return ZeroResultsResponse(
        queries=queries,
        total_zero_result_searches=total_zero_result_searches,
        percentage_of_all_searches=round(percentage, 2),
    )
